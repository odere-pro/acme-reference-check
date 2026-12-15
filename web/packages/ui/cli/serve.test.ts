import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { request } from "node:http";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import {
  commandBuild,
  fsWatch,
  serve,
  type Build,
  type BuildResult,
  type Served,
  type Watch,
} from "./serve.ts";

const BASE = "/site/";
const CSP =
  '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'">';
const PAGE = `<!doctype html><html><head>${CSP}</head><body>ok</body></html>`;
const clock = () => 1000;

let root: string;
let served: Served | undefined;

interface Reply {
  status: number;
  headers: Record<string, string | string[] | undefined>;
  body: string;
}

function send(
  url: string,
  path: string,
  method = "GET",
  headers: Record<string, string> = {},
): Promise<Reply> {
  const { port } = new URL(url);
  return new Promise((resolve, reject) => {
    const req = request(
      { host: "127.0.0.1", port, path, method, headers },
      (res) => {
        let body = "";
        res.setEncoding("utf8");
        res.on("data", (chunk: string) => (body += chunk));
        res.on("end", () =>
          resolve({ status: res.statusCode ?? 0, headers: res.headers, body }),
        );
      },
    );
    req.on("error", reject);
    req.end();
  });
}

function events(url: string, count: number): Promise<string[]> {
  const { port } = new URL(url);
  return new Promise((resolve, reject) => {
    const found: string[] = [];
    const req = request(
      { host: "127.0.0.1", port, path: "/__ds/events" },
      (res) => {
        let text = "";
        res.setEncoding("utf8");
        res.on("data", (chunk: string) => {
          text += chunk;
          const parts = text.split("\n\n");
          text = parts.pop() ?? "";
          for (const part of parts) {
            const data = part
              .split("\n")
              .find((line) => line.startsWith("data: "));
            if (data) found.push(data.slice(6));
          }
          if (found.length >= count) {
            req.destroy();
            resolve(found);
          }
        });
      },
    );
    req.on("error", (error: NodeJS.ErrnoException) => {
      if (error.code !== "ECONNRESET") reject(error);
    });
    req.end();
  });
}

function fakeWatch(): { watch: Watch; fire: (file: string) => void } {
  const listeners: ((file: string) => void)[] = [];
  return {
    watch: (_dir, onChange) => {
      listeners.push(onChange);
      return { close: () => listeners.splice(0) };
    },
    fire: (file) => listeners.forEach((listener) => listener(file)),
  };
}

function fakeBuild(results: BuildResult[]): Build & { calls: number } {
  const build = Object.assign(
    async () => {
      build.calls += 1;
      return results.shift() ?? { ok: true as const, ms: 0 };
    },
    { calls: 0 },
  );
  return build;
}

beforeEach(() => {
  root = mkdtempSync(join(tmpdir(), "ds-serve-"));
  mkdirSync(join(root, "design"));
  writeFileSync(join(root, "index.html"), PAGE);
  writeFileSync(join(root, "design", "index.html"), PAGE);
  writeFileSync(join(root, "404.html"), "missing");
  writeFileSync(join(root, "app.css"), "a{}");
  writeFileSync(join(root, "data.bin"), "x");
});

afterEach(async () => {
  await served?.close();
  served = undefined;
  rmSync(root, { recursive: true, force: true });
});

async function start(
  build: Build = fakeBuild([]),
  extra: Partial<Parameters<typeof serve>[0]> = {},
): Promise<Served> {
  served = await serve({
    root,
    base: BASE,
    build,
    watchDirs: [],
    port: 0,
    ...extra,
  });
  return served;
}

describe("ds serve", () => {
  it("R-S6 builds once, then serves dist on 127.0.0.1 with the GitHub Pages headers", async () => {
    const build = fakeBuild([{ ok: true, ms: 42 }]);
    const { url, first } = await start(build);
    expect(build.calls).toBe(1);
    expect(first).toEqual({ ok: true, ms: 42 });
    expect(new URL(url).hostname).toBe("127.0.0.1");
    const page = await send(url, BASE);
    expect(page.status).toBe(200);
    expect(page.body).toBe(PAGE);
    expect(page.headers["content-type"]).toBe("text/html; charset=utf-8");
    expect(page.headers["cache-control"]).toBe("max-age=600");
    expect(page.headers["access-control-allow-origin"]).toBe("*");
    expect(page.headers["content-security-policy"]).toBeUndefined();
    expect(page.headers["last-modified"]).toBeTruthy();
    const css = await send(url, `${BASE}app.css`);
    expect(css.headers["content-type"]).toBe("text/css; charset=utf-8");
    const bin = await send(url, `${BASE}data.bin`);
    expect(bin.headers["content-type"]).toBe("application/octet-stream");
    const head = await send(url, `${BASE}design/`, "HEAD");
    expect(head.status).toBe(200);
    expect(head.body).toBe("");
  });

  it("R-S6 answers like GitHub Pages for a folder, a missing file, a path outside dist and a cached file", async () => {
    const { url } = await start();
    const folder = await send(url, `${BASE}design`);
    expect(folder.status).toBe(301);
    expect(folder.headers.location).toBe(`${BASE}design/`);
    const missing = await send(url, `${BASE}nothing/`);
    expect(missing.status).toBe(404);
    expect(missing.body).toBe("missing");
    expect((await send(url, `${BASE}%2e%2e/%2e%2e/etc/hosts`)).status).toBe(
      404,
    );
    expect((await send(url, "/other/")).status).toBe(404);
    expect((await send(url, `${BASE}%zz`)).status).toBe(400);
    const root = await send(url, "/");
    expect(root.status).toBe(302);
    expect(root.headers.location).toBe(BASE);
    const first = await send(url, BASE);
    const again = await send(url, BASE, "GET", {
      "if-none-match": String(first.headers.etag),
    });
    expect(again.status).toBe(304);
    expect(again.body).toBe("");
  });

  it("R-S6 gives the 404 status with no body when dist has no 404 page", async () => {
    rmSync(join(root, "404.html"));
    const { url } = await start();
    const missing = await send(url, `${BASE}nothing/`);
    expect(missing.status).toBe(404);
    expect(missing.body).toBe("");
  });

  it("R-S6 refuses a write method and leaves a seam for the routes of a later card", async () => {
    const { url } = await start(fakeBuild([]), {
      routes: {
        "POST /__ds/tokens": (_req, res) => {
          res.writeHead(204);
          res.end();
        },
      },
    });
    expect((await send(url, BASE, "POST")).status).toBe(405);
    expect((await send(url, "/__ds/tokens", "POST")).status).toBe(204);
    expect((await send(url, "/__ds/tokens")).status).toBe(404);
  });

  it("R-S6 builds again once after a burst of changes and sends the result as an event", async () => {
    const { watch, fire } = fakeWatch();
    const build = fakeBuild([
      { ok: true, ms: 10 },
      { ok: true, ms: 20 },
      { ok: false, code: 2, ms: 30 },
    ]);
    const { url } = await start(build, {
      watch,
      watchDirs: [root],
      debounceMs: 5,
    });
    const listen = events(url, 2);
    await new Promise((resolve) => setTimeout(resolve, 20));
    fire("a.ts");
    fire("b.ts");
    fire("c.ts");
    await new Promise((resolve) => setTimeout(resolve, 30));
    fire("d.ts");
    const received = await listen;
    expect(build.calls).toBe(3);
    expect(received.map((data) => JSON.parse(data))).toEqual([
      { status: "ok", ms: 20 },
      { status: "failed", code: 2, ms: 30 },
    ]);
  });

  it("R-S6 builds once more when a change comes during a build", async () => {
    const { watch, fire } = fakeWatch();
    let release: () => void = () => undefined;
    let calls = 0;
    const build: Build = async () => {
      calls += 1;
      if (calls === 2) await new Promise<void>((done) => (release = done));
      return { ok: true, ms: calls };
    };
    const { url } = await start(build, {
      watch,
      watchDirs: [root],
      debounceMs: 1,
    });
    const listen = events(url, 2);
    await new Promise((resolve) => setTimeout(resolve, 20));
    fire("a.ts");
    await new Promise((resolve) => setTimeout(resolve, 20));
    fire("b.ts");
    await new Promise((resolve) => setTimeout(resolve, 20));
    release();
    const received = await listen;
    expect(calls).toBe(3);
    expect(received.map((data) => JSON.parse(data).ms)).toEqual([2, 3]);
  });
});

describe("ds serve parts", () => {
  it("R-S6 times a build command and gives only its exit code", async () => {
    const times = [100, 350];
    const now = () => times.shift() ?? 0;
    const ok = commandBuild(process.execPath, ["-e", "0"], root, now);
    expect(await ok()).toEqual({ ok: true, ms: 250 });
    const failed = commandBuild(
      process.execPath,
      ["-e", "process.exit(3)"],
      root,
      clock,
    );
    expect(await failed()).toEqual({ ok: false, code: 3, ms: 0 });
    const absent = commandBuild(join(root, "no-such-tool"), [], root, clock);
    expect(await absent()).toEqual({ ok: false, code: 127, ms: 0 });
  });

  it("R-S6 watches a folder tree and skips the build output folders", async () => {
    mkdirSync(join(root, "node_modules"));
    mkdirSync(join(root, "deep"));
    const seen: string[] = [];
    let done: () => void = () => undefined;
    const changed = new Promise<void>((resolve) => (done = resolve));
    const watcher = fsWatch(root, (file) => {
      seen.push(file);
      if (file.endsWith("b.ts")) done();
    });
    await new Promise((resolve) => setTimeout(resolve, 50));
    writeFileSync(join(root, "node_modules", "a.ts"), "x");
    writeFileSync(join(root, "deep", "b.ts"), "x");
    await changed;
    watcher.close();
    expect(seen.some((file) => file.includes("node_modules"))).toBe(false);
  });
});

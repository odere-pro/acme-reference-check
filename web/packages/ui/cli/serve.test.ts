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

let top: string;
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

interface Stream {
  ready: Promise<void>;
  next(): Promise<{ event: string; data: unknown }>;
  stop(): void;
}

function events(url: string): Stream {
  const { port } = new URL(url);
  const queue: { event: string; data: unknown }[] = [];
  const waiting: ((item: { event: string; data: unknown }) => void)[] = [];
  let opened: () => void = () => undefined;
  const ready = new Promise<void>((resolve) => (opened = resolve));
  const req = request({ host: "127.0.0.1", port, path: "/__ds/events" });
  req.on("response", (res) => {
    let text = "";
    res.setEncoding("utf8");
    res.on("data", (chunk: string) => {
      text += chunk;
      const parts = text.split("\n\n");
      text = parts.pop() ?? "";
      for (const part of parts) {
        if (part === ": open") opened();
        const lines = new Map(
          part.split("\n").map((line) => [line.split(": ")[0], line]),
        );
        const event = lines.get("event")?.slice(7);
        const data = lines.get("data")?.slice(6);
        if (event === undefined || data === undefined) continue;
        const item = { event, data: JSON.parse(data) as unknown };
        const taker = waiting.shift();
        if (taker) taker(item);
        else queue.push(item);
      }
    });
  });
  req.on("error", () => undefined);
  req.end();
  return {
    ready,
    next: () => {
      const item = queue.shift();
      if (item) return Promise.resolve(item);
      return new Promise((resolve) => waiting.push(resolve));
    },
    stop: () => req.destroy(),
  };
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
  top = mkdtempSync(join(tmpdir(), "ds-serve-"));
  root = join(top, "dist");
  mkdirSync(join(root, "design"), { recursive: true });
  mkdirSync(join(root, "empty"));
  writeFileSync(join(top, "secret.txt"), "secret");
  writeFileSync(join(root, "index.html"), PAGE);
  writeFileSync(join(root, "design", "index.html"), PAGE);
  writeFileSync(join(root, "404.html"), "missing");
  writeFileSync(join(root, "app.css"), "a{}");
  writeFileSync(join(root, "data.bin"), "x");
});

afterEach(async () => {
  await served?.close();
  served = undefined;
  rmSync(top, { recursive: true, force: true });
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
    expect(page.headers["content-length"]).toBe(String(PAGE.length));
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

  it("R-S6 answers like GitHub Pages for a folder, a missing file and a cached file", async () => {
    const { url } = await start();
    const folder = await send(url, `${BASE}design`);
    expect(folder.status).toBe(301);
    expect(folder.headers.location).toBe(`${BASE}design/`);
    const base = await send(url, BASE.slice(0, -1));
    expect(base.status).toBe(301);
    expect(base.headers.location).toBe(BASE);
    const missing = await send(url, `${BASE}nothing/`);
    expect(missing.status).toBe(404);
    expect(missing.body).toBe("missing");
    expect((await send(url, `${BASE}empty/`)).status).toBe(404);
    expect((await send(url, "/")).status).toBe(404);
    expect((await send(url, `${BASE}%zz`)).status).toBe(400);
    const first = await send(url, BASE);
    const etag = String(first.headers.etag);
    const again = await send(url, BASE, "GET", { "if-none-match": etag });
    expect(again.status).toBe(304);
    expect(again.body).toBe("");
    const page404 = await send(url, `${BASE}nothing/`);
    const stale = await send(url, `${BASE}nothing/`, "GET", {
      "if-none-match": String(page404.headers.etag),
    });
    expect(stale.status).toBe(404);
  });

  it("R-S6 never serves a file outside dist", async () => {
    const { url } = await start();
    for (const path of [
      `${BASE}..%2fsecret.txt`,
      `${BASE}design%2f..%2f..%2fsecret.txt`,
      `${BASE}%2e%2e/secret.txt`,
      `${BASE}..%5csecret.txt`,
    ]) {
      const reply = await send(url, path);
      expect(reply.status).toBe(404);
      expect(reply.body).not.toContain("secret");
    }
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
        "PUT /__ds/tokens": async () => {
          throw new Error("refused");
        },
      },
    });
    for (const method of ["POST", "PUT", "DELETE"]) {
      expect((await send(url, BASE, method)).status).toBe(405);
    }
    expect((await send(url, "/__ds/tokens", "POST")).status).toBe(204);
    expect((await send(url, "/__ds/tokens", "PUT")).status).toBe(500);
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
    const stream = events(url);
    await stream.ready;
    fire("a.ts");
    fire("b.ts");
    fire("c.ts");
    expect(await stream.next()).toEqual({
      event: "build",
      data: { status: "ok", ms: 20 },
    });
    fire("d.ts");
    expect(await stream.next()).toEqual({
      event: "build",
      data: { status: "failed", code: 2, ms: 30 },
    });
    stream.stop();
    expect(build.calls).toBe(3);
  });

  it("R-S6 builds once more when a change comes during a build, and goes on after a build that throws", async () => {
    const { watch, fire } = fakeWatch();
    let release: () => void = () => undefined;
    let started: () => void = () => undefined;
    const busy = new Promise<void>((resolve) => (started = resolve));
    let calls = 0;
    const build: Build = async () => {
      calls += 1;
      if (calls === 2) {
        started();
        await new Promise<void>((done) => (release = done));
      }
      if (calls === 3) throw new Error("broken");
      return { ok: true, ms: calls };
    };
    const { url } = await start(build, {
      watch,
      watchDirs: [root],
      debounceMs: 1,
    });
    const stream = events(url);
    await stream.ready;
    fire("a.ts");
    await busy;
    fire("b.ts");
    release();
    expect((await stream.next()).data).toEqual({ status: "ok", ms: 2 });
    expect((await stream.next()).data).toEqual({
      status: "failed",
      code: 1,
      ms: 0,
    });
    fire("c.ts");
    expect((await stream.next()).data).toEqual({ status: "ok", ms: 4 });
    stream.stop();
    expect(calls).toBe(4);
  });

  it("R-S6 starts no build after close", async () => {
    const { watch, fire } = fakeWatch();
    const build = fakeBuild([]);
    const served = await start(build, {
      watch,
      watchDirs: [root],
      debounceMs: 1,
    });
    fire("a.ts");
    await served.close();
    await new Promise((resolve) => setTimeout(resolve, 10));
    expect(build.calls).toBe(1);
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

  it("R-S6 watches a folder tree and skips the build output folders and tokens.css", async () => {
    mkdirSync(join(root, "node_modules"));
    mkdirSync(join(root, "deep", "tokens"), { recursive: true });
    const seen: string[] = [];
    let done: () => void = () => undefined;
    const changed = new Promise<void>((resolve) => (done = resolve));
    const watcher = fsWatch(root, (file) => {
      seen.push(file);
      if (file.endsWith("b.ts")) done();
    });
    const touch = setInterval(() => {
      writeFileSync(join(root, "node_modules", "a.ts"), "x");
      writeFileSync(join(root, "deep", "tokens", "tokens.css"), "x");
      writeFileSync(join(root, "deep", "b.ts"), "x");
    }, 20);
    await changed;
    clearInterval(touch);
    watcher.close();
    expect(seen.some((file) => file.includes("node_modules"))).toBe(false);
    expect(seen.some((file) => file.endsWith("tokens.css"))).toBe(false);
  });
});

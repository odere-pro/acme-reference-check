import {
  chmodSync,
  mkdirSync,
  mkdtempSync,
  readdirSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { request } from "node:http";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { format } from "prettier";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import type { Tree } from "../tokens/build.ts";
import { saveTokens } from "./save.ts";
import { serve, type Build, type Served, type Watch } from "./serve.ts";

const SOURCE = readFileSync(
  join(import.meta.dirname, "..", "tokens", "tokens.json"),
  "utf8",
);
const PATH = "/__ds/tokens";

let top: string;
let pkg: string;
let site: string;
let served: Served | undefined;
let builds = 0;
let built: () => void = () => undefined;

interface Reply {
  status: number;
  body: string;
}

function post(
  port: number,
  body: string,
  headers: Record<string, string>,
): Promise<Reply> {
  return new Promise((resolve, reject) => {
    const req = request(
      { host: "127.0.0.1", port, path: PATH, method: "POST", headers },
      (res) => {
        let text = "";
        res.setEncoding("utf8");
        res.on("data", (chunk: string) => (text += chunk));
        res.on("end", () =>
          resolve({ status: res.statusCode ?? 0, body: text }),
        );
      },
    );
    req.on("error", reject);
    req.end(body);
  });
}

function same(port: number): Record<string, string> {
  return {
    "Content-Type": "application/json",
    Host: `127.0.0.1:${port}`,
    Origin: `http://127.0.0.1:${port}`,
  };
}

function tokens(): Tree {
  return JSON.parse(SOURCE) as Tree;
}

function stored(): string {
  return readFileSync(join(pkg, "tokens", "tokens.json"), "utf8");
}

const noWatch: Watch = () => ({ close: () => undefined });

async function start(
  limit?: number,
): Promise<{ port: number; served: Served }> {
  const build: Build = async () => {
    builds += 1;
    built();
    return { ok: true, ms: builds };
  };
  served = await serve({
    root: join(top, "dist"),
    base: "/site/",
    build,
    watchDirs: [pkg],
    watch: noWatch,
    debounceMs: 1,
    port: 0,
    routes: {
      [`POST ${PATH}`]: saveTokens({
        pkg,
        lintDirs: [site],
        ...(limit === undefined ? {} : { limit }),
      }),
    },
  });
  return { port: Number(new URL(served.url).port), served };
}

beforeEach(() => {
  builds = 0;
  built = () => undefined;
  top = mkdtempSync(join(tmpdir(), "ds-save-"));
  pkg = join(top, "ui");
  site = join(top, "src");
  mkdirSync(join(top, "dist"));
  mkdirSync(join(pkg, "tokens"), { recursive: true });
  mkdirSync(join(pkg, "components"));
  mkdirSync(site);
  writeFileSync(join(pkg, "tokens", "tokens.json"), SOURCE);
  writeFileSync(
    join(pkg, "components", "box.css"),
    ".box { color: var(--ui-color-text); }",
  );
  writeFileSync(
    join(site, "page.css"),
    ".page { padding: var(--ui-space-1); }",
  );
});

afterEach(async () => {
  await served?.close();
  served = undefined;
  chmodSync(join(pkg, "tokens"), 0o755);
  rmSync(top, { recursive: true, force: true });
});

describe("ds serve save", () => {
  it("R-S6 refuses a request from another origin or another host with 403", async () => {
    const { port } = await start();
    const body = JSON.stringify(tokens());
    const cases = [
      { Origin: "http://evil.test" },
      { Origin: `http://localhost:${port}` },
      { Origin: `http://127.0.0.1:${port + 1}` },
      { Origin: `https://127.0.0.1:${port}` },
      { Host: `localhost:${port}` },
      { Host: `evil.test` },
    ];
    for (const change of cases) {
      const reply = await post(port, body, { ...same(port), ...change });
      expect(reply.status, JSON.stringify(change)).toBe(403);
      expect(JSON.parse(reply.body)).toEqual({ result: "origin" });
    }
    const headers: Record<string, string> = { ...same(port) };
    delete headers.Origin;
    expect((await post(port, body, headers)).status).toBe(403);
    expect(stored()).toBe(SOURCE);
  });

  it("R-S6 accepts only a JSON object body under the size limit", async () => {
    const { port } = await start(64);
    const text = await post(port, "{}", {
      ...same(port),
      "Content-Type": "text/plain",
    });
    expect(text.status).toBe(415);
    const big = await post(
      port,
      JSON.stringify({ a: "x".repeat(100) }),
      same(port),
    );
    expect(big.status).toBe(413);
    expect(JSON.parse(big.body)).toEqual({ result: "size" });
    for (const body of ["{", "[]", "null", "3"]) {
      const reply = await post(port, body, same(port));
      expect(reply.status, body).toBe(400);
      expect(JSON.parse(reply.body)).toEqual({ result: "body" });
    }
    expect(stored()).toBe(SOURCE);
  });

  it("R-S6 writes nothing when the token build, the token lint or the contrast check fails", async () => {
    const { port } = await start();
    const alias = tokens();
    ((alias.core as Tree).color as Tree).ghost = {
      $type: "color",
      $value: "{color.nothing}",
    };
    const lint = tokens();
    delete ((lint.core as Tree).space as Tree)["1"];
    const dark = tokens();
    ((dark["mode-dark"] as Tree).color as Tree).text = {
      $type: "color",
      $value: "#121212",
    };
    const cases: [Tree, unknown][] = [
      [alias, { result: "build" }],
      [lint, { result: "lint", count: 1 }],
      [dark, { result: "contrast", count: 3 }],
    ];
    for (const [tree, answer] of cases) {
      const reply = await post(port, JSON.stringify(tree), same(port));
      expect(reply.status).toBe(422);
      expect(JSON.parse(reply.body)).toEqual(answer);
    }
    expect(stored()).toBe(SOURCE);
    expect(readdirSync(join(pkg, "tokens"))).toEqual(["tokens.json"]);
    expect(builds).toBe(1);
  });

  it("R-S6 writes only tokens.json in the Prettier form, answers with a code only and starts a build", async () => {
    const { port } = await start();
    const rebuilt = new Promise<void>((resolve) => (built = resolve));
    const tree = tokens();
    ((tree["mode-dark"] as Tree).color as Tree).bg = {
      $type: "color",
      $value: "#000000",
    };
    const reply = await post(port, JSON.stringify(tree), same(port));
    expect(reply.status).toBe(200);
    expect(JSON.parse(reply.body)).toEqual({ result: "saved" });
    const expected = await format(JSON.stringify(tree, null, 2), {
      parser: "json",
    });
    expect(stored()).toBe(expected);
    expect(stored()).toContain('"$value": "#000000"');
    expect(readdirSync(join(pkg, "tokens"))).toEqual(["tokens.json"]);
    expect(readFileSync(join(pkg, "components", "box.css"), "utf8")).toContain(
      "--ui-color-text",
    );
    await rebuilt;
    expect(builds).toBe(2);
  });

  it("R-S6 answers 500 and keeps the old file when the write fails", async () => {
    if (process.getuid?.() === 0) return;
    const { port } = await start();
    chmodSync(join(pkg, "tokens"), 0o555);
    const tree = tokens();
    ((tree["mode-dark"] as Tree).color as Tree).bg = {
      $type: "color",
      $value: "#000000",
    };
    const reply = await post(port, JSON.stringify(tree), same(port));
    expect(reply.status).toBe(500);
    expect(reply.body).toBe("");
    expect(stored()).toBe(SOURCE);
  });
});

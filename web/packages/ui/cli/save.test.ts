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
let seen: string[] = [];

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
    seen.push(stored());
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
  seen = [];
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
    ".box { color: var(--ui-color-text); border-radius: var(--ui-radius-pill); }",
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
    const bare = await post(port, body, headers);
    expect(bare.status).toBe(403);
    expect(JSON.parse(bare.body)).toEqual({ result: "origin" });
    const both = await post(port, "x", {
      ...same(port),
      Origin: "http://evil.test",
      "Content-Type": "text/plain",
    });
    expect(both.status).toBe(403);
    expect(stored()).toBe(SOURCE);
  });

  it("R-S6 accepts only a JSON object body under the size limit", async () => {
    const { port } = await start(64);
    for (const type of [
      "text/plain",
      "text/json",
      "application/json-patch+json",
    ]) {
      const reply = await post(port, "{}", {
        ...same(port),
        "Content-Type": type,
      });
      expect(reply.status, type).toBe(415);
      expect(JSON.parse(reply.body)).toEqual({ result: "type" });
    }
    const untyped: Record<string, string> = { ...same(port) };
    delete untyped["Content-Type"];
    expect((await post(port, "{}", untyped)).status).toBe(415);
    const charset = await post(port, "[]", {
      ...same(port),
      "Content-Type": "application/json; charset=utf-8",
    });
    expect(charset.status).toBe(400);
    const edge = `"${"x".repeat(62)}"`;
    expect((await post(port, edge, same(port))).status).toBe(400);
    const over = `"${"x".repeat(63)}"`;
    expect((await post(port, over, same(port))).status).toBe(413);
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
    const own = tokens();
    delete ((own.core as Tree).radius as Tree).pill;
    const nested = tokens();
    nested.core = { color: null };
    const dark = tokens();
    ((dark["mode-dark"] as Tree).color as Tree).text = {
      $type: "color",
      $value: "#121212",
    };
    const cases: [Tree, unknown][] = [
      [alias, { result: "build" }],
      [lint, { result: "lint", count: 1 }],
      [own, { result: "lint", count: 1 }],
      [dark, { result: "contrast", count: 3 }],
    ];
    for (const [tree, answer] of cases) {
      const reply = await post(port, JSON.stringify(tree), same(port));
      expect(reply.status).toBe(422);
      expect(JSON.parse(reply.body)).toEqual(answer);
    }
    const odd = await post(port, JSON.stringify({ core: null }), same(port));
    expect(odd.status).toBe(400);
    expect((await post(port, JSON.stringify(nested), same(port))).status).toBe(
      422,
    );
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
    expect(seen).toEqual([SOURCE, expected]);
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

  it("R-S6 keeps the default size limit of 256 KiB", async () => {
    const { port } = await start();
    const edge = `"${"x".repeat(262142)}"`;
    expect((await post(port, edge, same(port))).status).toBe(400);
    const over = `"${"x".repeat(262143)}"`;
    expect((await post(port, over, same(port))).status).toBe(413);
  });

  it("R-S6 removes the temp file and answers 500 when the rename fails", async () => {
    const { port } = await start();
    rmSync(join(pkg, "tokens", "tokens.json"));
    mkdirSync(join(pkg, "tokens", "tokens.json", "inner"), { recursive: true });
    const reply = await post(port, SOURCE, same(port));
    expect(reply.status).toBe(500);
    expect(readdirSync(join(pkg, "tokens"))).toEqual(["tokens.json"]);
    expect(builds).toBe(1);
  });
});

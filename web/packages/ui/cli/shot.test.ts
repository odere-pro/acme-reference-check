import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import type { Driver } from "./probe.ts";
import { shot, type Browse } from "./shot.ts";

const PAGES = ["", "components/badge/", "components/badge/long/"];

let server: Server;
let url: string;
let cwd: string;
let calls: string[];
let closed: number;
let status: Record<string, number>;

function picture(width: number, height: number): Buffer {
  const head = Buffer.alloc(16);
  head.writeUInt32BE(13, 0);
  head.write("IHDR", 4, "latin1");
  head.writeUInt32BE(width, 8);
  head.writeUInt32BE(height, 12);
  return Buffer.concat([
    Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]),
    head,
    Buffer.from([8, 6, 0, 0, 0]),
  ]);
}

const fake = (): Driver => ({
  async shot(target, width, mode) {
    calls.push(`shot ${target} ${width} ${mode}`);
    return { status: status[target] ?? 200, png: picture(width, 900) };
  },
  async close() {
    closed += 1;
  },
});

const browse = (over: Partial<Browse> = {}): Browse => ({
  url,
  cwd,
  driver: async () => fake(),
  ...over,
});

beforeEach(async () => {
  calls = [];
  closed = 0;
  status = {};
  cwd = mkdtempSync(join(tmpdir(), "ds-loop-"));
  server = createServer((req, res) => {
    if (req.url !== "/base/design/workbench.json") {
      res.writeHead(404).end();
      return;
    }
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ components: [], patterns: [], pages: PAGES }));
  });
  await new Promise<void>((done) => server.listen(0, "127.0.0.1", done));
  url = `http://127.0.0.1:${(server.address() as AddressInfo).port}/base/`;
});

afterEach(async () => {
  await new Promise((done) => server.close(done));
  rmSync(cwd, { recursive: true, force: true });
});

describe("ds shot", () => {
  it("R-S6 writes a PNG of a design page of workbench.json at the width and the mode", async () => {
    const out = join(cwd, "badge.png");
    const result = await shot(
      [
        "components/badge/",
        "--width",
        "375",
        "--mode",
        "dark",
        "--out",
        "badge.png",
      ],
      browse(),
    );
    expect(result).toEqual({ code: 0, out: `${out} 375x900\n`, err: "" });
    expect(calls).toEqual([`shot ${url}design/components/badge/ 375 dark`]);
    expect(readFileSync(out)).toEqual(picture(375, 900));
    expect(closed).toBe(1);
  });

  it("R-S6 takes a site page from the base path, with 1280 and light as the defaults", async () => {
    const result = await shot(["/docs/system-design/"], browse());
    const out = join(cwd, "shot-docs-system-design-1280-light.png");
    expect(result.out).toBe(`${out} 1280x900\n`);
    expect(calls).toEqual([`shot ${url}docs/system-design/ 1280 light`]);
    expect((await shot([""], browse())).out).toContain(
      "shot-design-1280-light.png",
    );
  });

  it("R-S6 gives exit 1 and writes no file when the page does not load", async () => {
    status[`${url}missing/`] = 404;
    const result = await shot(["/missing/", "--out", "m.png"], browse());
    expect(result).toEqual({
      code: 1,
      out: "",
      err: "ds: status 404 for /missing/\n",
    });
    expect(() => readFileSync(join(cwd, "m.png"))).toThrow();
    expect(closed).toBe(1);
  });

  it("R-S6 gives exit 2 for bad use, an unknown page, no server or no browser", async () => {
    for (const args of [
      [],
      ["a/", "b/"],
      ["", "--width", "640"],
      ["", "--mode", "blue"],
      ["", "--bad"],
    ]) {
      expect((await shot(args, browse())).code).toBe(2);
    }
    expect(await shot(["components/none/"], browse())).toEqual({
      code: 2,
      out: "",
      err: "ds: no page components/none/ in workbench.json\n",
    });
    const gone = browse({ url: "http://127.0.0.1:9/base/" });
    expect((await shot([""], gone)).err).toBe(
      "ds: no ds serve at http://127.0.0.1:9/base/, start it with make ds-serve\n",
    );
    const none = browse({ driver: () => Promise.reject(new Error("x")) });
    expect((await shot([""], none)).err).toContain("ds: no browser");
    expect(calls).toEqual([]);
  });

  it("R-S6 gives exit 2 and closes the browser when the browser fails", async () => {
    const broken = browse({
      driver: async () => ({
        ...fake(),
        shot: () => Promise.reject(new Error("SECRET-TEXT")),
      }),
    });
    expect(await shot([""], broken)).toEqual({
      code: 2,
      out: "",
      err: "ds: the browser failed\n",
    });
    expect(closed).toBe(1);
  });
});

import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { check } from "./check.ts";
import { run } from "./ds.ts";
import type { Driver, Mode, Problem } from "./probe.ts";
import type { Browse } from "./shot.ts";

const PAGES = ["", "components/badge/", "components/badge/long/"];

let server: Server;
let url: string;
let calls: string[];
let closed: number;
let found: Record<string, Problem[]>;
let status: Record<string, number>;

const fake = (): Driver => ({
  async shot() {
    throw new Error("no shot in check");
  },
  async check(target, mode: Mode) {
    calls.push(`check ${target} ${mode}`);
    return {
      status: status[target] ?? 200,
      problems: found[`${target} ${mode}`] ?? [],
    };
  },
  async close() {
    closed += 1;
  },
});

const browse = (over: Partial<Browse> = {}): Browse => ({
  url,
  cwd: "/",
  driver: async () => fake(),
  ...over,
});

beforeEach(async () => {
  calls = [];
  closed = 0;
  found = {};
  status = {};
  server = createServer((req, res) => {
    if (req.url === "/empty/design/workbench.json") {
      res.end(JSON.stringify({ pages: [] }));
      return;
    }
    if (req.url === "/text/design/workbench.json") {
      res.end("SECRET-TEXT");
      return;
    }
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
  server.closeAllConnections();
  await new Promise((done) => server.close(done));
});

describe("ds check", () => {
  it("R-S6 checks each page of workbench.json in both modes and gives exit 0 with no finding", async () => {
    const result = await check([], browse());
    expect(result).toEqual({
      code: 0,
      out: "ds check: 3 pages, 0 findings\n",
      err: "",
    });
    expect(calls).toHaveLength(6);
    expect(new Set(calls)).toEqual(
      new Set(
        PAGES.flatMap((page) =>
          ["dark", "light"].map((mode) => `check ${url}design/${page} ${mode}`),
        ),
      ),
    );
    expect(closed).toBe(1);
  });

  it("R-S6 gives exit 1 with the codes and counts of each finding, and no page text", async () => {
    const page = `${url}design/components/badge/`;
    found[`${page} dark`] = [
      { code: "axe:color-contrast", detail: "serious SECRET-TEXT" },
      { code: "axe:color-contrast", detail: "serious SECRET-TEXT" },
      { code: "csp", detail: "Refused SECRET-TEXT" },
    ];
    status[`${url}missing/`] = 404;
    const text = await check(["components/badge/", "/missing/"], browse());
    expect(text.code).toBe(1);
    expect(text.out).toBe(
      [
        "/design/components/badge/ dark axe:color-contrast 2",
        "/design/components/badge/ dark csp 1",
        "/missing/ dark status-404 1",
        "/missing/ light status-404 1",
        "ds check: 2 pages, 5 findings",
        "",
      ].join("\n"),
    );
    const json = await check(["--json", "components/badge/"], browse());
    expect(json.code).toBe(1);
    expect(JSON.parse(json.out)).toEqual({
      pages: 1,
      findings: [
        {
          page: "/design/components/badge/",
          mode: "dark",
          code: "axe:color-contrast",
          count: 2,
        },
        {
          page: "/design/components/badge/",
          mode: "dark",
          code: "csp",
          count: 1,
        },
      ],
    });
    expect(text.out + json.out).not.toContain("SECRET-TEXT");
  });

  it("R-S6 gives exit 2 for an unknown page, an unknown flag, no server or a failed browser", async () => {
    expect((await check(["components/none/"], browse())).code).toBe(2);
    expect((await check(["--bad"], browse())).code).toBe(2);
    const spare = createServer();
    await new Promise<void>((done) => spare.listen(0, "127.0.0.1", done));
    const port = (spare.address() as AddressInfo).port;
    await new Promise((done) => spare.close(done));
    const gone = browse({ url: `http://127.0.0.1:${port}/base/` });
    expect((await check([], gone)).code).toBe(2);
    const none = browse({ driver: () => Promise.reject(new Error("x")) });
    expect((await check([], none)).err).toContain("ds: no browser");
    for (const base of ["/empty/", "/text/"]) {
      const empty = browse({ url: url.replace("/base/", base) });
      expect(await check([], empty)).toEqual({
        code: 2,
        out: "",
        err: "ds: no pages to check\n",
      });
    }
  });

  it("R-S6 gives the finding load-failed for a page that fails, and goes on with the other pages", async () => {
    const page = `${url}design/components/badge/`;
    const broken = browse({
      driver: async () => ({
        ...fake(),
        check: (target, mode) =>
          target === page && mode === "dark"
            ? Promise.reject(new Error("SECRET-TEXT"))
            : fake().check(target, mode),
      }),
    });
    const result = await check([], broken);
    expect(result).toEqual({
      code: 1,
      out: "/design/components/badge/ dark load-failed 1\nds check: 3 pages, 1 findings\n",
      err: "",
    });
    expect(calls).toHaveLength(5);
    expect(closed).toBe(1);
  });

  it("R-S6 gives one finding for a page that does not load, and one page for each path", async () => {
    status[`${url}missing/`] = 404;
    found[`${url}missing/ dark`] = [
      { code: "http-404", detail: "/missing/" },
      { code: "console-error", detail: "SECRET-TEXT" },
    ];
    const result = await check(
      [
        "/missing",
        "/missing/",
        "components/badge/",
        "/design/components/badge",
      ],
      browse(),
    );
    expect(result.out).toBe(
      [
        "/missing/ dark status-404 1",
        "/missing/ light status-404 1",
        "ds check: 2 pages, 2 findings",
        "",
      ].join("\n"),
    );
  });

  it("R-S6 keeps the order of the pages when the checks end in another order", async () => {
    const wait = [30, 0, 20, 5, 10, 0];
    let index = 0;
    const slow = browse({
      driver: async () => ({
        ...fake(),
        check: async () => {
          await new Promise((done) => setTimeout(done, wait[index++] ?? 0));
          return { status: 0, problems: [] };
        },
      }),
    });
    const lines = (await check([], slow)).out.split("\n");
    expect(lines.slice(0, 6)).toEqual(
      PAGES.flatMap((page) =>
        ["dark", "light"].map((mode) => `/design/${page} ${mode} status-0 1`),
      ),
    );
  });

  it("R-S6 the ds command runs check with its browse option", async () => {
    const paths = { pkg: "/", site: "/" };
    const done = await run(["check", "--json"], { ...paths, browse: browse() });
    expect(JSON.parse(done.out)).toEqual({ pages: 3, findings: [] });
    expect((await run(["check"], paths)).code).toBe(2);
  });
});

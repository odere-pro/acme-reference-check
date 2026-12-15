import {
  mkdirSync,
  mkdtempSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { format } from "prettier";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { fixtureNames, run } from "./ds.ts";
import type { BuildResult } from "./serve.ts";

const BADGE = `import type { Props } from "./Badge.types.ts";

export const fixtures: Record<string, Props> = {
  default: { label: "SECRET-TEXT", tone: "pass" },
  long: {
    label: "SECRET-TEXT SECRET-TEXT",
    tone: "fail",
  },
};
`;

let top: string;
let pkg: string;
let site: string;
let checks: number;
let outcome: BuildResult;
let thrown: Error | undefined;

function put(path: string, text: string): void {
  mkdirSync(join(path, ".."), { recursive: true });
  writeFileSync(path, text);
}

const badge = () => join(pkg, "components", "Badge", "Badge.fixtures.ts");

function ds(...args: string[]) {
  const typecheck = async () => {
    checks += 1;
    if (thrown) throw thrown;
    return outcome;
  };
  return run(args, { pkg, site, typecheck });
}

beforeEach(() => {
  top = mkdtempSync(join(tmpdir(), "ds-fixture-"));
  pkg = join(top, "ui");
  site = join(top, "src");
  checks = 0;
  outcome = { ok: true, ms: 1 };
  thrown = undefined;
  put(join(pkg, "components", "Badge", "Badge.astro"), "<span />");
  put(badge(), BADGE);
  put(join(pkg, "layouts", "Frame", "Frame.astro"), "<div />");
  put(
    join(pkg, "layouts", "Frame", "Frame.fixtures.ts"),
    'export const fixtures = { long: { title: "x" } };\n',
  );
});

afterEach(() => {
  rmSync(top, { recursive: true, force: true });
});

describe("ds fixture add", () => {
  it("R-S6 adds a copy of the default fixture, formats the file and names the page and its aria files", async () => {
    const result = await ds("fixture", "add", "Badge", "wide-label", "--json");
    expect(result.code).toBe(0);
    expect(JSON.parse(result.out)).toEqual({
      result: "added",
      name: "Badge",
      fixture: "wide-label",
      page: "components/badge/wide-label/",
      aria: [
        "e2e/aria/design-components-badge-wide-label-dark.yml",
        "e2e/aria/design-components-badge-wide-label-light.yml",
      ],
    });
    expect(result.out).not.toContain("SECRET-TEXT");
    expect(checks).toBe(1);
    const text = readFileSync(badge(), "utf8");
    expect(fixtureNames(text)).toEqual(["default", "long", "wide-label"]);
    expect(text).toBe(
      BADGE.replace(
        "};\n",
        '  "wide-label": { label: "SECRET-TEXT", tone: "pass" },\n};\n',
      ),
    );
    expect(text).toBe(await format(text, { parser: "typescript" }));
    const plain = await ds("fixture", "add", "Badge", "short");
    expect(plain.code).toBe(0);
    expect(plain.out).toBe(
      [
        "added Badge short components/badge/short/",
        "aria e2e/aria/design-components-badge-short-dark.yml",
        "aria e2e/aria/design-components-badge-short-light.yml",
        "",
      ].join("\n"),
    );
  });

  it("R-S6 restores the old file and gives the code 1 when astro check fails", async () => {
    outcome = { ok: false, code: 1, ms: 1 };
    const result = await ds("fixture", "add", "Badge", "wide", "--json");
    expect(result.code).toBe(1);
    expect(JSON.parse(result.out)).toEqual({ result: "typecheck", code: 1 });
    expect(readFileSync(badge(), "utf8")).toBe(BADGE);
    const text = await ds("fixture", "add", "Badge", "wide");
    expect(text).toEqual({ code: 1, out: "", err: "ds: check typecheck 1\n" });
  });

  it("R-S6 gives the code 2 for a used or bad fixture name, an unknown component or no default", async () => {
    for (const args of [
      ["fixture"],
      ["fixture", "add", "Badge"],
      ["fixture", "remove", "Badge", "wide"],
      ["fixture", "add", "Badge", "long"],
      ["fixture", "add", "Badge", "default"],
      ["fixture", "add", "Badge", "Wide Label"],
      ["fixture", "add", "Badge", "wide-"],
      ["fixture", "add", "Badge", "a--b"],
      ["fixture", "add", "Badge", "1a"],
      ["fixture", "add", "Badge", "wide", "extra"],
      ["fixture", "add", "Nothing", "wide"],
      ["fixture", "add", "Frame", "wide"],
    ]) {
      const result = await ds(...args);
      expect(result.code, args.join(" ")).toBe(2);
      expect(result.out).toBe("");
      expect(result.err).toMatch(/^ds: /);
    }
    expect(checks).toBe(0);
    expect(readFileSync(badge(), "utf8")).toBe(BADGE);
  });

  it("R-S6 restores the old file and gives the code 1 with no text when a step throws", async () => {
    thrown = Object.assign(new Error("SECRET-TEXT"), { code: "ENOENT" });
    const spawned = await ds("fixture", "add", "Badge", "wide");
    expect(spawned).toEqual({ code: 1, out: "", err: "ds: failed ENOENT\n" });
    expect(readFileSync(badge(), "utf8")).toBe(BADGE);
    const broken = BADGE.replace("};\n", "};\nconst x = ;\n");
    writeFileSync(badge(), broken);
    const parsed = await ds("fixture", "add", "Badge", "wide");
    expect(parsed).toEqual({ code: 1, out: "", err: "ds: failed error\n" });
    expect(readFileSync(badge(), "utf8")).toBe(broken);
    const unchecked = await run(["fixture", "add", "Badge", "wide"], {
      pkg,
      site,
    });
    expect(unchecked).toEqual({ code: 2, out: "", err: "ds: no typecheck\n" });
  });

  it("R-S6 reads a fixtures object with satisfies or as const and a computed key", async () => {
    writeFileSync(
      badge(),
      'export const fixtures = {\n  ["default"]: { label: "a" },\n  ["wide"]: { label: "b" },\n} satisfies Record<string, object>;\n',
    );
    expect((await ds("fixture", "add", "Badge", "wide")).code).toBe(2);
    expect((await ds("fixture", "add", "Badge", "tall")).code).toBe(0);
    expect(fixtureNames(readFileSync(badge(), "utf8"))).toEqual([
      "default",
      "wide",
      "tall",
    ]);
    writeFileSync(
      badge(),
      'export const fixtures = ({ default: { label: "a" } }) as const;\n',
    );
    expect((await ds("fixture", "add", "Badge", "tall")).code).toBe(0);
    expect(fixtureNames(readFileSync(badge(), "utf8"))).toEqual([
      "default",
      "tall",
    ]);
  });
});

import {
  mkdirSync,
  mkdtempSync,
  readdirSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { format } from "prettier";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { run } from "./ds.ts";

const SOURCE = readFileSync(
  join(import.meta.dirname, "..", "tokens", "tokens.json"),
  "utf8",
);

let top: string;
let pkg: string;
let site: string;
let file: string;

function ds(...args: string[]) {
  return run(args, { pkg, site });
}

beforeEach(() => {
  top = mkdtempSync(join(tmpdir(), "ds-token-"));
  pkg = join(top, "ui");
  site = join(top, "src");
  mkdirSync(join(pkg, "tokens"), { recursive: true });
  mkdirSync(site, { recursive: true });
  file = join(pkg, "tokens", "tokens.json");
  writeFileSync(file, SOURCE);
  writeFileSync(join(site, "page.css"), "a { color: var(--ui-color-text); }\n");
});

afterEach(() => {
  rmSync(top, { recursive: true, force: true });
});

describe("ds token", () => {
  it("R-S6 gets the type and the value of a token as text or JSON", async () => {
    const text = await ds("token", "get", "mode-light.color.accent");
    expect(text).toEqual({
      code: 0,
      out: "mode-light.color.accent color #a84d2b\n",
      err: "",
    });
    const json = await ds("token", "get", "core.font.weight.regular", "--json");
    expect(json.code).toBe(0);
    expect(JSON.parse(json.out)).toEqual({
      path: "core.font.weight.regular",
      type: "fontWeight",
      value: 400,
    });
  });

  it("R-S6 sets a token, writes tokens.json in Prettier form and gives no value", async () => {
    const result = await ds(
      "token",
      "set",
      "mode-light.color.accent",
      "#9a4426",
      "--json",
    );
    expect(result.code).toBe(0);
    expect(JSON.parse(result.out)).toEqual({
      result: "saved",
      path: "mode-light.color.accent",
    });
    expect(result.out).not.toContain("#9a4426");
    const saved = readFileSync(file, "utf8");
    const tree = JSON.parse(saved);
    expect(tree["mode-light"].color.accent.$value).toBe("#9a4426");
    expect(saved).toBe(await format(saved, { parser: "json" }));
    const number = await ds("token", "set", "core.font.weight.regular", "450");
    expect(number.out).toBe("saved core.font.weight.regular\n");
    expect(
      JSON.parse(readFileSync(file, "utf8")).core.font.weight.regular,
    ).toEqual({ $type: "fontWeight", $value: 450 });
    expect(readdirSync(join(pkg, "tokens"))).toEqual(["tokens.json"]);
  });

  it("R-S6 gives the code 1, the check name and the count, and keeps the file when a check fails", async () => {
    const text = await ds("token", "set", "mode-light.color.text", "#fafaf9");
    expect(text.code).toBe(1);
    expect(text.out).toBe("");
    expect(text.err).toMatch(/^ds: check contrast \d+\n$/);
    const json = await ds(
      "token",
      "set",
      "mode-light.color.text",
      "#fafaf9",
      "--json",
    );
    expect(json.code).toBe(1);
    expect(JSON.parse(json.out)).toMatchObject({ result: "contrast" });
    expect(json.out).not.toContain("#fafaf9");
    expect(readFileSync(file, "utf8")).toBe(SOURCE);
    expect(readdirSync(join(pkg, "tokens"))).toEqual(["tokens.json"]);
    writeFileSync(join(site, "bad.css"), "a { color: var(--ui-nothing); }\n");
    const lint = await ds("token", "set", "mode-light.color.accent", "#9a4426");
    expect(lint).toEqual({ code: 1, out: "", err: "ds: check lint 1\n" });
    expect(readFileSync(file, "utf8")).toBe(SOURCE);
  });

  it("R-S6 gives the code 2 for an unknown path, a group, a bad value or bad use", async () => {
    for (const args of [
      ["token"],
      ["token", "get"],
      ["token", "paint", "mode-light.color.accent"],
      ["token", "get", "mode-light.color.nothing"],
      ["token", "get", "mode-light.color"],
      ["token", "get", "$metadata.tokenSetOrder"],
      ["token", "get", "mode-light.color.accent", "extra"],
      ["token", "set", "mode-light.color.accent"],
      ["token", "set", "core.font.weight.regular", "heavy"],
      ["token", "set", "mode-light.color.accent", "#000", "extra"],
      ["token", "set", "core.font.weight.regular", "null"],
      ["token", "set", "core.font.weight.regular", '{"a":1}'],
      ["token", "set", "core.font.weight.regular", '"heavy"'],
      ["token", "set", "core.font.sans", "5"],
      ["token", "set", "core.font.sans", "[]"],
      ["token", "set", "core.space.1", "1px;}body{display:none}a{x:1"],
      ["token", "set", "core.font.sans", '["a;}b{"]'],
    ]) {
      const result = await ds(...args);
      expect(result.code, args.join(" ")).toBe(2);
      expect(result.out).toBe("");
      expect(result.err).toMatch(/^ds: /);
    }
    expect(readFileSync(file, "utf8")).toBe(SOURCE);
  });

  it("R-S6 gives the code 2 when tokens.json or the site folder is missing or broken", async () => {
    rmSync(site, { recursive: true });
    const noSite = await ds("token", "set", "mode-light.color.accent", "#000");
    expect(noSite).toEqual({
      code: 2,
      out: "",
      err: `ds: no site folder ${site}\n`,
    });
    writeFileSync(file, '{"a": SECRET-TEXT}');
    const broken = await ds("token", "get", "a");
    expect(broken).toEqual({
      code: 2,
      out: "",
      err: "ds: cannot read tokens/tokens.json\n",
    });
    rmSync(file);
    expect((await ds("token", "get", "a")).code).toBe(2);
  });

  it("R-S6 lints the package folder and gives the build check with no count", async () => {
    writeFileSync(join(pkg, "bad.css"), "a { color: var(--ui-nothing); }\n");
    const lint = await ds("token", "set", "mode-light.color.accent", "#9a4426");
    expect(lint.err).toBe("ds: check lint 1\n");
    rmSync(join(pkg, "bad.css"));
    const build = await ds(
      "token",
      "set",
      "mode-light.color.accent",
      "{core.color.nothing}",
      "--json",
    );
    expect(build).toEqual({ code: 1, out: '{"result":"build"}\n', err: "" });
    expect(readFileSync(file, "utf8")).toBe(SOURCE);
  });
});

import { pathToFileURL } from "node:url";
import { describe, expect, it } from "vitest";
import { guideHref, guideLinks } from "./links.ts";

const pluginFor = (path: string | undefined) =>
  guideLinks("/pkg/docs")({
    fileURL: path === undefined ? undefined : pathToFileURL(path),
  });

describe("guideline links", () => {
  it("R-S6 points a link to a guideline file at the page of that guideline", () => {
    expect(guideHref("motion.md")).toBe("../motion/");
    expect(guideHref("./motion.md")).toBe("../motion/");
    expect(guideHref("text-style.md#labels")).toBe("../text-style/#labels");
  });

  it("R-S6 keeps each link to another host, an anchor or an absolute path", () => {
    for (const href of ["https://example.org/a.md", "#top", "/a/", undefined])
      expect(guideHref(href)).toBeUndefined();
  });

  it("R-S6 gives no page for a link to another file of the package", () => {
    expect(guideHref("../tokens/AGENTS.md")).toBe("");
    expect(guideHref("../layouts/Frame/AGENTS.md")).toBe("");
  });

  it("R-S6 changes the links of the files in the docs folder only", () => {
    expect(pluginFor("/site/docs/a.md")).toBeNull();
    expect(pluginFor("/pkg/docs/deep/a.md")).toBeNull();
    expect(pluginFor(undefined)).toBeNull();
    const plugin = pluginFor("/pkg/docs/principles.md");
    const set: unknown[] = [];
    const context = {
      setProperty: (_: object, key: string, value: unknown) =>
        set.push([key, value]),
      replaceNode: (_: object, nodes: object[]) => set.push(["text", nodes]),
    };
    expect(plugin?.element.filter).toEqual(["a"]);
    plugin?.element.visit({ properties: { href: "motion.md" } }, context);
    plugin?.element.visit({ properties: { href: "#top" } }, context);
    plugin?.element.visit({}, context);
    const text = { type: "text", value: "tokens/AGENTS.md" };
    plugin?.element.visit(
      { properties: { href: "../tokens/AGENTS.md" }, children: [text] },
      context,
    );
    plugin?.element.visit({ properties: { href: "../a.md" } }, context);
    expect(set).toEqual([
      ["href", "../motion/"],
      ["text", [text]],
      ["text", []],
    ]);
  });
});

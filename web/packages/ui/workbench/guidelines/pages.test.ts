import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { experimental_AstroContainer } from "astro/container";
import { describe, expect, it } from "vitest";
import { workbench } from "../registry.ts";
import { guideHref } from "./links.ts";
import { CHANGES, GUIDELINES, GUIDES } from "./pages.ts";

const docs = join(import.meta.dirname, "..", "..", "docs");

const files = readdirSync(docs)
  .filter((file) => file.endsWith(".md") && file !== "AGENTS.md")
  .sort();

describe("guideline pages", () => {
  it("R-S6 gives one guideline page for each Markdown file of docs/, in name order", () => {
    expect(GUIDES.map((guide) => guide.page)).toEqual(
      files.map((file) => `guidelines/${file.replace(/\.md$/, "")}/`),
    );
  });

  it("R-S6 names each guideline page with the h1 of its file and keeps its description", () => {
    const motion = GUIDES.find((guide) => guide.page === "guidelines/motion/");
    expect(motion?.name).toBe("Motion");
    expect(motion?.description).toContain("motion");
    expect(CHANGES.map((file) => file.name)).toEqual(["Changelog"]);
    expect(CHANGES[0]?.description).toContain("changes");
  });

  it("R-S6 adds the guideline, site and changes pages to the menu and to workbench.json", () => {
    const pages = [...GUIDES.map((guide) => guide.page), "site/", "changes/"];
    expect(GUIDELINES.map((link) => link.page)).toEqual(pages);
    expect(workbench([]).pages).toEqual(expect.arrayContaining(pages));
  });

  it("R-S6 renders each guideline and the changes with no script, no style attribute and no event handler", async () => {
    const container = await experimental_AstroContainer.create();
    for (const { Content } of [...GUIDES, ...CHANGES]) {
      const html = await container.renderToString(Content);
      expect(html).toContain("<h1");
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=|<script/i);
    }
  });

  it("R-S6 gives each guideline page a menu name and a description of its own", () => {
    for (const guide of GUIDES) {
      expect(guide.name, guide.page).not.toBe("");
      expect(guide.description, guide.page).not.toBe("");
    }
    expect(new Set(GUIDES.map((guide) => guide.name)).size).toBe(GUIDES.length);
  });

  it("R-S6 points each relative link of a guideline at a guideline page or at a package file outside docs/", () => {
    const names = GUIDES.map((guide) => guide.page.split("/")[1]);
    for (const file of files)
      for (const [, href] of readFileSync(join(docs, file), "utf8").matchAll(
        /\]\(([^)\s]+)\)/g,
      )) {
        const target = guideHref(href);
        if (target === undefined) continue;
        if (target === "") expect(href, `${file} ${href}`).toMatch(/^\.\.\//);
        else expect(names, `${file} ${href}`).toContain(target.split("/")[1]);
      }
  });
});

import { describe, expect, it } from "vitest";
import { docFrontmatter } from "./frontmatter";
import type { UiNode } from "../../lib/nodes";
import { diagramNames, docImages, withoutDiagrams } from "./images";
import { docFolder, docNodes, docPage, navGroups, type DocSource } from "./nav";

const good = {
  description: "The design of the site.",
  tags: ["design", "docs"],
  timestamp: new Date("2026-12-15T01:43:51Z"),
};
const source = (
  collection: DocSource["collection"],
  id: string,
  filePath: string,
): DocSource => ({
  collection,
  id,
  body: `Intro.\n\n# Title of \`${id}\`\n\nText.`,
  filePath,
  description: "d.",
});

describe("docs pages", () => {
  it("R-S4 accepts the frontmatter of description, tags and timestamp", () => {
    expect(docFrontmatter.parse(good).tags).toEqual(["design", "docs"]);
    expect(
      docFrontmatter.parse({ ...good, timestamp: "2026-12-15T01:43:51Z" })
        .timestamp,
    ).toEqual(good.timestamp);
  });

  it("R-S4 fails the build on a doc with a missing or extra frontmatter key", () => {
    const noTags = Object.fromEntries(
      Object.entries(good).filter(([key]) => key !== "tags"),
    );
    expect(docFrontmatter.safeParse(noTags).success).toBe(false);
    expect(docFrontmatter.safeParse({ ...good, title: "x" }).success).toBe(
      false,
    );
    expect(
      docFrontmatter.safeParse({ ...good, description: "No period" }).success,
    ).toBe(false);
    expect(docFrontmatter.safeParse({ ...good, tags: [] }).success).toBe(false);
    expect(
      docFrontmatter.safeParse({ ...good, timestamp: "not a time" }).success,
    ).toBe(false);
  });

  it("R-S4 gives each doc a slug, a link under the site base and a title", () => {
    const adr = docPage(
      source("adr", "0025-astro", "../docs/adr/0025-astro.md"),
      "/site/",
    );
    expect(adr).toMatchObject({
      slug: "adr/0025-astro",
      href: "/site/docs/adr/0025-astro/",
      title: "Title of 0025-astro",
      folder: "docs/adr",
    });
    expect(
      docPage(source("docs", "usage", "../docs/usage.md"), "/").folder,
    ).toBe("docs");
  });

  it("R-S4 stops on a doc with no title or outside the docs folder", () => {
    expect(() =>
      docPage(
        { ...source("docs", "x", "../docs/x.md"), body: "No title" },
        "/",
      ),
    ).toThrow("the doc has no title: x");
    expect(() => docFolder("../web/x.md")).toThrow("not in the docs folder");
    expect(() => docFolder("docs")).toThrow("not in the docs folder");
  });

  it("R-S4 groups the links by folder, docs first, then by slug", () => {
    const links = [
      source("adr", "0002-b", "../docs/adr/0002-b.md"),
      source("docs", "usage", "../docs/usage.md"),
      source("adr", "0001-a", "../docs/adr/0001-a.md"),
      source("docs", "plan/astro/tasks", "../docs/plan/astro/TASKS.md"),
      source("docs", "faq", "../docs/faq.md"),
    ].map((s) => docPage(s, "/"));
    expect(
      navGroups(links).map((g) => [g.folder, g.links.map((l) => l.slug)]),
    ).toEqual([
      ["docs", ["faq", "usage"]],
      ["docs/adr", ["adr/0001-a", "adr/0002-b"]],
      ["docs/plan/astro", ["plan/astro/tasks"]],
    ]);
  });

  it("R-S4 keeps the body out of the navigation links", () => {
    const [group] = navGroups([
      docPage(source("docs", "faq", "../docs/faq.md"), "/"),
    ]);
    expect(group?.links[0]).not.toHaveProperty("body");
  });

  it("R-S4 stops on a doc that holds a widget line of the parts", () => {
    const text = { type: "text" as const, value: "x" };
    expect(docNodes([text], "faq")).toEqual([text]);
    expect(() =>
      docNodes([{ type: "widget", name: "faq", arg: "" }], "faq"),
    ).toThrow("the doc holds a widget line of the parts: faq");
  });

  it("R-S4 shows each diagram image of a doc as the diagram widget with the alt text as the caption", () => {
    const img = (src: string) => ({
      type: "element" as const,
      tag: "img",
      attrs: { src, alt: "Flow: the steps" },
      children: [],
    });
    const para = (...children: UiNode[]): UiNode => ({
      type: "element",
      tag: "p",
      attrs: {},
      children,
    });
    const names = new Set(["flow"]);
    expect(docImages([para(img("diagrams/flow.svg"))], names)).toEqual([
      {
        type: "widget",
        name: "diagram",
        arg: "flow",
        caption: "Flow: the steps",
      },
    ]);
    expect(docImages([para(img("other.svg"))], names)).toEqual([
      para(img("other.svg")),
    ]);
    expect(() => docImages([para(img("diagrams/none.svg"))], names)).toThrow(
      "missing diagram: none.svg",
    );
    expect(() =>
      docImages(
        [para({ type: "text", value: "a" }, img("diagrams/flow.svg"))],
        names,
      ),
    ).toThrow("a diagram stands alone in its paragraph: flow.svg");
    expect(() =>
      docImages(
        [para(img("diagrams/flow.svg")), para(img("diagrams/flow.svg"))],
        names,
      ),
    ).toThrow("the doc shows a diagram 2 times: flow.svg");
  });

  it("R-S4 drops each diagram paragraph from a text that a part shows", () => {
    const img: UiNode = {
      type: "element",
      tag: "img",
      attrs: { src: "diagrams/flow.svg", alt: "a" },
      children: [],
    };
    const text: UiNode = { type: "text", value: "t" };
    const p = (...children: UiNode[]): UiNode => ({
      type: "element",
      tag: "p",
      attrs: {},
      children,
    });
    const section: UiNode = {
      type: "element",
      tag: "section",
      attrs: {},
      children: [p(img), p(text)],
    };
    expect(withoutDiagrams([p(img), section])).toEqual([
      { ...section, children: [p(text)] },
    ]);
  });

  it("R-S4 finds each diagram name of docs/diagrams", () => {
    expect(diagramNames()).toContain("data-flow");
    expect([...diagramNames()].every((name) => /^[\w-]+$/.test(name))).toBe(
      true,
    );
  });
});

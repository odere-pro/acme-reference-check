import { describe, expect, it, vi } from "vitest";
import { textOf } from "../../lib/nodes";
import { homeParts, sectionsOf, unique } from "./home";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

const PAGES: Record<string, string> = {
  index:
    "---\ndescription: x\n---\n\n# Idea and framing\n\nThe lead\nof the part.\n\nIntro text.\n\n### Note\n\n## The idea\n\nText.\n\n### Note\n\n{{sidecar}}\n",
  faq: "# FAQ\n\nAnswers.\n\n{{faq}}\n",
};

describe("home page parts", () => {
  it("R-S4 makes each id unique with a number", () => {
    const seen = new Set<string>();
    expect(
      ["The idea", "The idea", "Part Run and test"].map((t) => unique(t, seen)),
    ).toEqual(["the-idea", "the-idea-2", "part-run-and-test"]);
    expect(unique("!!", seen)).toBe("section");
  });

  it("R-S4 splits the nodes at each h2 into sections and gives each h3 an id", () => {
    const h = (tag: string, value: string) => ({
      type: "element" as const,
      tag,
      attrs: {},
      children: [{ type: "text" as const, value }],
    });
    const { intro, sections } = sectionsOf(
      [h("p", "a"), h("h2", "One"), h("h3", "Sub"), h("h2", "One")],
      new Set(),
    );
    expect(intro).toEqual([h("p", "a")]);
    expect(sections.map((s) => [s.id, s.label])).toEqual([
      ["one", "One"],
      ["one-2", "One"],
    ]);
    expect(sections[0]?.nodes).toEqual([
      {
        ...h("h3", "Sub"),
        attrs: { id: "sub" },
        children: [
          { type: "text", value: "Sub" },
          { type: "text", value: " " },
          {
            type: "element",
            tag: "a",
            attrs: {
              class: "anchor",
              href: "#sub",
              "aria-label": "Link to: Sub",
            },
            children: [{ type: "text", value: "#" }],
          },
        ],
      },
    ]);
    expect(textOf([{ type: "widget", name: "x", arg: "" }])).toBe("");
  });

  it("R-S4 builds the parts in the data order with the kicker, the lead and the sections", async () => {
    const parts = await homeParts((name) => PAGES[name] ?? "");
    expect(parts.map((p) => [p.id, p.number, p.label, p.kicker])).toEqual([
      ["part-idea", "1", "1 Idea · 3 min", "1 · Idea · 3 min"],
      ["part-faq", "2", "2 FAQ", "2 · FAQ"],
    ]);
    const [idea, faq] = parts;
    expect(idea?.title).toBe("Idea and framing");
    expect(idea?.lead).toBe("The lead of the part.");
    expect(JSON.stringify(idea?.intro)).toContain('"id":"note"');
    expect(idea?.sections.map((s) => s.id)).toEqual(["the-idea", "pipeline"]);
    expect(JSON.stringify(idea?.sections[0]?.nodes)).toContain('"id":"note-2"');
    expect(JSON.stringify(idea?.sections[0]?.nodes)).toContain(
      "The sidecar and the kernel",
    );
    expect(faq?.sections.map((s) => s.label)).toEqual([
      "For users",
      "For reviewers",
    ]);
  });
});

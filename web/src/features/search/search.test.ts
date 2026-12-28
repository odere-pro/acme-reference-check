import { describe, expect, it } from "vitest";
import type { UiNode } from "../../lib/nodes";
import type { HomePart } from "../presentation/home";
import { FILTERS, ICONS, searchGroups, type SearchData } from "./search";

const text = (value: string): UiNode => ({ type: "text", value });
const el = (
  tag: string,
  attrs: Record<string, string>,
  ...children: UiNode[]
): UiNode => ({ type: "element", tag, attrs, children });

const PART: HomePart = {
  id: "part-docs",
  source: "web/src/content/parts/docs.md",
  number: "4",
  label: "4 Docs · 2 min",
  title: "The docs",
  lead: "Lead.",
  intro: [],
  sections: [
    {
      id: "reference",
      label: "Reference",
      nodes: [
        el(
          "h3",
          { id: "each-make-target" },
          text("Each make target"),
          text(" "),
          el("a", { class: "anchor", href: "#each-make-target" }, text("#")),
        ),
        el("div", {}, { type: "widget", name: "make", arg: "" }),
      ],
    },
  ],
};
const DATA: SearchData = {
  make: [{ target: "check", help: "The gate" }],
  faq: [
    { number: 7, role: "GP", question: "What is `make check`?", answer: "A." },
  ],
  review: [
    {
      id: "case-10",
      split: "dev",
      tags: "negation",
      clinical_question: "present",
      current_medication: "present",
      ecg: "present",
      recent_labs: "present",
      result: "FAIL",
      model_misses: "",
      baseline_misses: "",
    },
  ],
};

describe("search results", () => {
  it("R-S4 lists each part, section and heading with a link to its ID", () => {
    const [sections] = searchGroups([PART], DATA);
    expect(sections).toEqual({
      label: "Sections",
      items: [
        {
          label: "The docs",
          href: "#part-docs",
          context: "Part 4",
          filter: "section",
          icon: ICONS.section,
        },
        {
          label: "Reference",
          href: "#reference",
          context: "The docs",
          filter: "section",
          icon: ICONS.section,
        },
        {
          label: "Each make target",
          href: "#each-make-target",
          context: "Reference",
          filter: "section",
          icon: ICONS.section,
        },
      ],
    });
  });

  it("R-S4 links each make target to the heading above the table of the targets", () => {
    const groups = searchGroups([PART], DATA);
    expect(groups[1]?.items).toEqual([
      {
        label: "make check",
        href: "#each-make-target",
        context: "The gate",
        filter: "target",
        icon: ICONS.target,
      },
    ]);
    const bare = searchGroups([{ ...PART, sections: [] }], DATA);
    expect(bare[1]?.items[0]).not.toHaveProperty("href");
  });

  it("R-S4 links each question and each case to its ID", () => {
    const groups = searchGroups([PART], DATA);
    expect(groups[2]?.items).toEqual([
      {
        label: "What is make check?",
        href: "#q7",
        context: "GP",
        endText: "Q7",
        filter: "question",
        icon: ICONS.question,
      },
    ]);
    expect(groups[3]?.items).toEqual([
      {
        label: "case-10",
        href: "#case-10",
        context: "dev, negation",
        endText: "FAIL",
        filter: "case",
        icon: ICONS.case,
      },
    ]);
  });

  it("R-S4 has one filter for each kind of result, and no group without a result", () => {
    const groups = searchGroups([PART], { ...DATA, faq: [], review: [] });
    expect(groups.map((group) => group.label)).toEqual([
      "Sections",
      "Make targets",
    ]);
    const kinds = new Set(
      searchGroups([PART], DATA).flatMap((group) =>
        group.items.map((item) => item.filter),
      ),
    );
    expect(FILTERS.slice(1).map((filter) => filter.value)).toEqual([...kinds]);
    expect(FILTERS[0]?.value).toBe("");
  });
});

import { describe, expect, it } from "vitest";
import type { Dataset } from "../../data/schema";
import type { UiNode } from "../../lib/nodes";
import { html } from "../../lib/test-html";
import { evidenceMarkdown, facets, noteView, reviewNotes } from "./review";
import { markVerdicts } from "./verdicts";

type ReviewRow = Dataset<"review">[number];
const row = (
  id: string,
  split: "dev" | "test",
  tags: string,
  result: "PASS" | "FAIL",
): ReviewRow => ({
  id,
  split,
  tags,
  clinical_question: "present",
  current_medication: "present",
  ecg: "missing",
  recent_labs: "present",
  result,
  model_misses: "",
  baseline_misses: "1",
});
const note = {
  text: "Referral for [NAME-1], [PNR-1].",
  medications: [{ text: "Ramipril 5 mg", status: "active" as const }],
  labs: [{ code: "2345-7", effective: "2026-10-14" }],
};

describe("data review", () => {
  it("R-S4 shows the masked note of a case with its medicines and labs", () => {
    expect(noteView("case-01", note)).toEqual({
      id: "note-case-01",
      text: "Referral for [NAME-1], [PNR-1].",
      medications: ["Ramipril 5 mg (active)"],
      labs: ["2345-7, 2026-10-14"],
    });
    expect(
      noteView("case-02", { text: "t", medications: [], labs: [] }),
    ).toMatchObject({ medications: ["None"], labs: ["None"] });
  });

  it("R-S4 gives one masked note for each review row and stops when one is missing", () => {
    const rows = [row("case-01", "dev", "complete", "PASS")];
    expect(reviewNotes(rows, { "case-01": note }).map((n) => n.id)).toEqual([
      "note-case-01",
    ]);
    expect(() =>
      reviewNotes([row("case-09", "dev", "x", "PASS")], { "case-01": note }),
    ).toThrow("no masked note: case-09");
  });

  it("R-S4 lists the filter values of the review table", () => {
    const rows = [
      row("case-01", "test", "missing injection", "FAIL"),
      row("case-02", "dev", "complete", "PASS"),
    ];
    expect(facets(rows)).toEqual({
      split: ["dev", "test"],
      tags: ["complete", "injection", "missing"],
      result: ["FAIL", "PASS"],
    });
  });

  it("R-S4 drops the Bottom line label of the evidence", () => {
    expect(evidenceMarkdown("**Bottom line:** the eval ran.")).toBe(
      "the eval ran.",
    );
  });

  it("R-S4 marks each verdict cell good or bad with a badge", () => {
    const cell = (value: string): UiNode => ({
      type: "element",
      tag: "td",
      attrs: {},
      children: [{ type: "text", value }],
    });
    const nodes: UiNode[] = [
      {
        type: "element",
        tag: "tr",
        attrs: {},
        children: [cell("0.950 PASS"), cell("0.900 FAIL"), cell("pass_k")],
      },
      { type: "text", value: "x" },
    ];
    expect(html(markVerdicts(nodes))).toBe(
      '<tr><td class="good">0.950 <span class="badge PASS">PASS</span></td><td class="bad">0.900 <span class="badge FAIL">FAIL</span></td><td>pass_k</td></tr>x',
    );
  });
});

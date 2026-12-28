import { describe, expect, it, vi } from "vitest";
import type { UiNode } from "../../lib/nodes";
import { calloutOf } from "./callout";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

const text = (value: string): UiNode => ({ type: "text", value });
const el = (tag: string, ...children: UiNode[]): UiNode => ({
  type: "element",
  tag,
  attrs: {},
  children,
});
const quote = (label: string): UiNode =>
  el(
    "blockquote",
    text("\n"),
    el("p", el("strong", text(label)), text(" Do not.")),
    el("p", text("More.")),
  );

describe("callouts", () => {
  it("R-S4 makes a callout from a quote that starts with a warning label", () => {
    expect(calloutOf(quote("Warning:"))).toEqual({
      label: "Warning",
      icon: "warning",
      nodes: [el("p", text(" Do not.")), el("p", text("More."))],
    });
    expect(calloutOf(quote("Before you start:"))?.icon).toBe("info");
  });

  it("R-S4 keeps every other quote as a quote", () => {
    expect(calloutOf(quote("Note:"))).toBeUndefined();
    expect(calloutOf(el("blockquote"))).toBeUndefined();
    expect(calloutOf(el("blockquote", el("p", text("x"))))).toBeUndefined();
    expect(calloutOf(el("p", el("strong", text("Warning:"))))).toBeUndefined();
  });
});

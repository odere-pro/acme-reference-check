import type { AstroComponentFactory } from "astro/runtime/server/index.js";
import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import { withoutScope } from "../../lib/test-html";
import Signals from "../practices/Signals.astro";
import Evals from "./Evals.astro";
import Review from "./Review.astro";
import { filterLabel, spacedHead } from "./tones";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);
vi.mock("../../data/csv", () => ({
  csvOf: (name: string) =>
    name === "review"
      ? "id,tags,ecg,result\ncase-01,complete,present,PASS\ncase-02,conflict,stated_absent,FAIL\n"
      : "metric,status\nrecall_missing,PASS\np95_latency_s,REPORT\n",
}));

async function render(component: AstroComponentFactory): Promise<string> {
  const container = await AstroContainer.create();
  return withoutScope(await container.renderToString(component));
}

describe("data and practices widgets", () => {
  it("R-S4 writes the filter labels and the table head with spaces", () => {
    expect(["PASS", "FAIL", "stated_absent"].map(filterLabel)).toEqual([
      "Pass",
      "Fail",
      "stated absent",
    ]);
    expect(spacedHead("model_misses,a_b\nx_y,1")).toBe(
      "model misses,a b\nx_y,1",
    );
  });

  it("R-S4 shows the cases with the filters, the status badges and one masked note for each case", async () => {
    const html = await render(Review);
    expect(html).toContain('data-target="review-cases"');
    expect(html).toContain('data-count="{shown} of {total} cases"');
    expect(html).toContain('data-value aria-pressed="true">All');
    expect(html).toMatch(/data-value="stated_absent"[^>]*>stated absent/);
    expect(html).toContain('<tr data-tags="FAIL conflict">');
    expect(html).toMatch(/data-tone="warn"[^>]*>\s*stated_absent/);
    expect(html).toContain('<template id="note-case-01">');
    expect(html).toContain(
      "<blockquote>Referral to cardiology for [NAME-1].</blockquote>",
    );
    expect(html).toContain("<li>Drug A 5 mg (active)</li>");
    expect(html).toContain("<li>lab-1, 2026-01-02</li>");
    expect(html).toContain("data/review.csv");
  });

  it("R-S4 shows each eval metric with a badge and the CSV link", async () => {
    const html = await render(Evals);
    expect(html).toMatch(/data-tone="neutral"[^>]*>\s*REPORT/);
    expect(html).toContain("data/evals.csv");
  });

  it("R-S4 draws the signals against their targets", async () => {
    const html = await render(Signals);
    expect(html).toContain(
      "Signals: the baseline of this repo against the target",
    );
    expect(html).toContain("Lines of a change");
    expect(html).toContain("Baseline here");
    expect(html).toContain("data/signals.csv");
  });
});

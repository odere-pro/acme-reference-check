import type { AstroComponentFactory } from "astro/runtime/server/index.js";
import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import { withoutScope } from "../../lib/test-html";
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

describe("data widgets", () => {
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
    expect(html).toContain('data-table="review-cases"');
    expect(html).toContain('data-count="{shown} of {total} {caption}"');
    expect(html).toContain('aria-pressed="true" data-value>');
    expect(html).toMatch(
      /data-value="stated_absent"[^>]*><span data-part="label">stated absent/,
    );
    expect(html).toContain('<tr data-values="FAIL conflict">');
    expect(html).toMatch(/data-tone="warn"[^>]*>.*?<span>stated_absent/);
    expect(html).toContain('<template id="note-case-01">');
    expect(html).toContain("<h3>case-01</h3>");
    expect(html).toMatch(
      /<button[^>]*data-case-close[^>]*>\s*<span data-part="label">Close/,
    );
    expect(html).toContain(
      '<blockquote class="ui-quote">Referral to cardiology for [NAME-1].</blockquote>',
    );
    expect(html).toContain("<li>Drug A 5 mg (active)</li>");
    expect(html).toContain("<li>lab-1, 2026-01-02</li>");
    expect(html).toContain("<h4>Input: the FHIR bundle, masked</h4>");
    expect(html).toContain(
      '<pre class="bundle" tabindex="0"><code>{ &quot;fullUrl&quot;: &quot;urn:uuid:7f1c0a52-0001-4a00-8000-000000000001&quot; }</code></pre>',
    );
    expect(html).not.toContain(".csv");
  });

  it("R-S4 shows each eval metric with a badge and no CSV link", async () => {
    const html = await render(Evals);
    expect(html).toMatch(/data-tone="neutral"[^>]*><span>REPORT/);
    expect(html).not.toContain(".csv");
  });
});

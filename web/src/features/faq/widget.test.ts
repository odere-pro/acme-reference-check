import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import { html, withoutScope } from "../../lib/test-html";
import Faq from "./Faq.astro";
import { answerParts, item } from "./nodes";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

async function render(component: typeof Faq): Promise<string> {
  const container = await AstroContainer.create();
  return withoutScope(await container.renderToString(component));
}

describe("FAQ widget", () => {
  it("R-S4 shows each role as a heading with its numbered questions and answers", async () => {
    const html = await render(Faq);
    expect(html.match(/<h2>/g)).toHaveLength(2);
    expect(html).toContain("<h2>For users</h2>");
    expect(html).toContain(
      '<div class="qa" id="q1"><p class="q"><a href="#q1" class="ui-link">Q1</a> What is <code>make check</code>?</p>',
    );
    expect(html).toContain('<p class="a">The <strong>one</strong> gate.</p>');
    expect(html).toContain(
      '<p class="q"><a href="#q3" class="ui-link">Q3</a> Q three?</p>',
    );
    expect(html).not.toContain('class="src"');
  });

  it("R-S4 splits the source of an answer from its text", () => {
    expect(
      answerParts("Run it. Source: `docs/usage.md`, status table."),
    ).toEqual({
      body: "Run it.",
      source: "Source: `docs/usage.md`, status table.",
    });
    expect(answerParts("One. Sources: `a.md`, `b.md`.").source).toBe(
      "Sources: `a.md`, `b.md`.",
    );
    expect(answerParts("No file.")).toEqual({ body: "No file." });
  });

  it("R-S4 shows the source of an answer in a line of its own", async () => {
    const out = html([
      await item(7, "Why?", "Because. Source: `docs/usage.md`."),
    ]);
    expect(out).toContain('<p class="a">Because.</p>');
    expect(out).toMatch(/<p class="src">Source: .*usage\.md.*<\/p>/);
  });
});

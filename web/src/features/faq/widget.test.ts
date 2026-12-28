import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import { html, withoutScope } from "../../lib/test-html";
import Faq from "./Faq.astro";
import { answerParts, faqNodes, item } from "./nodes";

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
      '<div class="qa" id="q1" data-role="1"><p class="q"><a href="#q1" class="ui-link">Q1</a> What is <button type="button" class="copy-inline" data-copy-inline aria-label="Copy make check"><code>make check</code></button>?</p>',
    );
    expect(html).toContain('<p class="a">The <strong>one</strong> gate.</p>');
    expect(html).toContain(
      '<p class="q"><a href="#q3" class="ui-link">Q3</a> Q three?</p>',
    );
    expect(html).not.toContain('class="src"');
  });

  it("R-S4 shows one chip for all roles and one chip for each role, with the count of the questions", async () => {
    const html = await render(Faq);
    expect(html).toMatch(/<div class="ui-filter-bar"[^>]* hidden[^>]*>/);
    const chips = [
      ...html.matchAll(/<button[^>]*data-role(?:="(\d+)")?[^>]*>/g),
    ];
    expect(chips.map((chip) => chip[1])).toEqual([undefined, "1", "2"]);
    expect(chips.map((chip) => /aria-pressed="true"/.test(chip[0]))).toEqual([
      true,
      false,
      false,
    ]);
    expect(html).toMatch(
      /data-variant="chip"[^>]*><span data-part="label">For users<\/span>/,
    );
    expect(html).toMatch(
      /<p role="status" data-template="\{shown\} of \{total\} questions">3 of 3 questions<\/p>/,
    );
    expect(html.match(/data-role="2"/g)).toHaveLength(2);
  });

  it("R-S4 gives the home page the chips first, then each role", async () => {
    const nodes = await faqNodes();
    expect(nodes[0]).toEqual({ type: "widget", name: "faq", arg: "roles" });
    expect(nodes[1]).toMatchObject({ tag: "h2" });
    const container = await AstroContainer.create();
    const html = await container.renderToString(Faq, {
      props: { arg: "roles" },
    });
    expect(html).toContain("data-faq-roles");
    expect(html).not.toContain('class="qa"');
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

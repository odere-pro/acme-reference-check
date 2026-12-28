import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import { withoutScope } from "../../lib/test-html";
import { inlineNodes, markdownNodes } from "./markdown";
import Prose from "./Prose.astro";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

describe("presentation Markdown", () => {
  it("R-S4 renders Markdown to nodes and links a repo file to GitHub", async () => {
    const [p] = await markdownNodes("See `astro.config.mjs`.", "web");
    expect(JSON.stringify(p)).toContain(
      "https://github.com/example/repo/blob/main/web/astro.config.mjs",
    );
  });

  it("R-S4 unwraps one paragraph and keeps more blocks as they are", async () => {
    expect(await inlineNodes("**a** b")).toEqual([
      {
        type: "element",
        tag: "strong",
        attrs: {},
        children: [{ type: "text", value: "a" }],
      },
      { type: "text", value: " b" },
    ]);
    expect(await inlineNodes("a\n\nb")).toHaveLength(3);
  });

  it("R-S4 wraps the text in the prose block", async () => {
    const container = await AstroContainer.create();
    const html = withoutScope(
      await container.renderToString(Prose, {
        slots: { default: "<p>x</p>" },
      }),
    );
    expect(html).toMatch(/<div class="prose"><p>x<\/p>\s*<span[^>]*><\/span>/);
    expect(html).toMatch(
      /<span (?=[^>]*aria-live="polite")(?=[^>]*data-done="Copied")[^>]*>/,
    );
  });
});

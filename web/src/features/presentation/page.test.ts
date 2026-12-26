import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import { withoutScope } from "../../lib/test-html";
import Index from "../../pages/index.astro";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

describe("home page", () => {
  it("R-S4 shows each part with its navigation, its sections and the mode switch", async () => {
    const container = await AstroContainer.create();
    const html = withoutScope(await container.renderToString(Index));
    expect(html).toContain("<title>Referral completeness check</title>");
    expect(html).toContain('<a href="#part-idea">Referral gap check</a>');
    expect(html).toContain('data-part-link="2"');
    expect(html).toContain('data-text="Part {part} of {total}"');
    expect(html).toMatch(
      /<section (?=[^>]*id="part-faq")(?=[^>]*data-part="2")[^>]*>/,
    );
    expect(html).toMatch(
      /<section (?=[^>]*id="for-users")(?=[^>]*data-section)[^>]*>/,
    );
    expect(html).toMatch(
      /<nav (?=[^>]*aria-label="In this part")(?=[^>]*data-toc="2")[^>]*>/,
    );
    expect(html).toContain('href="#for-reviewers"');
    expect(html).toContain("data-ui-mode");
    expect(html).toContain('href="https://example.org/blog"');
    expect(html).toContain("<h1>Idea and technical framing</h1>");
    expect(html).not.toMatch(/\{\{|style="/);
  });
});

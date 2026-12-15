import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import { withoutScope } from "../../lib/test-html";
import Todos from "../backlog/Todos.astro";
import Faq from "./Faq.astro";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

async function render(component: typeof Faq): Promise<string> {
  const container = await AstroContainer.create();
  return withoutScope(await container.renderToString(component));
}

describe("FAQ and backlog widgets", () => {
  it("R-S4 shows each role as a heading with its numbered questions and answers", async () => {
    const html = await render(Faq);
    expect(html.match(/<h2>/g)).toHaveLength(2);
    expect(html).toContain("<h2>For users</h2>");
    expect(html).toContain(
      '<p class="q"><b>Q1:</b> What is <code>make check</code>?</p>',
    );
    expect(html).toContain(
      '<p class="a"><b>A1:</b> The <strong>one</strong> gate.</p>',
    );
    expect(html).toContain('<p class="q"><b>Q3:</b> Q three?</p>');
  });

  it("R-S4 lists the open items of each group with a link to the TODO file", async () => {
    const html = await render(Todos);
    expect(html).toContain("<h2>The code</h2>");
    expect(html).toContain(
      '<li class="todo"><a href="https://github.com/example/repo/blob/main/src/TODO.md" target="_blank" rel="noopener"><code>src</code></a>: Fix the <strong>parser</strong></li>',
    );
  });
});

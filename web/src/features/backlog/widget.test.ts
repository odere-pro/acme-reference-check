import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import { withoutScope } from "../../lib/test-html";
import Todos from "./Todos.astro";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

async function render(component: typeof Todos): Promise<string> {
  const container = await AstroContainer.create();
  return withoutScope(await container.renderToString(component));
}

describe("backlog widget", () => {
  it("R-S4 lists the open items of each group with a link to the TODO file", async () => {
    const html = await render(Todos);
    expect(html).toContain("<h2>The code</h2>");
    expect(html).toContain(
      '<li class="todo"><a href="https://github.com/example/repo/blob/main/src/TODO.md" target="_blank" rel="noopener" class="ui-link"><code>src</code></a>: Fix the <strong>parser</strong></li>',
    );
  });
});

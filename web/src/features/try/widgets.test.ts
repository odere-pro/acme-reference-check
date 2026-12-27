import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import { withoutScope } from "../../lib/test-html";
import Models from "./Models.astro";
import { siteData } from "../../data";
import Pulls from "./Pulls.astro";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

async function render(component: typeof Models): Promise<string> {
  const container = await AstroContainer.create();
  return withoutScope(await container.renderToString(component));
}

describe("try widgets", () => {
  it("R-S4 shows the pull commands with a copy button", async () => {
    const html = await render(Pulls);
    const commands = html.replace(/<\/?span[^>]*>/g, "");
    expect(commands).toContain(
      '<pre><code class="language-bash">ollama pull model-a:4b\n</code></pre>',
    );
    expect(commands).toContain(
      "ollama pull model-c:2b\nollama pull model-d:1b",
    );
    expect(html).toContain("The other local models of");
    expect(html.match(/data-ui-copy(?=[ =>])/g)).toHaveLength(2);
  });

  it("R-S4 shows one pull block when there is one local model", async () => {
    const others = siteData.pulls.others.splice(0);
    const html = await render(Pulls);
    siteData.pulls.others.push(...others);
    expect(html).not.toContain("The other local models of");
    expect(html.match(/data-ui-copy(?=[ =>])/g)).toHaveLength(1);
  });

  it("R-S4 splits the models into the pass table and the other table", async () => {
    const html = await render(Models);
    expect(html).toMatch(
      /<h3 id="models-that-do-not-pass"[^>]*>Models that do not pass/,
    );
    const [passed = "", rest = ""] = html.split(
      /<h3 id="models-that-do-not-pass"[^>]*>/,
    );
    expect(passed).toContain("<code>local/model-a</code>");
    expect(passed).toContain("USD\u00a0in /\u00a01M");
    expect(passed).not.toContain("cloud/model-b");
    expect(passed).toContain("zero data retention");
    expect(rest.indexOf("local/model-c")).toBeLessThan(
      rest.indexOf("cloud/model-b"),
    );
    expect(rest).toMatch(/data-tone="warn"[^>]*>.*?<span>Too slow/);
    expect(rest).toMatch(/data-tone="fail"[^>]*>.*?<span>Fail/);
    expect(html).not.toContain(".csv");
  });
});

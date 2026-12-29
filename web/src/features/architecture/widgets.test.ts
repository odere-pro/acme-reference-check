import type { AstroComponentFactory } from "astro/runtime/server/index.js";
import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it, vi } from "vitest";
import { repoRoot } from "../../lib/repo-files";
import { withoutScope } from "../../lib/test-html";
import Diagram from "./Diagram.astro";
import Latency from "./Latency.astro";
import Nfr from "./Nfr.astro";
import PatternWhy from "./PatternWhy.astro";
import Patterns from "./Patterns.astro";
import Sidecar from "./Sidecar.astro";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

async function render(
  component: AstroComponentFactory,
  props: Record<string, string> = {},
): Promise<string> {
  const container = await AstroContainer.create();
  return withoutScope(await container.renderToString(component, { props }));
}

describe("architecture widgets", () => {
  it("R-S4 shows a repo diagram in a figure with its title as the caption", async () => {
    const html = await render(Diagram, { arg: "data-flow" });
    expect(html).toMatch(
      /^<div class="diagram" id="figure-data-flow" data-diagram>/,
    );
    expect(html).toContain('<marker id="data-flow-a"');
    expect(html).toMatch(
      /<figcaption[^>]*>Data flow: what crosses each line<\/figcaption>/,
    );
  });

  it("R-S4 shows the caption of a doc in place of the diagram title, with ids of its own", async () => {
    const html = await render(Diagram, {
      arg: "data-flow",
      caption: "Data flow: a sequence",
    });
    expect(html).toMatch(
      /<figcaption[^>]*>Data flow: a sequence<\/figcaption>/,
    );
    expect(html).toMatch(
      /^<div class="diagram" id="figure-doc-data-flow" data-diagram>/,
    );
    expect(html).toContain('<marker id="doc-data-flow-a"');
  });

  it("R-S4 refuses a diagram argument that is not a name", async () => {
    await expect(render(Diagram, { arg: "../x" })).rejects.toThrow(
      "the diagram widget needs a diagram name: ../x",
    );
  });

  it("R-S4 marks the NFR cells and lists the sources", async () => {
    const html = await render(Nfr);
    expect(html).toContain(
      '<td class="long"><strong>Target:</strong> 2 s or less.<br/><strong>Measured:</strong> 1.6 s</td>',
    );
    expect(html).toMatch(/<ol[^>]*aria-label="Sources"/);
    expect(html.match(/<li[^>]*>/g)).toHaveLength(2);
    expect(html).toMatch(
      /<li[^>]*>.*eval\/cost\.py.*<\/li>\s*<li[^>]*>.*docs\/architecture\.md/s,
    );
    expect(html).not.toContain("Sources:");
  });

  it("R-S4 draws the latency budget with the target and the measured p95", async () => {
    const html = await render(Latency);
    expect(html).toContain("Latency budget against the target");
    expect(html).toMatch(
      /Model call, measured p95<\/th>\s*<td>1\.62 s<\/td>\s*<td>2 s<\/td>/,
    );
    expect(html).toContain('<span data-part="label">Mask the text</span>');
    expect(html.match(/<span data-part="number">/g)).toHaveLength(3);
    expect(html).toMatch(/<text x="0" y="[\d.]+%"[^>]*>Target 2 s<\/text>/);
    expect(html).toMatch(/<th scope="col">Target<\/th>/);
    expect(html).toMatch(/Target 2 s\s*<\/(span|li)>/);
    expect(html).not.toContain(".csv");
  });

  it("R-S4 renders the pattern tables and the sidecar text with their headings", async () => {
    const patterns = await render(Patterns);
    expect(patterns).not.toContain("<h3>");
    expect(patterns).toContain('<td class="nowrap" data-short>Gateway</td>');
    const why = await render(PatternWhy);
    expect(why).toContain('<h3 id="why-each-pattern">Why each pattern</h3>');
    expect(why).toContain('<td class="nowrap" data-short>One door</td>');
    const sidecar = await render(Sidecar);
    expect(sidecar).toContain("<h3>The sidecar and the kernel</h3>");
    expect(sidecar).toContain("<p>The kernel runs in the same process.</p>");
  });

  it("R-S4 maps each colour of each repo diagram to a token", () => {
    const folder = join(repoRoot(), "docs", "diagrams");
    const style = readFileSync(
      new URL("Diagram.astro", import.meta.url),
      "utf8",
    );
    const colours = readdirSync(folder)
      .filter((name) => name.endsWith(".svg"))
      .flatMap((name) => [
        ...readFileSync(join(folder, name), "utf8").matchAll(
          /\b(fill|stroke)="(#[0-9a-fA-F]{3,6})"/g,
        ),
      ])
      .map(([, key, value]) => `[${key}="${value}"]`);
    expect(colours.length).toBeGreaterThan(0);
    expect(colours.filter((colour) => !style.includes(colour))).toEqual([]);
  });
});

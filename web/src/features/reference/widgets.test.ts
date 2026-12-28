import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import Cli from "./Cli.astro";
import Make from "./Make.astro";
import { tableMarkdown } from "./markdown";
import { GET as schemaFile } from "../../pages/openapi.json";
import ApiExample from "./ApiExample.astro";
import ApiStatuses from "./ApiStatuses.astro";
import Openapi from "./Openapi.astro";
import Tests from "./Tests.astro";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

async function render(component: typeof Cli): Promise<string> {
  const container = await AstroContainer.create();
  return container.renderToString(component);
}

describe("reference widgets", () => {
  it("R-S4 writes a Markdown table with escaped cells and the column align", () => {
    expect(
      tableMarkdown({
        head: ["A", "B"],
        align: ["left", "right"],
        rows: [
          [
            { text: "a|b <c>", kind: "text" },
            { text: "x|y", kind: "code" },
          ],
          [
            { text: "**m**|n <UTC day>", kind: "markdown" },
            { text: "2", kind: "text" },
          ],
        ],
      }),
    ).toBe(
      "| A | B |\n| --- | ---: |\n| a\\|b \\<c> | `x\\|y` |\n| **m**\\|n \\<UTC day> | 2 |",
    );
  });

  it("R-S4 keeps a backtick of a code cell in the code span", () => {
    expect(
      tableMarkdown({
        head: ["A"],
        align: ["left"],
        rows: [[{ text: "a`b", kind: "code" }]],
      }),
    ).toBe("| A |\n| --- |\n| `` a`b `` |");
  });

  it("R-S4 renders the OpenAPI table and links the schema", async () => {
    const html = await render(Openapi);
    expect(html).toContain("POST /check");
    expect(html).toContain("Check one bundle");
    expect(html).not.toContain("text/plain");
    expect(html).toContain("<code>application/fhir+json</code>");
    expect(html).toContain("<code>200</code> <code>422</code>");
    expect(html).toContain("OpenAPI 3.1.0 schema");
    expect(html).toMatch(/href="\/[^"]*openapi\.json"/);
  });

  it("R-S4 renders the example call, its result and the status codes", async () => {
    const example = await render(ApiExample);
    expect(example).toContain("curl");
    expect(example).toContain("degraded");
    expect(example.match(/data-ui-copy(?=[ =>])/g)).toHaveLength(2);
    expect(await render(ApiStatuses)).toContain("<code>unauthorized</code>");
  });

  it("R-S4 renders the CLI options and no exit codes", async () => {
    const html = await render(Cli);
    expect(html).toContain("<pre><code>refgap check --checklist</code></pre>");
    expect(html).toContain("<pre><code>refgap-api</code></pre>");
    expect(html.match(/<th>/g)).toHaveLength(3);
    expect(html.match(/data-ui-copy(?=[ =>])/g)).toHaveLength(2);
    expect(html).not.toContain("none");
    expect(html).toContain("a | b");
    expect(html).not.toContain("Exit code");
  });

  it("R-S4 renders the make targets and the usage text", async () => {
    const make = await render(Make);
    expect(make).toContain("The gate &lt;all&gt;");
    expect(make).toContain('data-table="make-targets"');
    expect(make).toContain('<tr data-values="test">');
    expect(await render(Tests)).toContain("<th>Needs</th>");
  });

  it("R-S4 writes the OpenAPI schema as a JSON file", async () => {
    const response = await schemaFile({} as Parameters<typeof schemaFile>[0]);
    expect(JSON.parse(await response.text()).openapi).toBe("3.1.0");
  });
});

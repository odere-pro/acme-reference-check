import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import Api from "./Api.astro";
import Cli from "./Cli.astro";
import Make from "./Make.astro";
import { tableMarkdown } from "./markdown";
import { GET as schemaFile } from "../../pages/openapi.json";
import Openapi from "./Openapi.astro";
import Tests from "./Tests.astro";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

async function render(component: typeof Api): Promise<string> {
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
    expect(html).toContain("<td>POST</td>");
    expect(html).toContain("<code>application/fhir+json</code>");
    expect(html).toContain("200, 422");
    expect(html).toContain("OpenAPI 3.1.0 schema");
    expect(html).toMatch(/href="\/[^"]*openapi\.json"/);
  });

  it("R-S4 renders the CLI options and the exit codes", async () => {
    const html = await render(Cli);
    expect(html).toContain("<code>--checklist</code>");
    expect(html).toContain("<td>none</td>");
    expect(html).toContain("a | b");
    expect(html).toContain("<code>refgap check</code>");
    expect(html).toMatch(/<td[^>]*>1<\/td>/);
    expect(html).toContain("<th>Value when empty</th>");
  });

  it("R-S4 renders the make targets and the usage text", async () => {
    expect(await render(Make)).toContain("The gate &lt;all&gt;");
    expect(await render(Tests)).toContain("<th>Needs</th>");
    expect(await render(Api)).toContain("<code>/check</code>");
  });

  it("R-S4 writes the OpenAPI schema as a JSON file", async () => {
    const response = await schemaFile({} as Parameters<typeof schemaFile>[0]);
    expect(JSON.parse(await response.text()).openapi).toBe("3.1.0");
  });
});

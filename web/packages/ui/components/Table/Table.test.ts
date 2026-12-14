import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import Table from "./Table.astro";
import { fixtures } from "./Table.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>) => {
  const html = await container.renderToString(Table, { props });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("Table", () => {
  it("R-S6 lets the keyboard focus the table, so a wide table can scroll", async () => {
    const { doc } = await render(fixtures.default ?? {});
    expect(doc.querySelector("table")?.getAttribute("tabindex")).toBe("0");
  });

  it("R-S6 writes a caption, a head row and one row for each record", async () => {
    const { doc } = await render(fixtures.default ?? {});
    expect(doc.querySelector("caption")?.textContent).toBe(
      "Results of each run",
    );
    const heads = [...doc.querySelectorAll("thead th")].map(
      (th) => th.textContent,
    );
    expect(heads).toEqual(["Case", "Result", "Time (s)"]);
    expect(doc.querySelectorAll("thead th[scope='col']")).toHaveLength(3);
    expect(doc.querySelectorAll("tbody tr")).toHaveLength(2);
  });

  it("R-S6 aligns the number columns to the right", async () => {
    const { doc } = await render(fixtures.default ?? {});
    const cells = [...doc.querySelectorAll("tbody tr:first-child td")];
    expect(cells.map((td) => td.getAttribute("data-num"))).toEqual([
      null,
      null,
      "",
    ]);
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});

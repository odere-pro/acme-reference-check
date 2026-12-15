import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import DataTable from "./DataTable.astro";
import { fixtures } from "./DataTable.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>, slot?: string) => {
  const html = await container.renderToString(DataTable, {
    props,
    ...(slot ? { slots: { default: slot } } : {}),
  });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("DataTable", () => {
  it("R-S6 builds the table from the comma separated text at build time", async () => {
    const { doc } = await render(fixtures.default ?? {});
    const heads = [...doc.querySelectorAll("thead th")].map(
      (th) => th.textContent,
    );
    expect(heads).toEqual(["id", "result", "tags"]);
    expect(doc.querySelectorAll("tbody tr")).toHaveLength(3);
    expect(doc.querySelector("table")?.id).toBe("runs");
  });

  it("R-S6 lets the keyboard focus the table, so a wide table can scroll", async () => {
    const { doc } = await render(fixtures.default ?? {});
    expect(doc.querySelector("table")?.getAttribute("tabindex")).toBe("0");
  });

  it("R-S6 shows a known value as a badge and writes the tags of each row", async () => {
    const { doc } = await render(fixtures.default ?? {});
    const first = doc.querySelector("tbody tr");
    expect(first?.getAttribute("data-tags")).toBe("PASS slow");
    expect(first?.querySelector(".badge")?.getAttribute("data-tone")).toBe(
      "pass",
    );
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});

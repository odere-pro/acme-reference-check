import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import Signals from "./Signals.astro";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

async function render(): Promise<string> {
  const container = await AstroContainer.create();
  return container.renderToString(Signals);
}

describe("practices widgets", () => {
  it("R-S4 draws the signals against their targets", async () => {
    const html = await render();
    expect(html).toContain(
      "Signals: the baseline of this repo against the target",
    );
    expect(html).toContain("Lines of a change");
    expect(html).toContain("Baseline here");
    expect(html).toContain("data/signals.csv");
  });
});

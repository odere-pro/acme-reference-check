import { describe, expect, it } from "vitest";
import type { Tree } from "../../tokens/build.ts";
import { modeColours } from "../../tokens/contrast.ts";
import tokens from "../../tokens/tokens.json";
import { panelData } from "./data.ts";
import { GET } from "./endpoint.ts";

const tree = tokens as Tree;

describe("theme panel data", () => {
  it("R-S6 gives the colours of each mode and the space and radius tokens from tokens.json", () => {
    const data = panelData(tree);
    expect(data.modes.dark).toEqual(modeColours(tree, "mode-dark"));
    expect(data.modes.light).toEqual(modeColours(tree, "mode-light"));
    expect(data.space["--ui-space-1"]).toBe("8px");
    expect(Object.keys(data.space)).toHaveLength(7);
    expect(data.radius["--ui-radius-pill"]).toBe("999px");
    expect(data.tokens).toBe(tree);
    expect(Object.keys(data.radius)).toEqual([
      "--ui-radius-key",
      "--ui-radius-sm",
      "--ui-radius-pill",
    ]);
  });

  it("R-S6 gives no space or radius when the core set has none", () => {
    expect(panelData({})).toEqual({
      modes: { dark: {}, light: {} },
      space: {},
      radius: {},
      tokens: {},
    });
  });

  it("R-S6 serves the data as the JSON file of the build", async () => {
    const response = GET();
    expect(response.headers.get("Content-Type")).toBe("application/json");
    expect(await response.json()).toEqual(panelData(tree));
  });
});

import { afterEach, describe, expect, it, vi } from "vitest";

const run = async (storage: object) => {
  const root = { dataset: {} as Record<string, string> };
  vi.resetModules();
  vi.stubGlobal("document", { documentElement: root });
  vi.stubGlobal("localStorage", storage);
  await import("./mode-init.js");
  return root.dataset.theme;
};

describe("workbench mode init", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("R-S6 restores only a stored dark or light mode before the first paint", async () => {
    expect(await run({ getItem: () => "light" })).toBe("light");
    expect(await run({ getItem: () => "sepia" })).toBeUndefined();
    expect(
      await run({
        getItem: () => {
          throw new Error("blocked");
        },
      }),
    ).toBeUndefined();
  });
});

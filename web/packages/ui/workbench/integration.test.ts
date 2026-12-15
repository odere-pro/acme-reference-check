import type { AstroIntegration } from "astro";
import { describe, expect, it } from "vitest";
import workbench from "./integration.ts";

type Route = { pattern: string; entrypoint: string | URL; prerender?: boolean };
type Plugin = {
  name: string;
  resolveId: (id: string) => string | undefined;
  load: (id: string) => string | undefined;
};

const setup = (integration: AstroIntegration) => {
  const routes: Route[] = [];
  const plugins: Plugin[] = [];
  const hook = integration.hooks["astro:config:setup"] as unknown as (
    options: object,
  ) => void;
  hook({
    injectRoute: (route: Route) => routes.push(route),
    updateConfig: (config: { vite: { plugins: Plugin[] } }) =>
      plugins.push(...config.vite.plugins),
  });
  return { routes, plugins };
};

const settingsOf = (plugins: Plugin[]) => {
  const [plugin] = plugins;
  const id = plugin?.resolveId("virtual:odere_ds/workbench") ?? "";
  return JSON.parse(
    (plugin?.load(id) ?? "").replace(/^export default |;\n?$/g, ""),
  ) as object;
};

describe("workbench integration", () => {
  it("R-S6 adds the index, the data, the component and the pattern pages under /design", () => {
    const { routes } = setup(workbench());
    expect(routes.map((route) => route.pattern)).toEqual([
      "/design",
      "/design/workbench.json",
      "/design/patterns/[pattern]",
      "/design/[kind]/[name]",
    ]);
    for (const route of routes) {
      expect(route.prerender).toBe(true);
      expect(String(route.entrypoint)).toMatch(/^file:.*\/workbench\//);
    }
  });

  it("R-S6 adds the pages under the base path that the site chooses", () => {
    const { routes } = setup(workbench({ base: "ds" }));
    expect(routes[0]?.pattern).toBe("/ds");
    expect(routes.every((route) => route.pattern.startsWith("/ds"))).toBe(true);
  });

  it("R-S6 adds no page when pages is false", () => {
    const { routes } = setup(workbench({ pages: false }));
    expect(routes).toEqual([]);
  });

  it("R-S6 gives the options to the pages through one virtual module", () => {
    const { plugins } = setup(
      workbench({ panel: false, csp: "default-src 'none'" }),
    );
    expect(plugins.map((plugin) => plugin.name)).toEqual([
      "odere_ds/workbench",
    ]);
    expect(settingsOf(plugins)).toEqual({
      base: "design",
      pages: true,
      panel: false,
      csp: "default-src 'none'",
    });
    expect(plugins[0]?.resolveId("other")).toBeUndefined();
    expect(plugins[0]?.load("other")).toBeUndefined();
  });

  it("R-S6 keeps the panel on and the CSP empty when the site gives no option", () => {
    const { plugins } = setup(workbench());
    expect(settingsOf(plugins)).toMatchObject({ panel: true, csp: "" });
  });
});

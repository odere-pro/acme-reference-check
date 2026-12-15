import type { AstroIntegration } from "astro";
import { describe, expect, it } from "vitest";
import workbench from "./integration.ts";

type Route = { pattern: string; entrypoint: string | URL; prerender?: boolean };
type Plugin = {
  name: string;
  resolveId: (id: string) => string | undefined;
  load: (id: string) => string | undefined;
};

const setup = (integration: AstroIntegration, base?: string) => {
  const routes: Route[] = [];
  const plugins: Plugin[] = [];
  const hastPlugins: unknown[] = [];
  const hook = integration.hooks["astro:config:setup"] as unknown as (
    options: object,
  ) => void;
  hook({
    injectRoute: (route: Route) => routes.push(route),
    updateConfig: (config: { vite: { plugins: Plugin[] } }) =>
      plugins.push(...config.vite.plugins),
    config: {
      base,
      srcDir: new URL("file:///site/src/"),
      markdown: { processor: { options: { hastPlugins } } },
    },
  });
  return { routes, plugins, hastPlugins };
};

const settingsOf = (plugins: Plugin[]) => {
  const [plugin] = plugins;
  const id = plugin?.resolveId("virtual:odere_ds/workbench") ?? "";
  return JSON.parse(
    (plugin?.load(id) ?? "").replace(/^export default |;\n?$/g, ""),
  ) as object;
};

describe("workbench integration", () => {
  it("R-S6 adds the index, the data, the component, the fixture, the pattern, the foundation, the guideline, the site and the changes pages under /design", () => {
    const { routes } = setup(workbench());
    expect(
      routes.map((route) => [
        route.pattern,
        String(route.entrypoint).split("/workbench/")[1],
      ]),
    ).toEqual([
      ["/design", "pages/index.astro"],
      ["/design/workbench.json", "endpoint.ts"],
      ["/design/patterns/[pattern]", "pages/pattern.astro"],
      ["/design/[kind]/[name]", "pages/entry.astro"],
      ["/design/[kind]/[name]/[fixture]", "pages/fixture.astro"],
      ["/design/foundations/colour", "foundations/colour.astro"],
      ["/design/foundations/colour/swatches.css", "foundations/swatches.ts"],
      ["/design/guidelines/[guide]", "guidelines/guide.astro"],
      ["/design/site", "guidelines/site.astro"],
      ["/design/changes", "guidelines/changes.astro"],
      ["/design/foundations/[foundation]", "foundations/foundation.astro"],
      ["/design/foundations/scales.css", "foundations/scales-css.ts"],
      ["/design/theme-panel.json", "theme-panel/endpoint.ts"],
    ]);
    for (const route of routes) {
      expect(route.prerender).toBe(true);
      expect(String(route.entrypoint)).toMatch(/^file:/);
    }
  });

  it("R-S6 adds one Markdown plugin that changes the links of the docs files of the package only", () => {
    const { hastPlugins } = setup(workbench());
    expect(hastPlugins).toHaveLength(1);
    const plugin = hastPlugins[0] as (file: {
      fileURL: URL | undefined;
    }) => unknown;
    const docs = new URL("../docs/", import.meta.url);
    expect(plugin({ fileURL: new URL("principles.md", docs) })).not.toBeNull();
    expect(plugin({ fileURL: new URL("../CHANGELOG.md", docs) })).toBeNull();
  });

  it("R-S6 adds the pages under the base path that the site chooses", () => {
    for (const base of ["ds", "/ds/"]) {
      const { routes } = setup(workbench({ base }));
      expect(routes[0]?.pattern).toBe("/ds");
      expect(routes[1]?.pattern).toBe("/ds/workbench.json");
    }
  });

  it("R-S6 adds no page when pages is false and no file when panel is false", () => {
    expect(setup(workbench({ pages: false, panel: false })).routes).toEqual([]);
    const routes = setup(workbench({ pages: true, panel: false })).routes;
    expect(routes.map((route) => route.pattern)).not.toContain(
      "/design/theme-panel.json",
    );
  });

  it("R-S6 adds the data file of the theme panel when panel is on, also with no page", () => {
    const { routes } = setup(workbench({ pages: false }));
    expect(
      routes.map((route) => [
        route.pattern,
        String(route.entrypoint).split("/workbench/")[1],
        route.prerender,
      ]),
    ).toEqual([["/design/theme-panel.json", "theme-panel/endpoint.ts", true]]);
  });

  it("R-S6 gives the address of the panel data to the loader, under the base of the site", () => {
    const panelUrl = (options: object, base?: string) => {
      const { plugins } = setup(workbench(options), base);
      const id = plugins[0]?.resolveId("virtual:odere_ds/panel") ?? "";
      return plugins[0]?.load(id);
    };
    expect(panelUrl({})).toBe('export default "/design/theme-panel.json";');
    expect(panelUrl({ base: "ds" }, "/site/")).toBe(
      'export default "/site/ds/theme-panel.json";',
    );
    expect(panelUrl({ panel: false }, "/site")).toBe('export default "";');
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
      srcDir: "/site/src/",
    });
    expect(plugins[0]?.resolveId("other")).toBeUndefined();
    expect(plugins[0]?.load("other")).toBeUndefined();
  });

  it("R-S6 keeps the panel on and the CSP empty when the site gives no option", () => {
    const { plugins } = setup(workbench({ csp: undefined }));
    expect(settingsOf(plugins)).toMatchObject({ panel: true, csp: "" });
  });

  it("R-S6 gives no source folder when the setup has no configuration", () => {
    const plugins: Plugin[] = [];
    const hook = workbench().hooks["astro:config:setup"] as unknown as (
      options: object,
    ) => void;
    hook({
      injectRoute: () => undefined,
      updateConfig: (config: { vite: { plugins: Plugin[] } }) =>
        plugins.push(...config.vite.plugins),
    });
    expect(settingsOf(plugins)).toMatchObject({ srcDir: "" });
  });
});

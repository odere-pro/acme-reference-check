import { realpathSync } from "node:fs";
import { fileURLToPath } from "node:url";
import type { AstroIntegration } from "astro";
import { guideLinks } from "./guidelines/links.ts";

export type Options = {
  base?: string | undefined;
  pages?: boolean | undefined;
  panel?: boolean | undefined;
  csp?: string | undefined;
};

const MODULE = "virtual:odere_ds/workbench";
const PANEL = "virtual:odere_ds/panel";
const PANEL_DATA = ["/theme-panel.json", "theme-panel/endpoint.ts"] as const;

const trim = (path: string): string => path.replace(/^\/+|\/+$/g, "");

type Markdown = { hastPlugins?: unknown[] } | undefined;

const DOCS = realpathSync(fileURLToPath(new URL("../docs", import.meta.url)));

const ROUTES = [
  ["", "pages/index.astro"],
  ["/workbench.json", "endpoint.ts"],
  ["/patterns/[pattern]", "pages/pattern.astro"],
  ["/[kind]/[name]", "pages/entry.astro"],
  ["/[kind]/[name]/[fixture]", "pages/fixture.astro"],
  ["/foundations/colour", "foundations/colour.astro"],
  ["/foundations/colour/swatches.css", "foundations/swatches.ts"],
  ["/guidelines/[guide]", "guidelines/guide.astro"],
  ["/site", "guidelines/site.astro"],
  ["/changes", "guidelines/changes.astro"],
  ["/foundations/[foundation]", "foundations/foundation.astro"],
  ["/foundations/scales.css", "foundations/scales-css.ts"],
] as const;

export default function workbench(options: Options = {}): AstroIntegration {
  const settings = {
    base: trim(options.base ?? "design"),
    pages: options.pages ?? true,
    panel: options.panel ?? true,
    csp: options.csp ?? "",
    srcDir: "",
  };
  let panelUrl = "";
  const modules: Record<string, () => string> = {
    [MODULE]: () => `export default ${JSON.stringify(settings)};`,
    [PANEL]: () => `export default ${JSON.stringify(panelUrl)};`,
  };
  const plugin = {
    name: "odere_ds/workbench",
    resolveId: (id: string) =>
      Object.hasOwn(modules, id) ? `\0${id}` : undefined,
    load: (id: string) =>
      id.startsWith("\0") && Object.hasOwn(modules, id.slice(1))
        ? modules[id.slice(1)]?.()
        : undefined,
  };
  return {
    name: "odere_ds/workbench",
    hooks: {
      "astro:config:setup": ({ config, injectRoute, updateConfig }) => {
        if (config) settings.srcDir = fileURLToPath(config.srcDir);
        updateConfig({ vite: { plugins: [plugin] } });
        const markdown = config?.markdown.processor.options as Markdown;
        markdown?.hastPlugins?.push(guideLinks(DOCS));
        const routes = [
          ...(settings.pages ? ROUTES : []),
          ...(settings.panel ? [PANEL_DATA] : []),
        ];
        const parts = [config?.base ?? "", settings.base, PANEL_DATA[0]];
        if (settings.panel)
          panelUrl = `/${parts.map(trim).filter(Boolean).join("/")}`;
        for (const [path, file] of routes)
          injectRoute({
            pattern: `/${settings.base}${path}`,
            entrypoint: new URL(file, import.meta.url),
            prerender: true,
          });
      },
    },
  };
}

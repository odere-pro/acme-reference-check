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
    base: (options.base ?? "design").replace(/^\/+|\/+$/g, ""),
    pages: options.pages ?? true,
    panel: options.panel ?? true,
    csp: options.csp ?? "",
    srcDir: "",
  };
  const plugin = {
    name: "odere_ds/workbench",
    resolveId: (id: string) => (id === MODULE ? `\0${MODULE}` : undefined),
    load: (id: string) =>
      id === `\0${MODULE}`
        ? `export default ${JSON.stringify(settings)};`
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
        if (!settings.pages) return;
        for (const [path, file] of ROUTES)
          injectRoute({
            pattern: `/${settings.base}${path}`,
            entrypoint: new URL(file, import.meta.url),
            prerender: true,
          });
      },
    },
  };
}

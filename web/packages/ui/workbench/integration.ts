import type { AstroIntegration } from "astro";

export type Options = {
  base?: string;
  pages?: boolean;
  panel?: boolean;
  csp?: string;
};

const MODULE = "virtual:odere_ds/workbench";

const ROUTES = [
  ["", "pages/index.astro"],
  ["/workbench.json", "endpoint.ts"],
  ["/patterns/[pattern]", "pages/pattern.astro"],
  ["/[kind]/[name]", "pages/entry.astro"],
] as const;

export default function workbench(options: Options = {}): AstroIntegration {
  const settings = {
    base: "design",
    pages: true,
    panel: true,
    csp: "",
    ...options,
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
      "astro:config:setup": ({ injectRoute, updateConfig }) => {
        updateConfig({ vite: { plugins: [plugin] } });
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

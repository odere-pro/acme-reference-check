import { collect } from "./registry.ts";

export const registry = collect({
  components: import.meta.glob(
    ["../components/*/*.astro", "../layouts/*/*.astro"],
    { eager: true, import: "default" },
  ),
  fixtures: import.meta.glob(
    ["../components/*/*.fixtures.ts", "../layouts/*/*.fixtures.ts"],
    { eager: true },
  ),
  types: import.meta.glob(
    ["../components/*/*.types.ts", "../layouts/*/*.types.ts"],
    { eager: true, query: "?raw", import: "default" },
  ),
  docs: import.meta.glob(
    ["../components/*/AGENTS.md", "../layouts/*/AGENTS.md"],
    { eager: true, query: "?raw", import: "default" },
  ),
});

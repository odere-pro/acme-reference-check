import { FOUNDATIONS } from "./foundations/pages.ts";
import { GUIDELINES } from "./guidelines/pages.ts";

export type Kind = "component" | "layout";

export type RegistryEntry = {
  name: string;
  kind: Kind;
  component?: unknown;
  fixtures: Record<string, object>;
  types?: string;
  agents?: string;
};

export type Sources = {
  components: Record<string, unknown>;
  fixtures: Record<string, { fixtures: Record<string, object> }>;
  types: Record<string, string>;
  docs: Record<string, string>;
};

export type Gap = { name: string; missing: string[] };

export type WorkbenchData = {
  components: {
    name: string;
    kind: Kind;
    page: string;
    fixtures: { name: string; page: string }[];
  }[];
  patterns: { name: string; page: string }[];
  pages: string[];
};

const KINDS: Record<string, Kind> = {
  components: "component",
  layouts: "layout",
};

const REQUIRED_FIXTURES = ["default", "long"];

const PROPS = /export\s+(type|interface)\s+Props\b/;

const place = (path: string) => {
  const [group = "", name = ""] = path.split("/").slice(-3, -1);
  const kind = KINDS[group];
  return kind ? { key: `${group}/${name}`, name, kind } : undefined;
};

export const collect = (sources: Sources): RegistryEntry[] => {
  const entries = new Map<string, RegistryEntry>();
  const assign = (path: string, apply: (entry: RegistryEntry) => void) => {
    const found = place(path);
    if (!found) return;
    const entry = entries.get(found.key) ?? {
      name: found.name,
      kind: found.kind,
      fixtures: {},
    };
    apply(entry);
    entries.set(found.key, entry);
  };
  for (const [path, component] of Object.entries(sources.components)) {
    assign(path, (entry) => {
      if (path.endsWith(`/${entry.name}/${entry.name}.astro`)) {
        entry.component = component;
      }
    });
  }
  for (const [path, module] of Object.entries(sources.fixtures)) {
    assign(path, (entry) => {
      entry.fixtures = module.fixtures;
    });
  }
  for (const [path, text] of Object.entries(sources.types)) {
    assign(path, (entry) => {
      entry.types = text;
    });
  }
  for (const [path, text] of Object.entries(sources.docs)) {
    assign(path, (entry) => {
      entry.agents = text;
    });
  }
  return [...entries.values()].sort((a, b) => a.name.localeCompare(b.name));
};

export const gaps = (entries: RegistryEntry[]): Gap[] =>
  entries
    .map((entry) => ({
      name: entry.name,
      missing: [
        ...(PROPS.test(entry.types ?? "") ? [] : ["Props"]),
        ...REQUIRED_FIXTURES.filter((name) => !(name in entry.fixtures)),
      ],
    }))
    .filter((gap) => gap.missing.length > 0);

export const slug = (name: string) =>
  name.replace(/([a-z0-9])([A-Z])/g, "$1-$2").toLowerCase();

export const pageOf = (entry: RegistryEntry) =>
  `${entry.kind}s/${slug(entry.name)}/`;

export const workbench = (
  entries: RegistryEntry[],
  patterns: string[] = [],
): WorkbenchData => {
  const components = entries.map((entry) => ({
    name: entry.name,
    kind: entry.kind,
    page: pageOf(entry),
    fixtures: Object.keys(entry.fixtures).map((name) => ({
      name,
      page: `${pageOf(entry)}${name}/`,
    })),
  }));
  const shown = patterns.map((name) => ({
    name,
    page: `patterns/${slug(name)}/`,
  }));
  return {
    components,
    patterns: shown,
    pages: [
      "",
      ...components.flatMap((component) => [
        component.page,
        ...component.fixtures.map((fixture) => fixture.page),
      ]),
      ...shown.map((pattern) => pattern.page),
      ...FOUNDATIONS.map((foundation) => foundation.page),
      ...GUIDELINES.map((guideline) => guideline.page),
    ],
  };
};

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

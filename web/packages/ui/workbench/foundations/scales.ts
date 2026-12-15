import { flatten, screenQueries, type Tree } from "../../tokens/build.ts";

export type Row = { name: string; value: string; className: string };
export type Theme = { id: string; sets: string[] };
export type Screen = { set: string; query: string; tokens: [string, string][] };

const GROUPS: Record<string, [string, string][]> = {
  type: [
    ["size.font", "font-size"],
    ["font.weight", "font-weight"],
    ["leading", "line-height"],
  ],
  space: [
    ["space", "inline-size"],
    ["gap", "inline-size"],
  ],
  radius: [["radius", "border-radius"]],
};

const PREFIX = "--ui-";

const at = (tree: Tree, path: string): Tree =>
  path.split(".").reduce<Tree>((node, key) => (node[key] ?? {}) as Tree, tree);

const rows = (tokens: Tree, id: string): [Row, string][] =>
  (GROUPS[id] ?? []).flatMap(([path, property]) =>
    flatten(at((tokens.core ?? {}) as Tree, path), path.split(".")).map(
      ([name, value]): [Row, string] => [
        { name, value, className: `sample-${name.slice(PREFIX.length)}` },
        property,
      ],
    ),
  );

export const scale = (tokens: Tree, id: string): Row[] =>
  rows(tokens, id).map(([row]) => row);

export const scalesCss = (tokens: Tree): string =>
  Object.keys(GROUPS)
    .flatMap((id) => rows(tokens, id))
    .map(
      ([row, property]) =>
        `.${row.className} {\n  ${property}: var(${row.name});\n}\n`,
    )
    .join("\n");

export const themes = (tokens: Tree): Theme[] =>
  ((tokens.$themes ?? []) as { id: string; selectedTokenSets: Tree }[]).map(
    (theme) => ({
      id: theme.id,
      sets: Object.keys(theme.selectedTokenSets).filter(
        (set) => set !== "core",
      ),
    }),
  );

export const themeCss = (tokens: Tree): string =>
  themes(tokens)
    .map((theme) => {
      const values = new Map(
        theme.sets.flatMap((set) => flatten((tokens[set] ?? {}) as Tree)),
      );
      const mode = theme.sets.filter((set) => set.startsWith("mode-")).pop();
      const lines = [
        `color-scheme: ${mode?.slice("mode-".length)};`,
        ...[...values].map(([name, value]) => `${name}: ${value};`),
        "background-color: var(--ui-color-bg);",
        "color: var(--ui-color-text);",
      ];
      return `.theme-${theme.id} {\n${lines.map((line) => `  ${line}\n`).join("")}}\n`;
    })
    .join("\n");

export const screens = (tokens: Tree): Screen[] =>
  screenQueries(tokens)
    .filter(([set]) => set in tokens)
    .map(([set, query]) => ({
      set,
      query,
      tokens: flatten(tokens[set] as Tree),
    }));

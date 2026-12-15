import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

export type Tree = { [key: string]: unknown };
type Declarations = [string, string][];

const ALIAS = /^\{([^}]+)\}$/;
export const USE = /var\(\s*(--ui-[a-z0-9-]+)/g;

export const cssName = (path: string): string =>
  `--ui-${path.replaceAll(".", "-")}`;

type Token = { $value: unknown; $type?: string };

const isToken = (node: unknown): node is Token =>
  typeof node === "object" && node !== null && "$value" in node;

export function render(value: unknown, type?: string): string {
  if (type === "cubicBezier" && Array.isArray(value))
    return `cubic-bezier(${value.join(", ")})`;
  if (Array.isArray(value))
    return value
      .map((v) => (/[\sA-Z]/.test(String(v)) ? `"${v}"` : String(v)))
      .join(", ");
  const alias = ALIAS.exec(String(value));
  return alias ? `var(${cssName(alias[1] ?? "")})` : String(value);
}

export function flatten(tree: Tree, path: string[] = []): Declarations {
  return Object.entries(tree).flatMap(([key, node]): Declarations => {
    if (key.startsWith("$")) return [];
    const here = [...path, key];
    return isToken(node)
      ? [[cssName(here.join(".")), render(node.$value, node.$type)]]
      : flatten(node as Tree, here);
  });
}

const block = (
  selector: string,
  decls: Declarations,
  scheme?: string,
): string[] => [
  `${selector} {`,
  ...(scheme ? [`  color-scheme: ${scheme};`, ""] : []),
  ...decls.map(([name, value]) => `  ${name}: ${value};`),
  "}",
];

const media = (query: string, lines: string[]): string[] => [
  `@media ${query} {`,
  ...lines
    .flatMap((line) => line.split("\n"))
    .map((line) => (line ? `  ${line}` : line)),
  "}",
];

export function screenQueries(tokens: Tree): [string, string][] {
  const core = new Map(flatten((tokens.core ?? {}) as Tree));
  const point = (key: string): number =>
    Number.parseFloat(core.get(cssName(`breakpoint.${key}`)) ?? "0");
  const below = (key: string): string => `(width <= ${point(key) - 1}px)`;
  return [
    ["screen-laptop", below("desktop")],
    ["screen-wide", `(width >= ${point("wide")}px)`],
    ["screen-narrow", below("laptop")],
    ["screen-mobile", below("mobile")],
  ];
}

export function buildCss(tokens: Tree): string {
  const set = (name: string): Declarations =>
    flatten((tokens[name] ?? {}) as Tree);
  const has = (name: string): boolean => name in tokens;
  const light = set("mode-light");
  const screens = screenQueries(tokens);
  const lightQuery = "(prefers-color-scheme: light)";
  const blocks = [
    block(":root", set("core")),
    has("mode-dark") &&
      block(':root,\n:root[data-theme="dark"]', set("mode-dark"), "dark"),
    has("mode-light") &&
      media(
        lightQuery,
        block(':root:not([data-theme="dark"])', light, "light"),
      ),
    has("mode-light") && block(':root[data-theme="light"]', light, "light"),
    ...screens.map(
      ([name, query]) => has(name) && media(query, block(":root", set(name))),
    ),
    has("print") &&
      media("print", block(":root,\n:root[data-theme]", set("print"), "light")),
  ].filter((lines): lines is string[] => Array.isArray(lines));
  const css = `${blocks.map((lines) => lines.join("\n")).join("\n\n")}\n`;
  const names = new Set(
    css.split("\n").map((line) => line.trim().split(":")[0]),
  );
  const missing = [...css.matchAll(USE)]
    .map((m) => m[1] ?? "")
    .filter((name) => !names.has(name));
  if (missing.length) throw new Error(`unknown alias: ${missing.join(", ")}`);
  return css;
}

export function writeCss(dir: string): void {
  const tokens = JSON.parse(
    readFileSync(join(dir, "tokens.json"), "utf8"),
  ) as Tree;
  writeFileSync(join(dir, "tokens.css"), buildCss(tokens));
}

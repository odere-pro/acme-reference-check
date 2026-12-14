import { readdirSync, readFileSync } from "node:fs";
import { join, relative } from "node:path";
import { flatten, USE, type Tree } from "./build.ts";

const SOURCE = /\.(astro|css|ts)$/;
const SKIP = new Set(["node_modules", "dist", ".astro"]);

export function definedNames(tokens: Tree): Set<string> {
  const sets = Object.entries(tokens).filter(([key]) => !key.startsWith("$"));
  return new Set(
    sets.flatMap(([, set]) => flatten(set as Tree).map(([name]) => name)),
  );
}

export function unknownUses(text: string, defined: Set<string>): string[] {
  return [...text.matchAll(USE)]
    .map((m) => m[1] ?? "")
    .filter((name) => !defined.has(name));
}

function sources(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return SKIP.has(entry.name) ? [] : sources(path);
    return SOURCE.test(entry.name) && !entry.name.endsWith(".test.ts")
      ? [path]
      : [];
  });
}

export function lintFiles(root: string, defined: Set<string>): string[] {
  return sources(root).flatMap((path) =>
    unknownUses(readFileSync(path, "utf8"), defined).map(
      (name) => `${relative(root, path)}: ${name}`,
    ),
  );
}

export function lintPackage(root: string, others: string[] = []): string[] {
  const tokens = JSON.parse(
    readFileSync(join(root, "tokens", "tokens.json"), "utf8"),
  ) as Tree;
  const defined = definedNames(tokens);
  return [root, ...others].flatMap((dir) => lintFiles(dir, defined));
}

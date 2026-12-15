import { readdirSync, readFileSync } from "node:fs";
import { builtinModules } from "node:module";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

const ROOT = import.meta.dirname;
const SKIPPED = new Set(["node_modules", "dist", ".astro", "coverage"]);
const SOURCE = /\.(ts|astro|mjs|js)$/;
const STATIC =
  /^\s*(import|export)\s+(type\s)?[^;"'`]*?\bfrom\s*["']([^"']+)["']/gm;
const BARE = /^\s*import\s*["']([^"']+)["']/gm;
const DYNAMIC = /\bimport\(\s*["']([^"']+)["']\s*\)/g;

type Manifest = {
  name: string;
  dependencies?: Record<string, string>;
  devDependencies?: Record<string, string>;
  peerDependencies?: Record<string, string>;
  peerDependenciesMeta?: Record<string, { optional?: boolean }>;
};

const manifest = JSON.parse(
  readFileSync(join(ROOT, "package.json"), "utf8"),
) as Manifest;

function files(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    if (SKIPPED.has(entry.name)) return [];
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return files(path);
    return SOURCE.test(entry.name) ? [path] : [];
  });
}

function packageName(specifier: string): string {
  const parts = specifier.split("/");
  return specifier.startsWith("@")
    ? parts.slice(0, 2).join("/")
    : (parts[0] ?? specifier);
}

function external(specifier: string): boolean {
  return !(
    specifier.startsWith(".") ||
    specifier.startsWith("/") ||
    /^(node|astro|virtual):/.test(specifier) ||
    builtinModules.includes(specifier)
  );
}

function imports(text: string): { name: string; typeOnly: boolean }[] {
  const found = [
    ...[...text.matchAll(STATIC)].map((m) => ({
      specifier: String(m[3]),
      typeOnly: m[2] !== undefined,
    })),
    ...[...text.matchAll(BARE), ...text.matchAll(DYNAMIC)].map((m) => ({
      specifier: String(m[1]),
      typeOnly: false,
    })),
  ];
  return found
    .filter(({ specifier }) => external(specifier))
    .map(({ specifier, typeOnly }) => ({
      name: packageName(specifier),
      typeOnly,
    }));
}

function typesName(name: string): string {
  return `@types/${name.replace(/^@/, "").replace("/", "__")}`;
}

function undeclared(declared: Record<string, string>): string[] {
  const missing = files(ROOT).flatMap((file) =>
    imports(readFileSync(file, "utf8"))
      .filter(({ name }) => name !== manifest.name)
      .filter(
        ({ name, typeOnly }) =>
          !(name in declared) && !(typeOnly && typesName(name) in declared),
      )
      .map(({ name }) => `${file.slice(ROOT.length + 1)}: ${name}`),
  );
  return [...new Set(missing)].sort();
}

describe("the dependencies of odere_ds", () => {
  it("R-S6 declares each package that its code and its tests import as a devDependency", () => {
    expect(files(ROOT).length).toBeGreaterThan(50);
    expect(undeclared(manifest.devDependencies ?? {})).toEqual([]);
  });

  it("R-S6 has no dependencies, so the site installs each package that it shares", () => {
    expect(manifest.dependencies).toBeUndefined();
  });

  it("R-S6 keeps each peer dependency as a devDependency for the work in this repo", () => {
    const peers = Object.keys(manifest.peerDependencies ?? {});
    const dev = Object.keys(manifest.devDependencies ?? {});
    expect(peers.filter((name) => !dev.includes(name))).toEqual([]);
    expect(peers).toEqual(expect.arrayContaining(["astro", "typescript"]));
  });

  it("R-S6 makes only prettier and the two browser packages optional peers", () => {
    const optional = Object.entries(manifest.peerDependenciesMeta ?? {})
      .filter(([, meta]) => meta.optional === true)
      .map(([name]) => name)
      .sort();
    expect(optional).toEqual([
      "@axe-core/playwright",
      "@playwright/test",
      "prettier",
    ]);
    expect(Object.keys(manifest.peerDependenciesMeta ?? {}).sort()).toEqual(
      optional,
    );
  });
});

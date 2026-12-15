import { readdirSync, readFileSync } from "node:fs";
import { builtinModules } from "node:module";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

const WEB = join(import.meta.dirname, "..", "..");
const SKIPPED = new Set(["node_modules", "dist", ".astro", "coverage"]);
const SOURCE = /\.(ts|astro|mjs|js)$/;
const TOP = /(\.config\.(ts|mjs|js)|\.mjs)$/;
const STATIC =
  /^\s*(import|export)\s+(type\s)?[^;"'`]*?\bfrom\s*["']([^"']+)["']/gm;
const BARE = /^\s*import\s*["']([^"']+)["']/gm;
const DYNAMIC = /\bimport\(\s*["']([^"']+)["']\s*\)/g;

type Manifest = {
  dependencies?: Record<string, string>;
  devDependencies?: Record<string, string>;
};

const manifest = JSON.parse(
  readFileSync(join(WEB, "package.json"), "utf8"),
) as Manifest;

function files(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    if (SKIPPED.has(entry.name)) return [];
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return files(path);
    return SOURCE.test(entry.name) ? [path] : [];
  });
}

function siteFiles(): string[] {
  const top = readdirSync(WEB, { withFileTypes: true })
    .filter((entry) => entry.isFile() && TOP.test(entry.name))
    .map((entry) => join(WEB, entry.name));
  return [...top, ...files(join(WEB, "src")), ...files(join(WEB, "e2e"))];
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

describe("the dependencies of the site", () => {
  it("R-S6 declares each package that the site code, the tests and the configs import", () => {
    const declared = {
      ...manifest.dependencies,
      ...manifest.devDependencies,
    };
    const sources = siteFiles();
    expect(sources.map((file) => file.slice(WEB.length + 1))).toEqual(
      expect.arrayContaining([
        "astro.config.mjs",
        "eslint.config.mjs",
        "playwright.config.ts",
        "vitest.config.ts",
      ]),
    );
    const missing = sources.flatMap((file) =>
      imports(readFileSync(file, "utf8"))
        .filter(
          ({ name, typeOnly }) =>
            !(name in declared) && !(typeOnly && typesName(name) in declared),
        )
        .map(({ name }) => `${file.slice(WEB.length + 1)}: ${name}`),
    );
    expect([...new Set(missing)].sort()).toEqual([]);
  });

  it("R-S6 declares the types package of each package that the site imports only for its types", () => {
    const declared = {
      ...manifest.dependencies,
      ...manifest.devDependencies,
    };
    const typeOnly = siteFiles().flatMap((file) =>
      imports(readFileSync(file, "utf8"))
        .filter((found) => found.typeOnly && !(found.name in declared))
        .map(({ name }) => typesName(name)),
    );
    expect(typeOnly).toContain("@types/hast");
    expect(typeOnly.filter((name) => !(name in declared))).toEqual([]);
  });
});

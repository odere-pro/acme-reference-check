import { existsSync, readdirSync, readFileSync } from "node:fs";
import { basename, join, relative } from "node:path";

const CODE = /\.(astro|ts|tsx|js|mjs|mdx)$/;

const COMMENT = /\/\*[\s\S]*?\*\/|(^|\s)\/\/.*$/gm;

const IMPORT =
  /import\s+(type\s+)?(?:[\w$]+\s*,\s*)?\{([^}]*)\}\s*from\s*["']odere_ds["']/g;

const imported = (text: string) =>
  [...text.replace(COMMENT, "$1").matchAll(IMPORT)]
    .filter((found) => !found[1])
    .flatMap((found) => (found[2] ?? "").split(","))
    .map((part) => part.trim())
    .filter((part) => part !== "" && !part.startsWith("type "))
    .map((part) => part.split(/\s+as\s+/)[0] ?? "");

export const siteUses = (
  files: Record<string, string>,
  names: string[],
): Record<string, string[]> => {
  const uses = Object.fromEntries(names.map((name) => [name, [] as string[]]));
  for (const path of Object.keys(files).sort()) {
    for (const name of new Set(imported(files[path] ?? ""))) {
      uses[name]?.push(path);
    }
  }
  return uses;
};

export const readSite = (srcDir: string): Record<string, string> => {
  if (!existsSync(srcDir)) return {};
  const root = join(srcDir, "..");
  return Object.fromEntries(
    readdirSync(srcDir, { recursive: true, encoding: "utf8" })
      .filter((path) => CODE.test(path) && !basename(path).includes(".test."))
      .map((path) => join(srcDir, path))
      .map((path) => [relative(root, path), readFileSync(path, "utf8")]),
  );
};

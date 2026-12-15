import { readdirSync } from "node:fs";
import { join, relative, sep } from "node:path";

export { type Watch, watch } from "../packages/ui/cli/probe.ts";

export const DIST = join(import.meta.dirname, "..", "dist");

function htmlFiles(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return htmlFiles(path);
    return entry.name === "index.html" ? [path] : [];
  });
}

export const pages: string[] = htmlFiles(DIST)
  .map((file) => relative(DIST, file).split(sep).slice(0, -1).join("/"))
  .map((path) => (path === "" ? "" : `${path}/`))
  .sort();

export const eachPage = (body: (path: string) => void): void => {
  if (pages.length === 0) throw new Error("dist has no pages: build first");
  pages.forEach(body);
};

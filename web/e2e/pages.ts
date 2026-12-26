import { readdirSync } from "node:fs";
import { join, relative, sep } from "node:path";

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

export const sitePages = pages.filter((path) => !path.startsWith("design/"));

export const eachPage = (body: (path: string) => void): void => {
  if (pages.length === 0) throw new Error("dist has no pages: build first");
  pages.forEach(body);
};

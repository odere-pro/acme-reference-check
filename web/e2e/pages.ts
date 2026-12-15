import { readdirSync } from "node:fs";
import { join, relative, sep } from "node:path";
import type { Page } from "@playwright/test";

export const DIST = join(import.meta.dirname, "..", "dist");

const HOST = "127.0.0.1";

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

export type Watch = { problems: string[] };

export async function watch(page: Page): Promise<Watch> {
  const found: Watch = { problems: [] };
  page.on("console", (message) => {
    if (message.type() === "error" || message.type() === "warning")
      found.problems.push(`${message.type()}: ${message.text()}`);
  });
  page.on("pageerror", (error) => found.problems.push(error.message));
  page.on("response", (response) => {
    if (response.status() >= 400)
      found.problems.push(
        `${response.status()}: ${new URL(response.url()).pathname}`,
      );
  });
  await page.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (url.protocol === "data:" || url.hostname === HOST)
      return route.continue();
    found.problems.push(`outside host: ${url.host}`);
    return route.abort();
  });
  return found;
}

export const eachPage = (body: (path: string) => void): void => {
  if (pages.length === 0) throw new Error("dist has no pages: build first");
  pages.forEach(body);
};

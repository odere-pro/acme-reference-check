import type { Page } from "@playwright/test";

export interface Problem {
  code: string;
  detail: string;
}
export interface Watch {
  problems: Problem[];
}

export const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];
const HOST = "127.0.0.1";

function consoleCode(type: string, text: string): string {
  if (
    /requires 'Trusted(HTML|Script|ScriptURL)'|TrustedTypePolicy|"(require-)?trusted-types/.test(
      text,
    )
  )
    return "trusted-types";
  if (/violates the following Content Security Policy/.test(text)) return "csp";
  return `console-${type}`;
}

export async function watch(page: Page): Promise<Watch> {
  const found: Watch = { problems: [] };
  const add = (code: string, detail: string) =>
    found.problems.push({ code, detail });
  page.on("console", (message) => {
    const type = message.type();
    if (type === "error" || type === "warning")
      add(consoleCode(type, message.text()), message.text());
  });
  page.on("pageerror", (error) => add("page-error", error.message));
  page.on("response", (response) => {
    if (response.status() >= 400)
      add(`http-${response.status()}`, new URL(response.url()).pathname);
  });
  await page.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (url.protocol === "data:" || url.hostname === HOST)
      return route.continue();
    add("outside-host", url.host);
    return route.abort();
  });
  return found;
}

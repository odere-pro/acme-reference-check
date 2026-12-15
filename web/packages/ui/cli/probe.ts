import type { Page } from "@playwright/test";

export type Mode = "dark" | "light";
export interface Problem {
  code: string;
  detail: string;
}
export interface Watch {
  problems: Problem[];
}
export interface Visit {
  status: number;
  problems: Problem[];
}
export interface Driver {
  shot(
    url: string,
    width: number,
    mode: Mode,
  ): Promise<{ status: number; png: Buffer }>;
  check(url: string, mode: Mode): Promise<Visit>;
  close(): Promise<void>;
}

export const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];
export const HEIGHT = 800;
const HOST = "127.0.0.1";

export function consoleCode(type: string, text: string): string {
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

export async function axe(page: Page): Promise<Problem[]> {
  const { default: AxeBuilder } = await import("@axe-core/playwright");
  const result = await new AxeBuilder({ page }).withTags(TAGS).analyze();
  return result.violations.map((item) => ({
    code: `axe:${item.id}`,
    detail: `${item.impact}`,
  }));
}

export async function open(page: Page, url: string, mode: Mode) {
  await page.addInitScript((m) => localStorage.setItem("theme", m), mode);
  const response = await page.goto(url);
  await page.waitForLoadState("networkidle");
  await page.evaluate(() => document.fonts.ready);
  return response?.status() ?? 0;
}

export async function chromium(): Promise<Driver> {
  const { chromium: browsers } = await import("@playwright/test");
  const browser = await browsers.launch();
  const visit = async <T>(width: number, use: (page: Page) => Promise<T>) => {
    const context = await browser.newContext({
      viewport: { width, height: HEIGHT },
    });
    try {
      return await use(await context.newPage());
    } finally {
      await context.close();
    }
  };
  return {
    shot: (url, width, mode) =>
      visit(width, async (page) => {
        const status = await open(page, url, mode);
        return { status, png: await page.screenshot({ fullPage: true }) };
      }),
    check: (url, mode) =>
      visit(1280, async (page) => {
        const found = await watch(page);
        const status = await open(page, url, mode);
        return { status, problems: [...(await axe(page)), ...found.problems] };
      }),
    close: () => browser.close(),
  };
}

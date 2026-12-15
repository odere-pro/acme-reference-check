import type { Page } from "@playwright/test";

export type Mode = "dark" | "light";
export interface Driver {
  shot(
    url: string,
    width: number,
    mode: Mode,
  ): Promise<{ status: number; png: Buffer }>;
  close(): Promise<void>;
}

export const HEIGHT = 800;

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
    close: () => browser.close(),
  };
}

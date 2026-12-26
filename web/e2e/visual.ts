import { existsSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { expect, type Page, type TestInfo } from "@playwright/test";
import { expectMode, type Mode, saveMode } from "./mode";
import { type Watch, watch } from "./watch";

export type Clip = { x: number; y: number; width: number; height: number };

export const WIDE = 1280;
export const HEIGHT = 800;
export const PRINT_CAP = 2400;
const SNAPSHOTS = join(import.meta.dirname, "__snapshots__");
const REASON =
  "The visual baselines come from Linux CI only, because the font rendering of each machine differs";

export const shotName = (path: string, ...parts: (string | number)[]) => {
  const names = path.split("/").filter(Boolean);
  return `${[...(names.length > 0 ? names : ["home"]), ...parts].join("-")}.png`;
};

export const storedShots = (): string[] =>
  existsSync(SNAPSHOTS)
    ? readdirSync(SNAPSHOTS).filter((name) => name.endsWith(".png"))
    : [];

export const isDesignShot = (name: string): boolean =>
  name.startsWith("design-");

export async function open(
  page: Page,
  info: TestInfo,
  path: string,
  mode: Mode,
): Promise<Watch> {
  info.skip(process.platform !== "linux" || !process.env["CI"], REASON);
  const found = await watch(page);
  await saveMode(page, mode);
  const response = await page.goto(path);
  expect(response?.status()).toBe(200);
  await expectMode(page, mode);
  await page.waitForLoadState("networkidle");
  await page.evaluate(() => document.fonts.ready);
  return found;
}

export async function pageBox(page: Page, cap: number): Promise<Clip> {
  const width = page.viewportSize()?.width ?? 0;
  const height = await page.evaluate(
    () => document.documentElement.scrollHeight,
  );
  return { x: 0, y: 0, width, height: Math.min(height, cap) };
}

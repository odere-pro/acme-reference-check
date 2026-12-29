import { expect, type Locator, type Page } from "@playwright/test";

export const MODES = ["dark", "light"] as const;
export type Mode = (typeof MODES)[number];

const ATTRIBUTE = "data-mode";
const STORAGE_KEY = "odere-pro-mode";
const KEY = "t";

export const saveMode = async (page: Page, mode: Mode): Promise<void> => {
  await page.addInitScript(
    ({ key, value }) => localStorage.setItem(key, value),
    { key: STORAGE_KEY, value: mode },
  );
};

export const expectMode = (page: Page, mode: Mode): Promise<void> =>
  expect(page.locator("html")).toHaveAttribute(ATTRIBUTE, mode);

export const modeSwitch = (page: Page): Locator =>
  page.getByRole("button", { name: "Dark mode", exact: true });

export const pressModeKey = (page: Page): Promise<void> =>
  modeSwitch(page).press(KEY);

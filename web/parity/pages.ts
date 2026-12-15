import type { Page } from "@playwright/test";

export const OLD = `http://127.0.0.1:${process.env["PARITY_PORT"] ?? 4392}/`;

export const WIDTHS = [1280, 1600, 1920];

export const MODES = ["dark", "light"];

export const LIMIT = 0.01;

const CHANNEL = 32;

export type Facts = {
  headings: string[];
  rows: string[];
  numbers: string[];
  text: string;
};

const KNOWN = /\/diagrams\/[\w-]+\.svg$/;

export async function open(
  page: Page,
  url: string,
  width: number,
  mode: string,
): Promise<void> {
  const failed: string[] = [];
  page.on("requestfailed", (request) => failed.push(request.url()));
  page.on("response", (response) => {
    if (response.status() >= 400 && !KNOWN.test(response.url()))
      failed.push(`${response.status()}: ${response.url()}`);
  });
  await page.setViewportSize({ width, height: 900 });
  await page.addInitScript((value) => {
    localStorage.setItem("theme", value);
  }, mode);
  await page.goto(url, { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  if (failed.length > 0)
    throw new Error(`the page did not load: ${failed.join(", ")}`);
}

export function facts(page: Page): Promise<Facts> {
  return page.evaluate(() => {
    const squash = (text: string | null): string =>
      (text ?? "").replace(/\s+/g, "");
    const shown = (element: Element): boolean =>
      element.closest("[hidden], template") === null;
    const main = document.querySelector("main");
    if (main === null) throw new Error("the page has no main");
    const headings = [...main.querySelectorAll("h1, h2, h3")]
      .filter(shown)
      .map((element) => squash(element.textContent));
    const rows = [...main.querySelectorAll("tr")]
      .filter(shown)
      .map((row) =>
        [...row.querySelectorAll("th, td")]
          .map((cell) => squash(cell.textContent))
          .join("|"),
      )
      .filter((row) => !/^:?-{3,}:?(\|:?-{3,}:?)*$/.test(row));
    const text = main.innerText;
    const numbers = [...new Set(text.match(/\d+(?:[.,]\d+)*%?/g) ?? [])];
    return { headings, rows, numbers, text };
  });
}

export function missing(old: string[], now: string[]): string[] {
  const found = new Set(now);
  return [...new Set(old)].filter((item) => !found.has(item));
}

export function differ(page: Page, old: Buffer, now: Buffer): Promise<number> {
  return page.evaluate(
    async ([first, second, channel]) => {
      const pixels = async (data: string): Promise<ImageData> => {
        const image = new Image();
        image.src = `data:image/png;base64,${data}`;
        await image.decode();
        const canvas = new OffscreenCanvas(image.width, image.height);
        const context = canvas.getContext("2d");
        if (context === null) throw new Error("no 2d context");
        context.drawImage(image, 0, 0);
        return context.getImageData(0, 0, image.width, image.height);
      };
      const a = await pixels(first);
      const b = await pixels(second);
      if (a.width !== b.width || a.height !== b.height) return 1;
      let changed = 0;
      for (let index = 0; index < a.data.length; index += 4) {
        const delta = Math.max(
          Math.abs((a.data[index] ?? 0) - (b.data[index] ?? 0)),
          Math.abs((a.data[index + 1] ?? 0) - (b.data[index + 1] ?? 0)),
          Math.abs((a.data[index + 2] ?? 0) - (b.data[index + 2] ?? 0)),
        );
        if (delta > channel) changed += 1;
      }
      return changed / (a.width * a.height);
    },
    [old.toString("base64"), now.toString("base64"), CHANNEL] as const,
  );
}

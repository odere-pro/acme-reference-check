import { writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { parseArgs, type ParseArgsConfig } from "node:util";
import type { Result } from "./ds.ts";
import type { Driver, Mode } from "./probe.ts";

export interface Browse {
  url: string;
  cwd: string;
  driver: () => Promise<Driver>;
}

export const MODES: Mode[] = ["dark", "light"];
const WIDTHS = ["375", "768", "1280"];
const USE =
  "ds shot <page> [--width 375|768|1280] [--mode dark|light] [--out file]";
const NO_BROWSER =
  "ds: no browser, run npm ci and npx playwright install chromium in web/";

export const fail = (err: string, code = 2): Result => ({
  code,
  out: "",
  err: `${err}\n`,
});

export function parse(args: string[], options: ParseArgsConfig["options"]) {
  try {
    return parseArgs({ args, options, allowPositionals: true });
  } catch {
    return undefined;
  }
}

export interface Site {
  known: string[];
  path: (page: string) => string;
}

export async function site(
  url: string,
  pages: string[],
): Promise<Result | Site> {
  let known: string[];
  try {
    const response = await fetch(`${url}design/workbench.json`);
    known = ((await response.json()) as { pages?: string[] }).pages ?? [];
  } catch {
    return fail(`ds: no ds serve at ${url}, start it with make ds-serve`);
  }
  const bad = pages.find(
    (page) => !page.startsWith("/") && !known.includes(page),
  );
  if (bad !== undefined) return fail(`ds: no page ${bad} in workbench.json`);
  const path = (page: string) =>
    page.startsWith("/") ? page : `/design/${page}`;
  return { known, path };
}

export async function drive(
  browse: Browse,
  use: (driver: Driver) => Promise<Result>,
): Promise<Result> {
  let driver: Driver;
  try {
    driver = await browse.driver();
  } catch {
    return fail(NO_BROWSER);
  }
  try {
    return await use(driver);
  } catch {
    return fail("ds: the browser failed");
  } finally {
    await driver.close();
  }
}

export async function shot(args: string[], browse: Browse): Promise<Result> {
  const parsed = parse(args, {
    width: { type: "string", default: "1280" },
    mode: { type: "string", default: "light" },
    out: { type: "string" },
  });
  const { width, mode, out } = (parsed?.values ?? {}) as Record<string, string>;
  const [page, ...rest] = parsed?.positionals ?? [];
  const fits = WIDTHS.includes(width ?? "") && MODES.includes(mode as Mode);
  if (page === undefined || rest.length || !fits) return fail(`ds: ${USE}`);
  const found = await site(browse.url, [page]);
  if ("code" in found) return found;
  const path = found.path(page);
  const slug = path.split("/").filter(Boolean).join("-") || "home";
  const file = resolve(browse.cwd, out ?? `shot-${slug}-${width}-${mode}.png`);
  return drive(browse, async (driver) => {
    const target = `${browse.url}${path.slice(1)}`;
    const taken = await driver.shot(target, Number(width), mode as Mode);
    if (taken.status !== 200)
      return fail(`ds: status ${taken.status} for ${path}`, 1);
    writeFileSync(file, taken.png);
    const size = `${taken.png.readUInt32BE(16)}x${taken.png.readUInt32BE(20)}`;
    return { code: 0, out: `${file} ${size}\n`, err: "" };
  });
}

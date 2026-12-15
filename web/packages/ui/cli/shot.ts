import { existsSync, statSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { parseArgs, type ParseArgsConfig } from "node:util";
import { SIGNATURE } from "./diff.ts";
import type { Result } from "./ds.ts";
import type { Driver, Mode } from "./probe.ts";

export interface Browse {
  url: string;
  cwd: string;
  driver: () => Promise<Driver>;
  waitMs?: number;
}

export const MODES: Mode[] = ["dark", "light"];
const WIDTHS = ["375", "768", "1280"];
const USE =
  "ds shot <page> [--width 375|768|1280] [--mode dark|light] [--out file]";
const NO_BROWSER =
  "ds: no browser, run make web-setup in the repo, then pnpm exec playwright install chromium in web/";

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
  browse: Browse,
  pages: string[],
): Promise<Result | Site> {
  const where = `${browse.url}design/workbench.json`;
  let response: Response;
  try {
    const signal = AbortSignal.timeout(browse.waitMs ?? 5000);
    response = await fetch(where, { signal });
  } catch {
    return fail(
      `ds: no ds serve at ${browse.url}, start it with make ds-serve`,
    );
  }
  if (!response.ok) return fail(`ds: status ${response.status} for ${where}`);
  const data = (await response.json().catch(() => ({}))) as {
    pages?: unknown;
  };
  const known = Array.isArray(data.pages) ? data.pages.map(String) : [];
  const bad = pages.find(
    (page) => !page.startsWith("/") && !known.includes(page),
  );
  if (bad !== undefined) return fail(`ds: no page ${bad} in workbench.json`);
  const path = (page: string) =>
    page.startsWith("/") ? page.replace(/\/?$/, "/") : `/design/${page}`;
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
    await driver.close().catch(() => undefined);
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
  const found = await site(browse, [page]);
  if ("code" in found) return found;
  const path = found.path(page);
  const slug = path.split("/").filter(Boolean).join("-") || "home";
  const file = resolve(browse.cwd, out ?? `shot-${slug}-${width}-${mode}.png`);
  if (
    !existsSync(dirname(file)) ||
    (existsSync(file) && statSync(file).isDirectory())
  )
    return fail(`ds: cannot write ${file}`);
  return drive(browse, async (driver) => {
    const target = `${browse.url}${path.slice(1)}`;
    const taken = await driver.shot(target, Number(width), mode as Mode);
    if (taken.status !== 200)
      return fail(`ds: status ${taken.status} for ${path}`, 1);
    const head = taken.png.subarray(0, 8).toString("hex");
    if (taken.png.length < 24 || head !== SIGNATURE)
      return fail("ds: the browser gave no PNG");
    writeFileSync(file, taken.png);
    const size = `${taken.png.readUInt32BE(16)}x${taken.png.readUInt32BE(20)}`;
    return { code: 0, out: `${file} ${size}\n`, err: "" };
  });
}

#!/usr/bin/env node
import { join, resolve } from "node:path";
import config from "../../../astro.config.mjs";
import { run } from "./ds.ts";
import { chromium } from "./probe.ts";
import { commandBuild } from "./serve.ts";

const pkg = resolve(import.meta.dirname, "..");
const base = `${(config.base ?? "").replace(/\/+$/, "")}/`;
const pnpm = process.platform === "win32" ? "pnpm.cmd" : "pnpm";
const result = await run(process.argv.slice(2), {
  pkg,
  site: join(process.cwd(), "src"),
  browse: {
    url: process.env["DS_URL"] ?? `http://127.0.0.1:4322${base}`,
    cwd: process.cwd(),
    driver: chromium,
  },
  typecheck: commandBuild(
    pnpm,
    ["--silent", "run", "typecheck"],
    pkg,
    undefined,
    "ignore",
  ),
});
process.stdout.write(result.out);
process.stderr.write(result.err);
process.exitCode = result.code;

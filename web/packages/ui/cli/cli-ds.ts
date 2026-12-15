#!/usr/bin/env node
import { join, resolve } from "node:path";
import { run } from "./ds.ts";
import { commandBuild } from "./serve.ts";

const pkg = resolve(import.meta.dirname, "..");
const npm = process.platform === "win32" ? "npm.cmd" : "npm";
const result = await run(process.argv.slice(2), {
  pkg,
  site: join(process.cwd(), "src"),
  typecheck: commandBuild(
    npm,
    ["run", "typecheck", "--silent"],
    pkg,
    undefined,
    "ignore",
  ),
});
process.stdout.write(result.out);
process.stderr.write(result.err);
process.exitCode = result.code;

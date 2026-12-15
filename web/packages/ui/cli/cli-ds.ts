#!/usr/bin/env node
import { join, resolve } from "node:path";
import { run } from "./ds.ts";

const result = run(process.argv.slice(2), {
  pkg: resolve(import.meta.dirname, ".."),
  site: join(process.cwd(), "src"),
});
process.stdout.write(result.out);
process.stderr.write(result.err);
process.exitCode = result.code;

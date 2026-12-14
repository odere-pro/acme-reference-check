import { join, resolve } from "node:path";
import { lintPackage } from "./lint.ts";

const others = process.argv.slice(2).map((dir) => resolve(dir));
const problems = lintPackage(join(import.meta.dirname, ".."), others);
problems.forEach((line) => console.error(line));
process.exitCode = problems.length ? 1 : 0;

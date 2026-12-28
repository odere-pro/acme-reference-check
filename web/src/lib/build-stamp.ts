import { execFileSync } from "node:child_process";
import { repoRoot } from "./repo-files";

export type Stamp = { commit: string; date: string };

export function stampOf(text: string): Stamp | undefined {
  const found = /^([0-9a-f]{7,40}) (\d{4}-\d{2}-\d{2})$/.exec(text.trim());
  return found ? { commit: found[1] ?? "", date: found[2] ?? "" } : undefined;
}

const lastCommit = (): string =>
  execFileSync("git", ["log", "-1", "--format=%h %cs"], {
    cwd: repoRoot(),
    encoding: "utf8",
    stdio: ["ignore", "pipe", "ignore"],
  });

export function buildStamp(read = lastCommit): Stamp | undefined {
  try {
    return stampOf(read());
  } catch {
    return undefined;
  }
}

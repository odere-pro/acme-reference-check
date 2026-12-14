import { existsSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import type { PathKind } from "./repo-links";

export function repoRoot(start: string = process.cwd()): string {
  let folder = start;
  while (!existsSync(join(folder, "pyproject.toml"))) {
    const parent = dirname(folder);
    if (parent === folder)
      throw new Error("no pyproject.toml above the build folder");
    folder = parent;
  }
  return folder;
}

export function kindIn(root: string): (path: string) => PathKind {
  return (path) => {
    const full = join(root, path);
    if (!existsSync(full)) return null;
    return statSync(full).isDirectory() ? "dir" : "file";
  };
}

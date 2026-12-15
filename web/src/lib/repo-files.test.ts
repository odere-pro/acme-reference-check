import { describe, expect, it } from "vitest";
import { kindIn, repoRoot } from "./repo-files";

describe("repo files", () => {
  it("R-S4 finds the repo root above the build folder", () => {
    const root = repoRoot();
    expect(kindIn(root)("pyproject.toml")).toBe("file");
    expect(kindIn(root)("docs")).toBe("dir");
    expect(kindIn(root)("docs/no-such-file.md")).toBeNull();
  });

  it("R-S4 stops when no folder above holds a pyproject.toml", () => {
    expect(() => repoRoot("/")).toThrow(
      "no pyproject.toml above the build folder",
    );
  });
});

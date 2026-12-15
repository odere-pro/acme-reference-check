import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { markdownRenderer } from "./markdown";
import { toNodes } from "./nodes";
import { kindIn, repoRoot } from "./repo-files";
import { normalize, repoPath, type PathKind } from "./repo-links";
import { html } from "./test-html";

const files: Record<string, PathKind> = {
  "docs/usage.md": "file",
  "docs/faq.md": "file",
  docs: "dir",
  "src/api/TODO.md": "file",
  "site/demo": "dir",
};
const kindOf = (path: string): PathKind => files[path] ?? null;
const toTree = markdownRenderer({
  repo: "https://github.com/o/r",
  branch: "main",
  kindOf,
});
const render = async (markdown: string, base: string): Promise<string> =>
  html(toNodes(await toTree(markdown, base)));
const BASE = "web/src/content/parts";

describe("repo paths", () => {
  it("R-S4 normalizes a path as os.path.normpath does", () => {
    expect(normalize("web/src/content/parts/../../../../docs/usage.md")).toBe(
      "docs/usage.md",
    );
    expect(normalize("web/../../docs/usage.md")).toBe("../docs/usage.md");
    expect(normalize("a/./b//c/")).toBe("a/b/c");
    expect(normalize("")).toBe(".");
  });

  it("R-S4 finds a path from the repo root first, then from the base folder", () => {
    expect(repoPath("docs/usage.md", BASE, kindOf)).toBe("docs/usage.md");
    expect(repoPath("../../../../docs/faq.md#q1", BASE, kindOf)).toBe(
      "docs/faq.md",
    );
    expect(repoPath("../../../../../etc/passwd", BASE, kindOf)).toBeNull();
    expect(repoPath("/docs/usage.md", BASE, kindOf)).toBeNull();
    expect(repoPath("/usage.md", "docs", kindOf)).toBeNull();
    expect(repoPath("nothing.md", BASE, kindOf)).toBeNull();
  });
});

describe("repo links plugin", () => {
  it("R-S4 links a relative file link to the blob on GitHub in a new tab", async () => {
    const out = await render("[usage](../../../../docs/usage.md)", BASE);
    expect(out).toBe(
      '<p><a href="https://github.com/o/r/blob/main/docs/usage.md" target="_blank" rel="noopener">usage</a></p>',
    );
  });

  it("R-S4 links a folder to the tree on GitHub", async () => {
    expect(await render("[demo](../../../../site/demo)", BASE)).toContain(
      'href="https://github.com/o/r/tree/main/site/demo"',
    );
  });

  it("R-S4 keeps anchors, data files and site files, and opens an external link in a new tab", async () => {
    const out = await render(
      "[a](#part) [b](data/models.csv) [c](openapi.json) [d](https://ollama.com)",
      BASE,
    );
    expect(out).toContain('<a href="#part">a</a>');
    expect(out).toContain('<a href="data/models.csv">b</a>');
    expect(out).toContain('<a href="openapi.json">c</a>');
    expect(out).toContain(
      '<a href="https://ollama.com" target="_blank" rel="noopener">d</a>',
    );
  });

  it("R-S4 stops the build when a link names no file of the repo", async () => {
    await expect(
      render("[gone](../../../../docs/gone.md)", BASE),
    ).rejects.toThrow("the link names no file of the repo");
  });

  it("R-S4 links a code path that names a repo file, and only that", async () => {
    const out = await render(
      "See `docs/usage.md`, `src/api/TODO.md`, `make check` and `no/such.md`.",
      ".",
    );
    expect(out).toContain(
      '<a href="https://github.com/o/r/blob/main/docs/usage.md" target="_blank" rel="noopener"><code>docs/usage.md</code></a>',
    );
    expect(out).toContain(
      '<a href="https://github.com/o/r/blob/main/src/api/TODO.md" target="_blank" rel="noopener"><code>src/api/TODO.md</code></a>',
    );
    expect(out).toContain("<code>make check</code>");
    expect(out).toContain("<code>no/such.md</code>");
  });

  it("R-S4 does not link a code path twice or inside a code block", async () => {
    const out = await render(
      "[`docs/usage.md`](docs/usage.md)\n\n```\ndocs/faq.md\n```",
      ".",
    );
    expect(out.match(/<a /g)).toHaveLength(1);
    expect(out).toContain("<pre><code>docs/faq.md\n</code></pre>");
  });

  it("R-S4 marks a verdict cell of a table as a badge", async () => {
    const out = await render(
      "| Metric | Status |\n|---|---|\n| pass_k | PASS |",
      ".",
    );
    expect(out).toContain('<td><span class="badge PASS">PASS</span></td>');
  });

  it("R-S4 drops raw HTML from the Markdown", async () => {
    const out = await render(
      'Text <script>alert(1)</script> <b style="color:red">bold</b>',
      ".",
    );
    expect(out).not.toMatch(/<script|<b |style=/);
  });

  it("R-S4 keeps a mail link, and links a code path that names a folder to the tree", async () => {
    const out = await render("[Mail](mailto:owner). See `site/demo`.", ".");
    expect(out).toContain('<a href="mailto:owner">Mail</a>');
    expect(out).toContain(
      '<a href="https://github.com/o/r/tree/main/site/demo" target="_blank" rel="noopener"><code>site/demo</code></a>',
    );
  });

  it("R-S4 keeps the title of a link that it rewrites", async () => {
    const out = await render('[usage](docs/usage.md "How to use")', ".");
    expect(out).toContain('title="How to use"');
  });

  it("R-S4 renders the parts at the same time with no mix of trees", async () => {
    const texts = ["# One", "# Two", "# One", "# Three"];
    const outs = await Promise.all(
      texts.map((text, i) => render(text, i % 2 === 0 ? "." : BASE)),
    );
    expect(outs.map((out) => out.replace(/<[^>]+>/g, ""))).toEqual([
      "One",
      "Two",
      "One",
      "Three",
    ]);
  });

  it("R-S4 links each repo file that a part names in code, as test_build_site does", async () => {
    const root = repoRoot();
    const folder = join(root, BASE);
    const real = markdownRenderer({
      repo: "https://github.com/o/r",
      branch: "main",
      kindOf: kindIn(root),
    });
    const isFile = (path: string): boolean =>
      existsSync(join(root, path)) && statSync(join(root, path)).isFile();
    const parts = readdirSync(folder).filter(
      (name) => name.endsWith(".md") && name !== "AGENTS.md",
    );
    expect(parts.length).toBeGreaterThan(0);
    const pages: Record<string, string> = {};
    for (const name of parts) {
      const text = readFileSync(join(folder, name), "utf8");
      const out = html(toNodes(await real(text, BASE)));
      pages[name] = out;
      const bare = [
        ...out.matchAll(
          /(?<!">)<code>([\w./-]+\.(?:md|py|yaml|json))<\/code>(?!<\/a>)/g,
        ),
      ].map((found) => found[1] ?? "");
      expect(bare.filter(isFile), name).toEqual([]);
    }
    expect(Object.keys(pages)).toContain("faq.md");
    const faq = readFileSync(join(root, "docs", "faq.md"), "utf8");
    expect(html(toNodes(await real(faq, "docs")))).toContain(
      "o/r/blob/main/docs/guardrails.md",
    );
  });
});

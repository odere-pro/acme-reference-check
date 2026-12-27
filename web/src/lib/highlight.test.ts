import { describe, expect, it } from "vitest";
import { highlight, textOf } from "./highlight";
import { markdownRenderer } from "./markdown";
import { toNodes } from "./nodes";
import { html } from "./test-html";

const render = markdownRenderer({
  repo: "",
  branch: "main",
  kindOf: () => null,
});

const coloured = async (markdown: string): Promise<string> =>
  html(toNodes(await render(markdown, "docs")));

describe("the colours of a code block", () => {
  it("R-S4 marks the command, the option, the variable, the string and the comment", async () => {
    const found = await coloured(
      '```bash\nmake run BUNDLE=a.json\nuv run x --model "b" # note\n```',
    );
    expect(found).toContain('<span class="code-command">make</span> run');
    expect(found).toContain('<span class="code-variable">BUNDLE</span>=a.json');
    expect(found).toContain('<span class="code-option"> --model</span>');
    expect(found).toMatch(/<span class="code-string"> ?"b"<\/span>/);
    expect(found).toMatch(/<span class="code-comment"> ?# note<\/span>/);
    expect(found).not.toContain("style=");
  });

  it("R-S4 keeps the exact text of the code, so a copy gives the same command", async () => {
    const code =
      "make eval \\\n  TASK=a:b \\\n  RUNS=5\n\nsed -i '' \"s/^A=.*/A=$(openssl rand -hex 32)/\" .env\necho ${A:+set} <x>";
    const parts = await highlight(code, "bash");
    expect(parts.map(textOf).join("")).toBe(code);
    expect(textOf(await render(`\`\`\`bash\n${code}\n\`\`\``, "docs"))).toBe(
      `${code}\n`,
    );
  });

  it("R-S4 colours JSON and leaves a block with no known language as it is", async () => {
    expect(await coloured('```json\n{"a": 1}\n```')).toContain(
      '<span class="code-keyword">"a"</span>',
    );
    expect(await coloured("```text\nmake A=1\n```")).toBe(
      '<pre><code class="language-text">make A=1\n</code></pre>',
    );
    expect(await coloured("```\nmake A=1\n```")).toBe(
      "<pre><code>make A=1\n</code></pre>",
    );
  });
});

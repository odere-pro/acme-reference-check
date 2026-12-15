import { siteData } from "../../data";
import { markdownRenderer, type Render } from "../../lib/markdown";
import { toNodes, type UiNode } from "../../lib/nodes";
import { kindIn, repoRoot } from "../../lib/repo-files";

export const PARTS_BASE = "web/src/content/parts";
let render: Render | undefined;

export async function markdownNodes(
  markdown: string,
  base: string = PARTS_BASE,
): Promise<UiNode[]> {
  render ??= markdownRenderer({
    repo: siteData.author.repo,
    branch: siteData.author.branch,
    kindOf: kindIn(repoRoot()),
  });
  return toNodes(await render(markdown, base));
}

export async function inlineNodes(
  markdown: string,
  base?: string,
): Promise<UiNode[]> {
  const nodes = await markdownNodes(markdown, base);
  const [first] = nodes;
  return nodes.length === 1 && first?.type === "element" && first.tag === "p"
    ? first.children
    : nodes;
}

import type { Root } from "hast";
import { toNodes, type UiNode } from "./nodes";

const FRONTMATTER = /^---\n[\s\S]*?\n---\n/;
const COMMENT = /<!--[\s\S]*?-->\n?/g;
const TITLE = /^\s*# (.+?)\n+([\s\S]+?)\n\n/;
const WIDGET_LINE = /^[ \t]*\{\{[^}]*\}\}[ \t]*$/;
const FENCE = /^\s*(`{3,}|~{3,})/;

export type PartText = { title: string; lead: string; body: string };
export type RenderedPart = { title: string; lead: string; nodes: UiNode[] };

export function partText(source: string): PartText {
  const text = source.replace(FRONTMATTER, "").replace(COMMENT, "");
  const found = TITLE.exec(text);
  if (found === null) throw new Error("the page has no title and lead");
  const [whole, title = "", lead = ""] = found;
  return {
    title,
    lead: lead.split(/\s+/).filter(Boolean).join(" "),
    body: text.slice(whole.length),
  };
}

export function markWidgets(body: string): string {
  let fence = "";
  const lines = body.split("\n").map((line) => {
    const marker = FENCE.exec(line)?.[1] ?? "";
    if (fence === "" && marker !== "") fence = marker;
    else if (
      marker !== "" &&
      marker.startsWith(fence[0] ?? "") &&
      marker.length >= fence.length
    )
      fence = "";
    return fence === "" && marker === "" && WIDGET_LINE.test(line)
      ? `\n${line}\n`
      : line;
  });
  return lines.join("\n");
}

export async function renderPart(
  source: string,
  render: (markdown: string) => Promise<Root>,
): Promise<RenderedPart> {
  const { title, lead, body } = partText(source);
  return { title, lead, nodes: toNodes(await render(markWidgets(body))) };
}

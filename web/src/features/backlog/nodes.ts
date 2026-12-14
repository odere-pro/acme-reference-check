import { siteData } from "../../data";
import type { UiNode } from "../../lib/nodes";
import { inlineNodes } from "../presentation/markdown";
import { backlog } from "./backlog";

const el = (
  tag: string,
  attrs: Record<string, string>,
  children: UiNode[],
): UiNode => ({ type: "element", tag, attrs, children });

export async function todoNodes(): Promise<UiNode[]> {
  const { repo, branch } = siteData.author;
  const out: UiNode[] = [];
  for (const group of backlog(siteData.todos)) {
    const items: UiNode[] = [];
    for (const item of group.items) {
      const url = `${repo}/blob/${branch}/${item.source}`;
      const markdown = `[\`${item.label}\`](${url}): ${item.markdown}`;
      items.push(
        el("li", { class: "todo" }, await inlineNodes(markdown, item.base)),
      );
    }
    out.push(el("h2", {}, [{ type: "text", value: group.title }]));
    out.push(el("ul", { class: "todos" }, items));
  }
  return out;
}

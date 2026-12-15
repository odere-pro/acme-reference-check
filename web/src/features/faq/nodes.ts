import { siteData } from "../../data";
import type { UiNode } from "../../lib/nodes";
import { inlineNodes } from "../presentation/markdown";
import { faqGroups } from "./faq";

const text = (value: string): UiNode => ({ type: "text", value });
const el = (
  tag: string,
  attrs: Record<string, string>,
  ...children: UiNode[]
): UiNode => ({ type: "element", tag, attrs, children });

async function line(kind: "q" | "a", n: number, markdown: string) {
  const label = `${kind.toUpperCase()}${n}:`;
  const body = await inlineNodes(markdown, "docs");
  return el("p", { class: kind }, el("b", {}, text(label)), text(" "), ...body);
}

export async function faqNodes(): Promise<UiNode[]> {
  const out: UiNode[] = [];
  for (const group of faqGroups(siteData.faq)) {
    out.push(el("h2", {}, text(group.role)));
    for (const item of group.items)
      out.push(
        el(
          "div",
          { class: "qa" },
          await line("q", item.number, item.question),
          await line("a", item.number, item.answer),
        ),
      );
  }
  return out;
}

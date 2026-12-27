import { siteData } from "../../data";
import type { UiNode } from "../../lib/nodes";
import { inlineNodes } from "../presentation/markdown";
import { faqGroups } from "./faq";

const SOURCE = /^([\s\S]*?)\s+(Sources?: [\s\S]+)$/;

const text = (value: string): UiNode => ({ type: "text", value });
const el = (
  tag: string,
  attrs: Record<string, string>,
  ...children: UiNode[]
): UiNode => ({ type: "element", tag, attrs, children });

export const questionId = (n: number): string => `q${n}`;

export function answerParts(answer: string): {
  body: string;
  source?: string;
} {
  const found = SOURCE.exec(answer);
  return found
    ? { body: found[1] ?? "", source: found[2] ?? "" }
    : { body: answer };
}

const line = async (kind: string, markdown: string, ...before: UiNode[]) =>
  el("p", { class: kind }, ...before, ...(await inlineNodes(markdown, "docs")));

export async function item(n: number, question: string, answer: string) {
  const id = questionId(n);
  const { body, source } = answerParts(answer);
  const link = el("a", { href: `#${id}` }, text(`Q${n}`));
  return el(
    "div",
    { class: "qa", id },
    await line("q", question, link, text(" ")),
    await line("a", body),
    ...(source === undefined ? [] : [await line("src", source)]),
  );
}

export async function faqNodes(): Promise<UiNode[]> {
  const out: UiNode[] = [];
  for (const group of faqGroups(siteData.faq)) {
    out.push(el("h2", {}, text(group.role)));
    for (const row of group.items)
      out.push(await item(row.number, row.question, row.answer));
  }
  return out;
}

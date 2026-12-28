import { siteData } from "../../data";
import type { UiNode } from "../../lib/nodes";
import { inlineNodes } from "../presentation/markdown";
import { faqGroups, questionId } from "./faq";

const SOURCE = /^([\s\S]*?)\s+(Sources?: [\s\S]+)$/;

const text = (value: string): UiNode => ({ type: "text", value });
const el = (
  tag: string,
  attrs: Record<string, string>,
  ...children: UiNode[]
): UiNode => ({ type: "element", tag, attrs, children });

export const ROLES_ARG = "roles";

export const roleKey = (at: number): string => String(at + 1);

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

export async function item(
  n: number,
  question: string,
  answer: string,
  role = "",
) {
  const id = questionId(n);
  const { body, source } = answerParts(answer);
  const link = el("a", { href: `#${id}` }, text(`Q${n}`));
  return el(
    "div",
    { class: "qa", id, ...(role === "" ? {} : { "data-role": role }) },
    await line("q", question, link, text(" ")),
    await line("a", body),
    ...(source === undefined ? [] : [await line("src", source)]),
  );
}

export async function faqItems(): Promise<UiNode[]> {
  const out: UiNode[] = [];
  for (const [at, group] of faqGroups(siteData.faq).entries()) {
    out.push(el("h2", {}, text(group.role)));
    for (const row of group.items)
      out.push(await item(row.number, row.question, row.answer, roleKey(at)));
  }
  return out;
}

export async function faqNodes(): Promise<UiNode[]> {
  return [
    { type: "widget", name: "faq", arg: ROLES_ARG },
    ...(await faqItems()),
  ];
}

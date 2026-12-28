import type { Dataset } from "../../data/schema";

export type FaqItem = { number: number; question: string; answer: string };
export type FaqGroup = { role: string; items: FaqItem[] };

export const questionId = (n: number): string => `q${n}`;

export function faqGroups(faq: Dataset<"faq">): FaqGroup[] {
  const groups: FaqGroup[] = [];
  faq.forEach((row, index) => {
    if (row.number !== index + 1)
      throw new Error(`the FAQ numbers are not in order at ${row.number}`);
    const item = {
      number: row.number,
      question: row.question,
      answer: row.answer,
    };
    const last = groups.at(-1);
    if (last !== undefined && last.role === row.role) last.items.push(item);
    else groups.push({ role: row.role, items: [item] });
  });
  return groups;
}

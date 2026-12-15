import type { UiNode } from "../../lib/nodes";

const text = (value: string): UiNode => ({ type: "text", value });
const el = (tag: string, ...children: UiNode[]): UiNode => ({
  type: "element",
  tag,
  attrs: {},
  children,
});

function markText(value: string): UiNode[] {
  const [head = "", ...rest] = value.split(". Measured: ");
  const start = head.startsWith("Target: ")
    ? [el("strong", text("Target:")), text(head.slice(7))]
    : [text(head)];
  return [
    ...start,
    ...rest.flatMap((part) => [
      text("."),
      el("br"),
      el("strong", text("Measured:")),
      text(` ${part}`),
    ]),
  ];
}

export function markNfr(nodes: UiNode[], inCell = false): UiNode[] {
  return nodes.flatMap((node) => {
    if (node.type === "text") return inCell ? markText(node.value) : [node];
    if (node.type === "widget") return [node];
    const cell = node.tag === "td" || (inCell && node.tag !== "code");
    return [{ ...node, children: markNfr(node.children, cell) }];
  });
}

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

function markCell(children: UiNode[]): UiNode[] {
  const first = children.findIndex((node) => node.type === "text");
  return children.flatMap((node, at) =>
    at === first && node.type === "text" ? markText(node.value) : [node],
  );
}

export function markNfr(nodes: UiNode[]): UiNode[] {
  return nodes.map((node) => {
    if (node.type !== "element") return node;
    if (node.tag === "td")
      return { ...node, children: markCell(node.children) };
    return { ...node, children: markNfr(node.children) };
  });
}

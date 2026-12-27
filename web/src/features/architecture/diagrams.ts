import type { Element, Root } from "hast";
import { fromHtml } from "hast-util-from-html";
import { visit } from "unist-util-visit";
import { toNodes, type UiNode } from "../../lib/nodes";

export type Diagram = { id: string; caption: string; nodes: UiNode[] };

const figureId = (name: string): string => `figure-${name}`;

export function figureLinks(nodes: UiNode[]): UiNode[] {
  return nodes.map((node) => {
    if (node.type === "element")
      return { ...node, children: figureLinks(node.children) };
    if (node.type !== "widget" || node.name !== "diagram") return node;
    return {
      type: "element",
      tag: "p",
      attrs: {},
      children: [
        { type: "text", value: "Diagram: " },
        {
          type: "element",
          tag: "a",
          attrs: { href: `#${figureId(node.arg)}` },
          children: [{ type: "text", value: node.caption ?? node.arg }],
        },
      ],
    };
  });
}

function titleOf(tree: Root): string | null {
  let title: string | null = null;
  visit(tree, "element", (node: Element) => {
    const [child] = node.children;
    if (title === null && node.tagName === "title" && child?.type === "text")
      title = child.value;
  });
  return title;
}

export function diagram(name: string, source: string): Diagram {
  const tree = fromHtml(source.trim(), { fragment: true });
  visit(tree, "element", (node: Element) => {
    for (const [key, value] of Object.entries(node.properties)) {
      if (key === "id" && typeof value === "string")
        node.properties[key] = `${name}-${value}`;
      else if (typeof value === "string" && value.includes("url(#")) {
        node.properties[key] = value.replace(
          /url\(#([\w-]+)\)/g,
          `url(#${name}-$1)`,
        );
      }
    }
  });
  return {
    id: figureId(name),
    caption: titleOf(tree) ?? name,
    nodes: toNodes(tree),
  };
}

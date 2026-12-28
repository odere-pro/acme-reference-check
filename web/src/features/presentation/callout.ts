import type { UiNode } from "../../lib/nodes";
import { textOf } from "./home";

export type CalloutView = {
  label: string;
  icon: "warning" | "info";
  nodes: UiNode[];
};

const LABEL = /^(Warning|Before you start):?$/;

export function calloutOf(node: UiNode): CalloutView | undefined {
  if (node.type !== "element" || node.tag !== "blockquote") return undefined;
  const parts = node.children.filter((child) => child.type === "element");
  const [first, ...rest] = parts;
  if (first?.tag !== "p") return undefined;
  const [strong, ...text] = first.children;
  if (strong?.type !== "element" || strong.tag !== "strong") return undefined;
  const label = LABEL.exec(textOf(strong.children))?.[1];
  if (label === undefined) return undefined;
  return {
    label,
    icon: label === "Warning" ? "warning" : "info",
    nodes: [{ ...first, children: text }, ...rest],
  };
}

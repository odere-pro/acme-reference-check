import type { UiNode } from "../../lib/nodes";

const VERDICT = /^([^<]*?) (PASS|FAIL)$/;

export function markVerdicts(nodes: UiNode[]): UiNode[] {
  return nodes.map((node) => {
    if (node.type !== "element") return node;
    const [child] = node.children;
    const found =
      node.tag === "td" && node.children.length === 1 && child?.type === "text"
        ? VERDICT.exec(child.value)
        : null;
    if (found === null)
      return { ...node, children: markVerdicts(node.children) };
    const [, value = "", verdict = ""] = found;
    const badge: UiNode = {
      type: "element",
      tag: "span",
      attrs: { class: `badge ${verdict}` },
      children: [{ type: "text", value: verdict }],
    };
    const tone = verdict === "PASS" ? "good" : "bad";
    return {
      ...node,
      attrs: { ...node.attrs, class: tone },
      children: [{ type: "text", value: `${value} ` }, badge],
    };
  });
}

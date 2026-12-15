import { readdirSync } from "node:fs";
import { join } from "node:path";
import type { UiNode } from "../../lib/nodes";
import { repoRoot } from "../../lib/repo-files";

const DIAGRAM = /^diagrams\/([\w-]+)\.svg$/;

const diagramOf = (node: UiNode): string | undefined =>
  node.type === "element" && node.tag === "img"
    ? DIAGRAM.exec(String(node.attrs["src"] ?? ""))?.[1]
    : undefined;

export const diagramNames = (): Set<string> =>
  new Set(
    readdirSync(join(repoRoot(), "docs", "diagrams"))
      .filter((file) => file.endsWith(".svg"))
      .map((file) => file.slice(0, -4)),
  );

function toWidgets(
  nodes: UiNode[],
  names: Set<string>,
  seen: Set<string>,
): UiNode[] {
  return nodes.map((node) => {
    if (node.type !== "element") return node;
    const [only] = node.children;
    const name = only === undefined ? undefined : diagramOf(only);
    if (node.tag === "p" && node.children.length === 1 && name !== undefined) {
      if (!names.has(name))
        throw new Error(`the doc names a missing diagram: ${name}.svg`);
      if (seen.has(name))
        throw new Error(`the doc shows a diagram 2 times: ${name}.svg`);
      seen.add(name);
      const alt = only?.type === "element" ? only.attrs["alt"] : undefined;
      return {
        type: "widget",
        name: "diagram",
        arg: name,
        ...(typeof alt === "string" && alt !== "" ? { caption: alt } : {}),
      };
    }
    const lone = node.children.map(diagramOf).find((n) => n !== undefined);
    if (lone !== undefined)
      throw new Error(`a diagram stands alone in its paragraph: ${lone}.svg`);
    return { ...node, children: toWidgets(node.children, names, seen) };
  });
}

const isDiagram = (node: UiNode): boolean =>
  node.type === "element" &&
  node.tag === "p" &&
  node.children.length === 1 &&
  node.children[0] !== undefined &&
  diagramOf(node.children[0]) !== undefined;

export const withoutDiagrams = (nodes: UiNode[]): UiNode[] =>
  nodes
    .filter((node) => !isDiagram(node))
    .map((node) =>
      node.type === "element"
        ? { ...node, children: withoutDiagrams(node.children) }
        : node,
    );

export const docImages = (
  nodes: UiNode[],
  names: Set<string> = diagramNames(),
): UiNode[] => toWidgets(nodes, names, new Set());

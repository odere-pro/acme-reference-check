import type { UiNode } from "../../lib/nodes";

const DIAGRAM = /^diagrams\/([\w-]+\.svg)$/;

export function docImages(
  nodes: UiNode[],
  urls: Record<string, string>,
): UiNode[] {
  return nodes.map((node) => {
    if (node.type !== "element") return node;
    const src = node.attrs["src"];
    const name = typeof src === "string" ? DIAGRAM.exec(src)?.[1] : undefined;
    const children = docImages(node.children, urls);
    if (node.tag !== "img" || name === undefined) return { ...node, children };
    const url = urls[name];
    if (url === undefined)
      throw new Error(`the doc names a missing diagram: ${name}`);
    return { ...node, attrs: { ...node.attrs, src: url }, children };
  });
}

export const diagramUrls = (files: Record<string, string>) =>
  Object.fromEntries(
    Object.entries(files).map(([path, url]) => [
      path.split("/").pop() ?? path,
      url,
    ]),
  );

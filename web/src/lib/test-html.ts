import type { UiNode } from "./nodes";

const escape = (text: string): string =>
  text.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");

export function html(nodes: UiNode[]): string {
  return nodes
    .map((node) => {
      if (node.type === "text") return escape(node.value);
      if (node.type === "widget")
        return `{{${node.name}${node.arg ? `: ${node.arg}` : ""}}}`;
      const attrs = Object.entries(node.attrs).map(([key, value]) =>
        value === true ? ` ${key}` : ` ${key}="${escape(value)}"`,
      );
      return `<${node.tag}${attrs.join("")}>${html(node.children)}</${node.tag}>`;
    })
    .join("");
}

export function withoutScope(markup: string): string {
  return markup.replace(/ data-astro-cid-\w+/g, "");
}

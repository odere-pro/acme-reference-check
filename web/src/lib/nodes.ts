import type { ElementContent, Properties, Root, RootContent } from "hast";

export type Attrs = Record<string, string | true>;
export type UiNode =
  | { type: "text"; value: string }
  | { type: "element"; tag: string; attrs: Attrs; children: UiNode[] }
  | { type: "widget"; name: string; arg: string };

const WIDGET = /^\{\{([\w-]+)(?:: ([^}]+))?\}\}$/;
const WIDGET_LIKE = /^\{\{[\s\S]*\}\}$/;
const UNSAFE_URL = /^\s*(javascript|vbscript|data):/i;
const NAMES: Record<string, string> = { className: "class", htmlFor: "for" };
const TAGS = new Set(
  "a blockquote br code del div em h1 h2 h3 h4 h5 h6 hr img input li ol p pre section span strong sup table tbody td th thead tr ul".split(
    " ",
  ),
);

function attrName(key: string): string {
  if (/^aria[A-Z]/.test(key)) return `aria-${key.slice(4).toLowerCase()}`;
  if (/^data[A-Z]/.test(key))
    return key.replace(/[A-Z]/g, (c) => `-${c.toLowerCase()}`);
  return NAMES[key] ?? key.toLowerCase();
}

export function attrsOf(properties: Properties): Attrs {
  const out: Attrs = {};
  for (const [key, value] of Object.entries(properties)) {
    const name = attrName(key);
    if (
      value === false ||
      value === null ||
      value === undefined ||
      name === "style" ||
      name.startsWith("on")
    )
      continue;
    if ((name === "href" || name === "src") && UNSAFE_URL.test(String(value)))
      throw new Error(`the Markdown holds an unsafe ${name}`);
    out[name] =
      value === true
        ? true
        : Array.isArray(value)
          ? value.join(" ")
          : String(value);
  }
  return out;
}

function widgetOf(node: ElementContent): UiNode | null {
  if (
    node.type !== "element" ||
    node.tagName !== "p" ||
    node.children.length !== 1
  )
    return null;
  const [child] = node.children;
  const text = child?.type === "text" ? child.value : "";
  const found = WIDGET.exec(text);
  if (found === null && WIDGET_LIKE.test(text))
    throw new Error(`the widget line does not parse: ${text}`);
  return found
    ? { type: "widget", name: found[1] ?? "", arg: (found[2] ?? "").trim() }
    : null;
}

function toNode(node: RootContent): UiNode[] {
  if (node.type === "text") return [{ type: "text", value: node.value }];
  if (node.type !== "element") return [];
  if (!TAGS.has(node.tagName)) {
    throw new Error(
      `the Markdown holds an element that the site does not allow: ${node.tagName}`,
    );
  }
  const widget = widgetOf(node);
  if (widget) return [widget];
  return [
    {
      type: "element",
      tag: node.tagName,
      attrs: attrsOf(node.properties),
      children: node.children.flatMap(toNode),
    },
  ];
}

export function toNodes(root: Root): UiNode[] {
  return root.children.flatMap(toNode);
}

export function widgetsIn(nodes: UiNode[]): { name: string; arg: string }[] {
  return nodes.flatMap((node) => {
    if (node.type === "widget") return [{ name: node.name, arg: node.arg }];
    return node.type === "element" ? widgetsIn(node.children) : [];
  });
}

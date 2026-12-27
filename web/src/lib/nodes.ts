import type { ElementContent, Properties, Root, RootContent } from "hast";
import { find, html, svg, type Schema } from "property-information";

export type Attrs = Record<string, string | true>;
export type UiNode =
  | { type: "text"; value: string }
  | { type: "element"; tag: string; attrs: Attrs; children: UiNode[] }
  | { type: "widget"; name: string; arg: string; caption?: string };

const WIDGET = /^\{\{([\w-]+)(?:: ([^}]+))?\}\}$/;
const WIDGET_LIKE = /^\{\{[\s\S]*\}\}$/;
const UNBROKEN =
  /(?<![\w/.-])((?:[A-Z][A-Z\d]*(?:-[A-Z]*\d+)+|[\w-]{1,20}-[\w-]{1,20}\.(?:json|md|py|ts|yaml))(?![\w/-]))/;
const UNBROKEN_LIMIT = 24;
const CELL_LIMIT = 32;
const UNSAFE_URL = /^\s*(javascript|vbscript|data):/i;
const TAGS = new Set(
  "a blockquote br code del div em h1 h2 h3 h4 h5 h6 hr img input li ol p pre section span strong sup table tbody td th thead tr ul".split(
    " ",
  ),
);
const SVG_TAGS = new Set(
  "svg g defs marker title desc rect path line polyline polygon circle ellipse text tspan".split(
    " ",
  ),
);

export function attrsOf(properties: Properties, schema: Schema = html): Attrs {
  const out: Attrs = {};
  for (const [key, value] of Object.entries(properties)) {
    const name = find(schema, key).attribute;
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

function textNodes(value: string): UiNode[] {
  return value.split(UNBROKEN).flatMap((part, at): UiNode[] => {
    if (part === "") return [];
    const text: UiNode = { type: "text", value: part };
    return at % 2 === 1 && part.length <= UNBROKEN_LIMIT
      ? [
          {
            type: "element",
            tag: "span",
            attrs: { class: "nowrap" },
            children: [text],
          },
        ]
      : [text];
  });
}

export function cellClass(text: string): string | undefined {
  if (text.length === 0) return undefined;
  return text.length <= CELL_LIMIT ? "nowrap" : "long";
}

export function textOf(nodes: UiNode[]): string {
  return nodes
    .map((node) =>
      node.type === "text"
        ? node.value
        : node.type === "element"
          ? textOf(node.children)
          : "",
    )
    .join("");
}

function toNode(
  node: RootContent,
  schema: Schema = html,
  exact = false,
): UiNode[] {
  if (node.type === "text")
    return exact
      ? [{ type: "text", value: node.value }]
      : textNodes(node.value);
  if (node.type !== "element") return [];
  const inSvg = schema === svg || node.tagName === "svg";
  if (!(inSvg ? SVG_TAGS : TAGS).has(node.tagName)) {
    throw new Error(
      `the Markdown holds an element that the site does not allow: ${node.tagName}`,
    );
  }
  const widget = inSvg ? null : widgetOf(node);
  if (widget) return [widget];
  const next = inSvg ? svg : html;
  const keep = exact || inSvg || node.tagName === "code";
  const attrs = attrsOf(node.properties, next);
  const children = node.children.flatMap((child) => toNode(child, next, keep));
  const cell = node.tagName === "td" ? cellClass(textOf(children)) : undefined;
  if (cell !== undefined) attrs["class"] = cell;
  return [{ type: "element", tag: node.tagName, attrs, children }];
}

export function toNodes(root: Root): UiNode[] {
  return root.children.flatMap((child) => toNode(child));
}

export function widgetsIn(nodes: UiNode[]): { name: string; arg: string }[] {
  return nodes.flatMap((node) => {
    if (node.type === "widget") return [{ name: node.name, arg: node.arg }];
    return node.type === "element" ? widgetsIn(node.children) : [];
  });
}

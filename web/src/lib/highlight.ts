import {
  createShikiHighlighter,
  type ShikiHighlighter,
} from "@astrojs/markdown-remark/shiki";
import type { Element, ElementContent, Root } from "hast";
import { visit } from "unist-util-visit";

const LANGUAGES = new Set(["bash", "json", "python"]);
const TOKEN = /--astro-code-(?:token-)?([\w-]+)/;
const VARIABLE = /^(\s*)([A-Z][A-Z\d_]+)(?==|$)/;
const CLASSES: Record<string, string> = {
  function: "code-command",
  keyword: "code-keyword",
  constant: "code-value",
  "string-expression": "code-string",
  comment: "code-comment",
};
let highlighter: Promise<ShikiHighlighter> | undefined;
const warm = new Map<string, Promise<unknown>>();

const text = (value: string): ElementContent => ({ type: "text", value });
const span = (name: string, value: string): ElementContent => ({
  type: "element",
  tagName: "span",
  properties: { className: [name] },
  children: [text(value)],
});

export function textOf(node: Root | ElementContent): string {
  if (node.type === "text") return node.value;
  return "children" in node
    ? node.children
        .map((child) => (child.type === "doctype" ? "" : textOf(child)))
        .join("")
    : "";
}

function tokens(
  kind: string,
  value: string,
  language: string,
): ElementContent[] {
  const name = CLASSES[kind];
  if (name !== undefined) return [span(name, value)];
  if (language !== "bash") return [text(value)];
  if (/^\s*-/.test(value)) return [span("code-option", value)];
  const found = VARIABLE.exec(value);
  if (found === null) return [text(value)];
  const [head, space = "", variable = ""] = found;
  return [
    text(space),
    span("code-variable", variable),
    text(value.slice(head.length)),
  ];
}

function coloured(node: Root, language: string): ElementContent[] {
  const out: ElementContent[] = [];
  visit(node, (child) => {
    if (child.type === "text") {
      out.push(text(child.value));
      return "skip";
    }
    if (child.type !== "element") return undefined;
    const kind = TOKEN.exec(String(child.properties["style"] ?? ""))?.[1];
    if (child.tagName !== "span" || kind === undefined) return undefined;
    out.push(...tokens(kind, textOf(child), language));
    return "skip";
  });
  return out;
}

export async function highlight(
  code: string,
  language: string,
): Promise<ElementContent[]> {
  highlighter ??= createShikiHighlighter({ theme: "css-variables" });
  const shiki = await highlighter;
  if (!warm.has(language)) warm.set(language, shiki.codeToHast(code, language));
  await warm.get(language);
  const tree = await shiki.codeToHast(code, language);
  const out = coloured(tree, language);
  if (out.map(textOf).join("") !== code)
    throw new Error(`the colours change the text of a code block: ${code}`);
  return out;
}

export function rehypeHighlight() {
  return async (tree: Root): Promise<void> => {
    const blocks: { code: Element; language: string }[] = [];
    visit(tree, "element", (node) => {
      const [code] = node.children;
      if (node.tagName !== "pre" || code?.type !== "element") return;
      const language = String(code.properties["className"] ?? "").replace(
        /^language-/,
        "",
      );
      if (LANGUAGES.has(language)) blocks.push({ code, language });
    });
    for (const { code, language } of blocks) {
      const source = textOf(code).replace(/\n$/, "");
      code.children = [...(await highlight(source, language)), text("\n")];
    }
  };
}

import type { Element, Root } from "hast";
import { SKIP, visit } from "unist-util-visit";

export type PathKind = "file" | "dir" | null;
export type RepoLinks = {
  repo: string;
  branch: string;
  base: string;
  kindOf: (path: string) => PathKind;
};

const KEEP = /^(https?:\/\/|mailto:|#|data\/|[\w-]+\.(html|json|csv|svg)$)/;
const CODE_PATH = /^[\w./@-]*[./][\w./@-]*$/;
const BADGES = new Set(["PASS", "FAIL", "REPORT", "SKIP", "REVIEW"]);

export function normalize(path: string): string {
  const out: string[] = [];
  for (const part of path.split("/")) {
    if (part === "" || part === ".") continue;
    if (part === ".." && out.length > 0 && out.at(-1) !== "..") out.pop();
    else out.push(part);
  }
  return out.join("/") || ".";
}

export function repoPath(
  text: string,
  base: string,
  kindOf: RepoLinks["kindOf"],
): string | null {
  if (text.startsWith("/")) return null;
  for (const candidate of [text, `${base}/${text}`]) {
    const path = normalize(candidate.split("#")[0] ?? "");
    if (path !== "." && !path.startsWith("..") && kindOf(path) !== null)
      return path;
  }
  return null;
}

export function fileUrl(path: string, options: RepoLinks): string {
  const kind = options.kindOf(path) === "dir" ? "tree" : "blob";
  return `${options.repo}/${kind}/${options.branch}/${path}`;
}

function onlyText(node: Element): string | null {
  const [child] = node.children;
  return node.children.length === 1 && child?.type === "text"
    ? child.value
    : null;
}

function external(node: Element, href: string): void {
  node.properties = {
    ...node.properties,
    href,
    target: "_blank",
    rel: ["noopener"],
  };
}

function linkAnchor(node: Element, options: RepoLinks): void {
  const href = String(node.properties["href"] ?? "");
  if (KEEP.test(href)) {
    if (href.startsWith("http")) external(node, href);
    return;
  }
  const path = repoPath(href, options.base, options.kindOf);
  if (path === null)
    throw new Error(
      `the link names no file of the repo: ${options.base} ${href}`,
    );
  external(node, fileUrl(path, options));
}

export function rehypeRepoLinks(options: RepoLinks) {
  return (tree: Root): void => {
    visit(tree, "element", (node, index, parent) => {
      if (node.tagName === "a") {
        linkAnchor(node, options);
        return SKIP;
      }
      if (node.tagName === "pre") return SKIP;
      if (node.tagName === "td" && BADGES.has(onlyText(node) ?? "")) {
        const value = onlyText(node) ?? "";
        node.children = [
          {
            type: "element",
            tagName: "span",
            properties: { className: ["badge", value] },
            children: [{ type: "text", value }],
          },
        ];
        return SKIP;
      }
      const text = node.tagName === "code" ? onlyText(node) : null;
      const path =
        text !== null && CODE_PATH.test(text)
          ? repoPath(text, options.base, options.kindOf)
          : null;
      if (path === null || parent === undefined || index === undefined)
        return undefined;
      const link: Element = {
        type: "element",
        tagName: "a",
        properties: {},
        children: [node],
      };
      external(link, fileUrl(path, options));
      parent.children[index] = link;
      return SKIP;
    });
  };
}

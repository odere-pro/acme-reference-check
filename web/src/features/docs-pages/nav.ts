import { widgetsIn, type UiNode } from "../../lib/nodes";
import { withBase } from "../../lib/url";

export type DocSource = {
  collection: "docs" | "adr";
  id: string;
  body: string;
  filePath: string;
  description: string;
};
export type DocLink = {
  slug: string;
  href: string;
  title: string;
  description: string;
  folder: string;
};
export type DocPage = DocLink & { body: string };
export type NavGroup = { folder: string; links: DocLink[] };

const TITLE = /^# (.+)$/m;
const INLINE = /[`*_]/g;

export function docFolder(filePath: string): string {
  const parts = filePath.replace(/^(\.\.\/)+/, "").split("/");
  if (parts[0] !== "docs" || parts.length < 2)
    throw new Error(`the doc is not in the docs folder: ${filePath}`);
  return parts.slice(0, -1).join("/");
}

export function docPage(source: DocSource, siteBase: string): DocPage {
  const slug = source.collection === "adr" ? `adr/${source.id}` : source.id;
  const title = TITLE.exec(source.body)?.[1]?.replace(INLINE, "").trim();
  if (title === undefined) throw new Error(`the doc has no title: ${slug}`);
  return {
    slug,
    href: withBase(siteBase, `docs/${slug}/`),
    title,
    description: source.description,
    folder: docFolder(source.filePath),
    body: source.body,
  };
}

export function docNodes(nodes: UiNode[], slug: string): UiNode[] {
  if (widgetsIn(nodes).length > 0)
    throw new Error(`the doc holds a widget line of the parts: ${slug}`);
  return nodes;
}

export function navGroups(pages: DocPage[]): NavGroup[] {
  const links = pages.map((page): DocLink => ({
    slug: page.slug,
    href: page.href,
    title: page.title,
    description: page.description,
    folder: page.folder,
  }));
  const folders = [...new Set(links.map((link) => link.folder))].sort(
    (a, b) => Number(b === "docs") - Number(a === "docs") || a.localeCompare(b),
  );
  return folders.map((folder) => ({
    folder,
    links: links
      .filter((link) => link.folder === folder)
      .sort((a, b) => a.slug.localeCompare(b.slug)),
  }));
}

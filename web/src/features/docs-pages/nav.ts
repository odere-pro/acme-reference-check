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
  body: string;
};
export type NavGroup = { folder: string; links: DocLink[] };

const TITLE = /^# (.+)$/m;

export function docFolder(filePath: string): string {
  const parts = filePath.replace(/^(\.\.\/)+/, "").split("/");
  if (parts[0] !== "docs" || parts.length < 2)
    throw new Error(`the doc is not in the docs folder: ${filePath}`);
  return parts.slice(0, -1).join("/");
}

export function docLink(source: DocSource, siteBase: string): DocLink {
  const slug = source.collection === "adr" ? `adr/${source.id}` : source.id;
  const title = TITLE.exec(source.body)?.[1]?.trim();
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

export function navGroups(links: DocLink[]): NavGroup[] {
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

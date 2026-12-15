import type { MarkdownInstance } from "astro";

type Markdown = MarkdownInstance<{ description?: string }>;

const files = import.meta.glob<Markdown>(
  ["../../docs/*.md", "!../../docs/AGENTS.md"],
  { eager: true },
);

const changes = import.meta.glob<Markdown>("../../CHANGELOG.md", {
  eager: true,
});

const toPage = (file: Markdown) => ({
  name: file.getHeadings().find((heading) => heading.depth === 1)?.text ?? "",
  description: file.frontmatter.description ?? "",
  Content: file.Content,
});

export const GUIDES = Object.entries(files)
  .sort(([a], [b]) => a.localeCompare(b))
  .map(([path, file]) => ({
    ...toPage(file),
    page: `guidelines/${path.replace(/^.*\/|\.md$/g, "")}/`,
  }));

export const CHANGES = Object.values(changes).map(toPage);

export const GUIDELINES = [
  ...GUIDES.map(({ name, page }) => ({ name, page })),
  { name: "Site pages", page: "site/" },
  { name: "Changes", page: "changes/" },
];

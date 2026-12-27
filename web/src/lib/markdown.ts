import {
  createMarkdownProcessor,
  type MarkdownRenderer,
} from "@astrojs/markdown-remark";
import type { Root } from "hast";
import { rehypeHighlight } from "./highlight";
import { rehypeRepoLinks, type RepoLinks } from "./repo-links";

export type Render = (markdown: string, base: string) => Promise<Root>;
type Sink = Map<number, Root>;
type File = { data: { astro?: { frontmatter?: Record<string, unknown> } } };

function rehypeKeep(sink: Sink) {
  return (tree: Root, file: File): void => {
    const key = Number(file.data.astro?.frontmatter?.["renderKey"]);
    if (!Number.isFinite(key))
      throw new Error("the Markdown render has no key");
    sink.set(key, tree);
  };
}

export function markdownRenderer(links: Omit<RepoLinks, "base">): Render {
  const processors = new Map<string, Promise<MarkdownRenderer>>();
  const sink: Sink = new Map();
  let next = 0;
  return async (markdown, base) => {
    let processor = processors.get(base);
    if (processor === undefined) {
      processor = createMarkdownProcessor({
        syntaxHighlight: false,
        smartypants: false,
        gfm: true,
        remarkRehype: { allowDangerousHtml: false },
        rehypePlugins: [
          [rehypeRepoLinks, { ...links, base }],
          rehypeHighlight,
          [rehypeKeep, sink],
        ],
      });
      processors.set(base, processor);
    }
    const renderKey = next++;
    await (await processor).render(markdown, { frontmatter: { renderKey } });
    const tree = sink.get(renderKey);
    sink.delete(renderKey);
    if (tree === undefined)
      throw new Error("the Markdown processor gave no tree");
    return tree;
  };
}

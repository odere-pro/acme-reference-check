import { createMarkdownProcessor } from "@astrojs/markdown-remark";
import type { Root } from "hast";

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

export function markdownRenderer(): Render {
  const sink: Sink = new Map();
  const processor = createMarkdownProcessor({
    syntaxHighlight: false,
    smartypants: false,
    gfm: true,
    remarkRehype: { allowDangerousHtml: false },
    rehypePlugins: [[rehypeKeep, sink]],
  });
  let next = 0;
  return async (markdown) => {
    const renderKey = next++;
    await (await processor).render(markdown, { frontmatter: { renderKey } });
    const tree = sink.get(renderKey);
    sink.delete(renderKey);
    if (tree === undefined)
      throw new Error("the Markdown processor gave no tree");
    return tree;
  };
}

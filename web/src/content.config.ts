import { defineCollection } from "astro:content";
import { glob } from "astro/loaders";
import { docFrontmatter } from "./features/docs-pages/frontmatter";

export const collections = {
  docs: defineCollection({
    loader: glob({
      pattern: ["**/*.md", "!adr/**", "!plan/**", "!ai-inventory.md"],
      base: "../docs",
    }),
    schema: docFrontmatter,
  }),
  adr: defineCollection({
    loader: glob({ pattern: "**/*.md", base: "../docs/adr" }),
    schema: docFrontmatter,
  }),
};

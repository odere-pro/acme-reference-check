import { describe, expect, it } from "vitest";
import { siteFiles, sitePages } from "./site.ts";

const unused = () => {
  throw new Error("a static page loads no module");
};

describe("site pages", () => {
  it("R-S6 gives each page of the site from its page files, with the paths of each dynamic page", async () => {
    const pages = await sitePages({
      "/src/pages/index.astro": unused,
      "/src/pages/about.md": unused,
      "/src/pages/team/index.astro": unused,
      "/src/pages/_draft.astro": unused,
      "/src/pages/404.astro": unused,
      "/src/pages/500.md": unused,
      "/src/pages/_parts/a.astro": unused,
      "/src/pages/docs/[...slug].astro": async () => ({
        getStaticPaths: async () => [
          { params: { slug: "a/b" } },
          { params: { slug: undefined } },
          { params: { slug: "a/b" } },
        ],
      }),
      "/src/pages/tag/[name].astro": async () => ({
        getStaticPaths: () => [{ params: { name: 7 } }],
      }),
      "/src/pages/none/[id].astro": async () => ({}),
    });
    expect(pages).toEqual([
      "",
      "about/",
      "docs/",
      "docs/a/b/",
      "tag/7/",
      "team/",
    ]);
  });

  it("R-S6 reads the page files of the site that uses the workbench", () => {
    expect(Object.keys(siteFiles)).toContain("/src/pages/index.astro");
    expect(Object.keys(siteFiles)).toContain("/src/pages/docs/[...slug].astro");
    expect(Object.keys(siteFiles).some((file) => file.endsWith(".ts"))).toBe(
      false,
    );
  });

  it("R-S6 fills a dynamic folder and gives one entry for each page", async () => {
    const pages = await sitePages({
      "/src/pages/[lang]/index.astro": async () => ({
        getStaticPaths: () => [
          { params: { lang: "en" } },
          { params: { lang: "sv" } },
        ],
      }),
      "/src/pages/en/index.mdx": unused,
      "/src/pages/legal.html": unused,
    });
    expect(pages).toEqual(["en/", "legal/", "sv/"]);
  });
});

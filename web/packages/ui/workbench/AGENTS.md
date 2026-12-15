---
description: "The design system workbench of odere_ds: the registry of the components and the layouts, and the workbench.json data."
tags: [agents, design]
timestamp: 2026-12-15T13:55:40Z
---

# workbench

**Bottom line:** `odere_ds/workbench` is an Astro integration. It adds the design pages to a site with `injectRoute`. The registry finds the files of each component and each layout with `import.meta.glob`. The workbench holds no copy of a token, a fixture or a prop. `workbench.json` lists the components, the fixtures, the patterns and the pages.

## Why

Architecture decision record (ADR) [0026](../../../../docs/adr/0026-design-system-workbench.md) builds the workbench from the package files only. Then a new component or a new fixture shows on the design pages with no change in the workbench.

## How

| File | What it holds |
|---|---|
| `integration.ts` | The integration. It adds the routes under the base path and gives the options to the pages through the virtual module `virtual:odere_ds/workbench`. `virtual.d.ts` gives the type of this module |
| `registry.ts` | The functions of the registry, with no `import.meta.glob`, so that plain Node and the `ds` command can run them. `collect` makes one entry for each folder under `components/` and `layouts/`, with its `.astro` component, its fixtures, the text of its `X.types.ts` and the text of its `AGENTS.md`. `gaps` lists the folders that miss `Props`, a `default` fixture or a `long` fixture. `workbench` gives the data of `workbench.json`, with the pattern names and the guideline pages that the caller gives. Thus `registry.ts` imports no file with `import.meta.glob` |
| `registry-files.ts` | `registry`: `collect` on the package files that `import.meta.glob` finds |
| `patterns.ts`, `patterns/` | A pattern is one `.astro` file in `patterns/`. It puts components together with their fixtures, for example a filter bar and its table. `patterns` lists them in name order |
| `endpoint.ts` | `data`: the workbench data of the package. `GET`: the `workbench.json` file |
| `Shell.astro` | The HTML document of each design page: the policy of the `csp` option, the theme and `mode-init.js` |
| `mode-init.js` | A blocking script in the head. It sets the stored mode before the first paint, so no colour moves after the load |
| `Nav.astro`, `links.ts` | The left menu of the design pages, with the mode switch. `fromPage` gives a relative link, so the pages work under each base path of a site |
| `component/` | The parts of a component page and a layout page. `read-props.ts` reads the `Props` type from the text of `X.types.ts` with the TypeScript compiler API. It reads only a plain type literal. `props.ts` and `PropsTable.astro` show the name, the type, the optional mark and the value of the `default` fixture of each prop. `states.ts` and `States.astro` show the fixtures in groups: `default`, the variants, then `long`. `behaviours.ts` and `Behaviour.astro` show the behaviour row and the keyboard table. They find each `behaviours/X.ts` path, in quotes and with the `.ts` extension, in the `.astro` files of the folder. The text comes from the table of `behaviours/AGENTS.md`, and the keys come from the `keyboard` export of the behaviour. `site-uses.ts` and `SiteUse.astro` list the files of the site that import the component from `odere_ds` |
| `foundations/` | The foundation pages. `colour.astro` shows each colour token of the core set and of each mode set as a swatch, and the contrast pairs of each mode with PASS or FAIL at 4.5:1. `colour.ts` reads the tokens with `flatten` of `tokens/build.ts` and checks the pairs with `contrast` and `PAIRS` of `tokens/contrast.ts`. `swatches.ts` serves `swatches.css` with one class for each swatch. `pages.ts` lists the foundation pages for the menu and `workbench.json`. `foundation.astro` makes the pages `type`, `space`, `radius`, `screens`, `modes` and `print`. `scales.ts` reads their rows from the core set, the themes from `$themes` and the screen sets with `screenQueries` of `tokens/build.ts`. `scales-css.ts` serves `scales.css`. `Sample.astro` shows the same text and components in one theme |
| `guidelines/` | The guideline pages, the site page and the changes page. `pages.ts` reads each Markdown file of `docs/` (not `AGENTS.md`) and `CHANGELOG.md` at build time, and lists the pages for the menu and `workbench.json`. `guide.astro` and `changes.astro` render the Markdown with its `Content` component. `site.ts` finds the pages of the site from its page files, and `site.astro` links each page. `links.ts` points a link to `x.md` in a guideline at the page of `x`, and makes a link to another package file plain text |
| `pages/` | The route files: `index.astro`, `entry.astro` (a component or a layout), `fixture.astro` (one fixture alone) and `pattern.astro` |

- **Use on the site:** `importsOf(path, text, name)` in `component/site-uses.ts` reads the imports of one file with the TypeScript compiler API. It reads only the frontmatter of an `.astro` file, and gives the local name and the line of each named value import from `odere_ds`. `siteUses(files, names)` is a pure function on top of it, and `ds usage` uses `importsOf` too. `readSite(srcDir)` reads the `.astro`, `.ts` and `.tsx` files under `srcDir`, with no test file. The integration gives `srcDir` of the Astro configuration to the pages. A page shows the paths only, with no content of a file.
- **Options:** `base` is the base path (default `design`). `pages: false` adds no page. `panel` turns the theme panel on or off (card W27 adds the panel). `csp` is the Content Security Policy (CSP) of the `meta` element of each page.
- **No icon:** a design page has no icon link. The site gives its own icon at its root.
- **Component page:** it shows the props, the behaviour, the keyboard and the use on the site. Then it shows each fixture of a component in its state group. Each fixture has a link to its isolated page. A layout page links to its fixture pages only, because a layout makes a full page.
- **Isolated page:** a fixture page shows only the component in a `main` element, with no menu. A layout shows alone, with no `main` element around it. It has no `h1`. The browser gate `web/e2e/workbench.test.ts` runs the axe rules of the Web Content Accessibility Guidelines (WCAG) 2.2, level double A (AA). It does not run the best-practice rules. Thus a page with no `h1` or no `main` passes.
- **Pack check:** `make web-pack-check` adds the integration to `web/pack-fixture/` and builds `/design/` from the packed file.
- **Pages:** each path in `workbench.json` is relative to the base path of the workbench. `""` is the index, `components/<name>/` is a component page, and `components/<name>/<fixture>/` is the isolated page of a fixture. A layout uses `layouts/`. A pattern page is `patterns/<name>/`. The name of a component or a layout is in kebab case, for example `components/data-table/`. A fixture page keeps the key of the fixture, for example `components/button/chipOn/`.
- **Component file:** only `X/X.astro` is the component of the folder `X`. Another `.astro` file in the folder is a part of it.
- **Props reader:** the reader runs in the build of the site, so `typescript` is a dependency of the package. A test fails when the reader finds no property for a folder that has `Props`. A test also fails when a fixture gives a prop that the reader did not find. Write `Props` as a plain type literal, not as an interface or an intersection.
- **Completeness:** the registry test fails when `gaps(registry)` is not empty. Each new folder needs a `Props` type, a `default` fixture and a `long` fixture. The `long` fixture has long text and many items, so the page shows the overflow and the wrap.
- **Foundation page:** its path is `foundations/<name>/`, for example `foundations/colour/`. `foundations/pages.ts` lists each foundation page.
- **Theme class:** `scales.css` gives one class for each theme of `$themes`, for example `.theme-light`. The class sets the colour variables of the sets of that theme, so the components in it show that theme. The modes page shows dark and light side by side. The print page shows the print theme.
- **No style attribute:** the CSP has `style-src 'self'`, so a page sets no `style` attribute. A colour from the tokens comes from a class of a generated style sheet, for example `swatches.css`. A page adds its style sheet with the `head` slot of `Shell.astro`.
- **Guideline page:** its path is `guidelines/<file name>/`, for example `guidelines/text-style/`. Its menu label is the `h1` of the file, and its `description` is the `meta` description of the page. A new file in `docs/` gives a new page with no change in the workbench.
- **Guideline links:** the integration adds the plugin of `links.ts` to the Markdown processor of the site, Sätteri, the default of Astro. The plugin changes only the files in `docs/`. A link to a guideline goes to its page. A link to another file of the package, for example the `AGENTS.md` of `tokens/`, becomes plain text, because the site does not serve that file. Another processor keeps the links as they are.
- **Site page:** `site/` links each page of the site. `site.ts` reads the page files `src/pages/**/*.{astro,md,mdx,html}` of the site, and calls `getStaticPaths` of each dynamic page for its paths. It skips each file or folder that starts with `_`, the `404` and `500` pages, the endpoints and the design pages. A page that uses `paginate` gives no path. A guideline link has the form `x.md` or `./x.md`, with a name in lower case.
- **Changes page:** `changes/` shows `CHANGELOG.md` of the package.
- **Tests:** each test title starts with `R-S6`.

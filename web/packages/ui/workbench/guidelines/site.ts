type Params = Record<string, string | number | undefined>;

type PageModule = {
  getStaticPaths?: (
    options: object,
  ) => { params: Params }[] | Promise<{ params: Params }[]>;
};

export type SiteFiles = Record<string, () => Promise<unknown>>;

export const siteFiles: SiteFiles = import.meta.glob(
  "/src/pages/**/*.{astro,md,mdx,html}",
);

const ERRORS = new Set(["404", "500"]);

const routeOf = (file: string) =>
  file
    .replace(/^\/src\/pages\//, "")
    .replace(/\.[a-z]+$/, "")
    .replace(/(^|\/)index$/, "");

const fill = (route: string, params: Params) =>
  route.replace(/\[(?:\.\.\.)?(\w+)\]/g, (_, key: string) =>
    String(params[key] ?? ""),
  );

const asPage = (path: string) =>
  path
    .split("/")
    .filter(Boolean)
    .map((part) => `${part}/`)
    .join("");

const pathsOf = async (file: string, load: () => Promise<unknown>) => {
  const route = routeOf(file);
  if (!route.includes("[")) return [route];
  const { getStaticPaths } = (await load()) as PageModule;
  const entries = (await getStaticPaths?.({ paginate: () => [] })) ?? [];
  return entries.map(({ params }) => fill(route, params));
};

export const sitePages = async (files: SiteFiles) => {
  const shown = Object.entries(files).filter(
    ([file]) =>
      !ERRORS.has(routeOf(file)) &&
      !routeOf(file)
        .split("/")
        .some((part) => part.startsWith("_")),
  );
  const found = await Promise.all(
    shown.map(([file, load]) => pathsOf(file, load)),
  );
  return [...new Set(found.flat().map(asPage))].sort();
};

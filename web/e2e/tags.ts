import { pages } from "./pages";

export const slug = (path: string): string =>
  path.split("/").filter(Boolean).join("-") || "home";

export const tagsFor = (...paths: string[]): string[] => {
  const unknown = paths.filter((path) => !pages.includes(path));
  if (unknown.length > 0) throw new Error(`not built: ${unknown.join(", ")}`);
  return [...new Set(paths.map((path) => `@page:${slug(path)}`))];
};

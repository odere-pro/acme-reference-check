export type Pattern = { name: string; component: unknown };

export const named = (files: Record<string, unknown>): Pattern[] =>
  Object.entries(files)
    .map(([path, component]) => ({
      name: path.replace(/^.*\/|\.astro$/g, ""),
      component,
    }))
    .sort((a, b) => a.name.localeCompare(b.name));

export const patterns = named(
  import.meta.glob("./patterns/*.astro", { eager: true, import: "default" }),
);

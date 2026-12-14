import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { DIST, pages } from "./pages";

type Component = { name: string; fixtures: { page: string }[] };

const UI = join(import.meta.dirname, "..", "packages", "ui");

const folders = new Set(
  ["components", "layouts"].flatMap((dir) =>
    readdirSync(join(UI, dir), { withFileTypes: true })
      .filter((entry) => entry.isDirectory())
      .map((entry) => entry.name),
  ),
);

const catalogue = (
  JSON.parse(readFileSync(join(DIST, "design", "workbench.json"), "utf8")) as {
    components: Component[];
  }
).components.map((component) => ({
  name: component.name,
  base: `design/${(component.fixtures[0]?.page ?? "").split("/").slice(0, 2).join("/")}/`,
}));

export const slug = (path: string): string =>
  path.split("/").filter(Boolean).join("-") || "home";

export const dsTag = (name: string): string => {
  if (!folders.has(name)) throw new Error(`no odere_ds folder ${name}`);
  return `@ds:${name}`;
};

export const tagsFor = (...paths: string[]): string[] => {
  const unknown = paths.filter((path) => !pages.includes(path));
  if (unknown.length > 0) throw new Error(`not built: ${unknown.join(", ")}`);
  return [
    ...new Set(
      paths.flatMap((path) => [
        `@page:${slug(path)}`,
        ...catalogue
          .filter((component) => path.startsWith(component.base))
          .map((component) => dsTag(component.name)),
      ]),
    ),
  ];
};

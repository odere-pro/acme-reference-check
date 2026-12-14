export type Key = { key: string; does: string };

export type Use = { name: string; does: string; keys: Key[] };

const IMPORT = /["'][^"'\n]*\/behaviours\/([a-z-]+)\.ts["']/g;

const ROW = /^\|\s*`([a-z-]+)\.ts`\s*\|\s*([^|]*?)\s*\|/gm;

export const behavioursOf = (source: string) =>
  [
    ...new Set([...source.matchAll(IMPORT)].map((found) => found[1] ?? "")),
  ].sort();

export const aboutOf = (agents: string): Record<string, string> =>
  Object.fromEntries(
    [...agents.matchAll(ROW)].map((found) => [
      found[1],
      (found[2] ?? "").replaceAll("`", ""),
    ]),
  );

export const usesOf = (
  source: string,
  about: Record<string, string>,
  keyboards: Record<string, Key[] | undefined>,
): Use[] =>
  behavioursOf(source).map((name) => ({
    name,
    does: about[name] ?? "",
    keys: keyboards[name] ?? [],
  }));

const fileName = (path: string) => path.split("/").at(-1) ?? "";

const sources: Record<string, string> = {};
for (const [path, text] of Object.entries(
  import.meta.glob<string>(
    ["../../components/*/*.astro", "../../layouts/*/*.astro"],
    { eager: true, query: "?raw", import: "default" },
  ),
)) {
  const folder = path.split("/").at(-2) ?? "";
  sources[folder] = `${sources[folder] ?? ""}\n${text}`;
}

const keyboards = Object.fromEntries(
  Object.entries(
    import.meta.glob<{ keyboard?: Key[] }>(
      ["../../behaviours/*.ts", "!../../behaviours/*.test.ts"],
      { eager: true },
    ),
  ).map(([path, module]) => [
    fileName(path).replace(/\.ts$/, ""),
    module.keyboard,
  ]),
);

const about = aboutOf(
  Object.values(
    import.meta.glob<string>("../../behaviours/AGENTS.md", {
      eager: true,
      query: "?raw",
      import: "default",
    }),
  ).join("\n"),
);

export const behaviours = (folder: string) =>
  usesOf(sources[folder] ?? "", about, keyboards);

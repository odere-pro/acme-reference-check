import { existsSync, readdirSync, readFileSync } from "node:fs";
import { basename, join, relative } from "node:path";
import ts from "typescript";

export const SITE_FILE = /\.(astro|ts|tsx)$/;

export type Import = { local: string; line: number };

export function importsOf(path: string, text: string, name: string): Import[] {
  const astro = path.endsWith(".astro");
  const code = astro
    ? (/^---\r?\n([\s\S]*?)\r?\n---/.exec(text)?.[1] ?? "")
    : text;
  const kind = path.endsWith(".tsx") ? ts.ScriptKind.TSX : ts.ScriptKind.TS;
  const file = ts.createSourceFile(
    path,
    code,
    ts.ScriptTarget.Latest,
    true,
    kind,
  );
  return file.statements
    .filter(ts.isImportDeclaration)
    .filter(
      (node) =>
        !node.importClause?.isTypeOnly &&
        ts.isStringLiteral(node.moduleSpecifier) &&
        node.moduleSpecifier.text === "odere_ds",
    )
    .flatMap((node) => {
      const bindings = node.importClause?.namedBindings;
      return bindings && ts.isNamedImports(bindings)
        ? [...bindings.elements]
        : [];
    })
    .filter(
      (item) =>
        !item.isTypeOnly && (item.propertyName ?? item.name).text === name,
    )
    .map((item) => ({
      local: item.name.text,
      line:
        file.getLineAndCharacterOfPosition(item.getStart(file)).line +
        (astro ? 2 : 1),
    }));
}

export const siteUses = (
  files: Record<string, string>,
  names: string[],
): Record<string, string[]> =>
  Object.fromEntries(
    names.map((name) => [
      name,
      Object.keys(files)
        .sort()
        .filter((path) => importsOf(path, files[path] ?? "", name).length > 0),
    ]),
  );

export const readSite = (srcDir: string): Record<string, string> => {
  if (!existsSync(srcDir)) return {};
  const root = join(srcDir, "..");
  return Object.fromEntries(
    readdirSync(srcDir, { recursive: true, encoding: "utf8" })
      .filter((path) => SITE_FILE.test(path))
      .filter((path) => !basename(path).includes(".test."))
      .map((path) => join(srcDir, path))
      .map((path) => [relative(root, path), readFileSync(path, "utf8")]),
  );
};

import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join, relative } from "node:path";
import ts from "typescript";
import { readProps } from "../workbench/component/read-props.ts";
import { importsOf, SITE_FILE } from "../workbench/component/site-uses.ts";
import {
  collect,
  pageOf,
  workbench,
  type RegistryEntry,
  type Sources,
} from "../workbench/registry.ts";
import { check } from "./check.ts";
import { diff } from "./diff.ts";
import { fixture } from "./fixture.ts";
import type { Build } from "./serve.ts";
import { shot, type Browse } from "./shot.ts";
import { token } from "./token.ts";

export interface Paths {
  pkg: string;
  site: string;
  typecheck?: Build;
  browse?: Browse;
}

export interface Result {
  code: number;
  out: string;
  err: string;
}

const GROUPS = ["components", "layouts"];
const USE =
  "ds list | show <Name> | usage <Name> | token get <path> | token set <path> <value> | fixture add <Name> <fixture>, with --json | shot <page> | diff <a.png> <b.png> | check [page...]";

export const bad = (err: string): Result => ({
  code: 2,
  out: "",
  err: `ds: ${err}\n`,
});

export const read = (path: string): string => readFileSync(path, "utf8");

const folders = (dir: string): string[] =>
  existsSync(dir)
    ? readdirSync(dir, { withFileTypes: true })
        .filter((entry) => entry.isDirectory())
        .map((entry) => entry.name)
    : [];

export function fixturesObject(file: ts.SourceFile) {
  const found = file.statements
    .filter(ts.isVariableStatement)
    .flatMap((statement) => [...statement.declarationList.declarations])
    .find(
      (item) => ts.isIdentifier(item.name) && item.name.text === "fixtures",
    );
  let value = found?.initializer;
  while (
    value &&
    (ts.isSatisfiesExpression(value) ||
      ts.isAsExpression(value) ||
      ts.isParenthesizedExpression(value))
  ) {
    value = value.expression;
  }
  return value && ts.isObjectLiteralExpression(value) ? value : undefined;
}

export function keyName(name: ts.PropertyName | undefined): string | undefined {
  if (name && (ts.isIdentifier(name) || ts.isStringLiteral(name))) {
    return name.text;
  }
  return name &&
    ts.isComputedPropertyName(name) &&
    ts.isStringLiteralLike(name.expression)
    ? name.expression.text
    : undefined;
}

export function fixtureNames(text: string): string[] {
  const file = ts.createSourceFile("f.ts", text, ts.ScriptTarget.Latest);
  const value = fixturesObject(file);
  if (!value) return [];
  return value.properties.flatMap((property) => {
    const name = keyName(property.name);
    return name === undefined ? [] : [name];
  });
}

export function sources(pkg: string): Sources {
  const found: Sources = { components: {}, fixtures: {}, types: {}, docs: {} };
  for (const group of GROUPS) {
    for (const name of folders(join(pkg, group))) {
      const dir = join(pkg, group, name);
      for (const file of readdirSync(dir)) {
        const key = `../${group}/${name}/${file}`;
        const text = () => read(join(dir, file));
        if (file.endsWith(".astro")) found.components[key] = file;
        if (file.endsWith(".types.ts")) found.types[key] = text();
        if (file === "AGENTS.md") found.docs[key] = text();
        if (file.endsWith(".fixtures.ts")) {
          const names = fixtureNames(text()).map((fixture) => [fixture, {}]);
          found.fixtures[key] = { fixtures: Object.fromEntries(names) };
        }
      }
    }
  }
  return found;
}

export function patternNames(pkg: string): string[] {
  const dir = join(pkg, "workbench", "patterns");
  if (!existsSync(dir)) return [];
  return readdirSync(dir)
    .filter((file) => file.endsWith(".astro"))
    .map((file) => file.slice(0, -".astro".length))
    .sort((a, b) => a.localeCompare(b));
}

export function guidelinePages(pkg: string): string[] {
  const dir = join(pkg, "docs");
  const files = existsSync(dir) ? readdirSync(dir) : [];
  const guides = files
    .filter((file) => file.endsWith(".md") && file !== "AGENTS.md")
    .sort((a, b) => a.localeCompare(b))
    .map((file) => `guidelines/${file.slice(0, -".md".length)}/`);
  return [...guides, "site/", "changes/"];
}

function siteFiles(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return siteFiles(path);
    return SITE_FILE.test(entry.name) ? [path] : [];
  });
}

const escape = (text: string): string =>
  text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

function uses(site: string, name: string) {
  return siteFiles(site).flatMap((path) => {
    const text = read(path);
    const found = importsOf(path, text, name);
    const tags = found.map(
      (item) => new RegExp(`<${escape(item.local)}(\\s|/|>|$)`),
    );
    const lines = new Set(found.map((item) => item.line));
    text.split("\n").forEach((line, index) => {
      if (tags.some((tag) => tag.test(line))) lines.add(index + 1);
    });
    return [...lines]
      .sort((a, b) => a - b)
      .map((line) => ({ file: relative(site, path), line }));
  });
}

interface Output {
  data: unknown;
  text: string;
}

function show(entry: RegistryEntry): Output {
  const summary = /\*\*Bottom line:\*\*\s*(.+)/.exec(entry.agents ?? "");
  const data = {
    name: entry.name,
    kind: entry.kind,
    page: pageOf(entry),
    folder: `${entry.kind}s/${entry.name}`,
    fixtures: Object.keys(entry.fixtures),
    props: readProps(entry.types ?? ""),
    summary: summary?.[1]?.trim() ?? "",
  };
  const props = data.props.map(
    (prop) => `${prop.name}${prop.optional ? "?" : ""}: ${prop.type}`,
  );
  const text = [
    `${data.kind} ${data.name} ${data.page}`,
    `folder: ${data.folder}`,
    `summary: ${data.summary}`,
    `fixtures: ${data.fixtures.join(", ")}`,
    `props: ${props.join("; ")}`,
    "",
  ].join("\n");
  return { data, text };
}

function usage(entry: RegistryEntry, site: string): Output {
  const found = uses(site, entry.name);
  const text = found.map((use) => `${use.file}:${use.line}\n`).join("");
  return { data: { name: entry.name, uses: found }, text };
}

function list(entries: RegistryEntry[], pkg: string): Output {
  const all = workbench(entries, patternNames(pkg), guidelinePages(pkg));
  const components = all.components.map(({ name, kind, page }) => ({
    name,
    kind,
    page,
  }));
  const text = [
    ...components.map((item) => `${item.kind} ${item.name} ${item.page}`),
    ...all.patterns.map((item) => `pattern ${item.name} ${item.page}`),
    "",
  ].join("\n");
  return {
    data: { components, patterns: all.patterns, pages: all.pages },
    text,
  };
}

function failed(error: unknown): Result {
  const code = (error as { code?: unknown } | null)?.code;
  const name = typeof code === "string" ? code : "error";
  return { code: 1, out: "", err: `ds: failed ${name}\n` };
}

export async function run(args: string[], paths: Paths): Promise<Result> {
  try {
    return await dispatch(args, paths);
  } catch (error) {
    return failed(error);
  }
}

async function dispatch(args: string[], paths: Paths): Promise<Result> {
  const json = args.includes("--json");
  const [command = "", name, ...rest] = args.filter((arg) => arg !== "--json");
  if (command === "token") return token([name ?? "", ...rest], paths, json);
  if (command === "fixture") return fixture([name ?? "", ...rest], paths, json);
  if (command === "shot" && paths.browse)
    return shot(args.slice(1), paths.browse);
  if (command === "diff") return diff(args.slice(1));
  if (command === "check" && paths.browse)
    return check(args.slice(1), paths.browse);
  const named = command === "show" || command === "usage";
  const fits = command === "list" ? name === undefined : named && !!name;
  if (!fits || rest.length) return { code: 2, out: "", err: `ds: ${USE}\n` };
  const entries = collect(sources(paths.pkg));
  const entry = entries.find((item) => item.name === name);
  if (named && !entry) {
    return { code: 2, out: "", err: `ds: no component ${name}\n` };
  }
  if (command === "usage" && !existsSync(paths.site)) {
    return { code: 2, out: "", err: `ds: no site folder ${paths.site}\n` };
  }
  const output = !entry
    ? list(entries, paths.pkg)
    : command === "show"
      ? show(entry)
      : usage(entry, paths.site);
  const out = json ? `${JSON.stringify(output.data)}\n` : output.text;
  return { code: 0, out, err: "" };
}

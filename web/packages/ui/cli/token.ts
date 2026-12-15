import { existsSync } from "node:fs";
import { join } from "node:path";
import type { Tree } from "../tokens/build.ts";
import { checkTokens, writeFormatted } from "./save.ts";
import { bad, read, type Paths, type Result } from "./ds.ts";

interface Token {
  $type?: string;
  $value: unknown;
}

export const TOKEN_USE = "ds token get <path> | ds token set <path> <value>";

const line = (json: boolean, data: object, text: string): string =>
  json ? `${JSON.stringify(data)}\n` : `${text}\n`;

function readTree(file: string): Tree | undefined {
  try {
    return JSON.parse(read(file)) as Tree;
  } catch {
    return undefined;
  }
}

function find(tree: Tree, path: string): Token | undefined {
  const keys = path.split(".");
  if (keys.some((key) => !key || key.startsWith("$"))) return undefined;
  const node = keys.reduce<unknown>(
    (here, key) =>
      typeof here === "object" && here !== null && Object.hasOwn(here, key)
        ? (here as Tree)[key]
        : undefined,
    tree,
  );
  return typeof node === "object" && node !== null && "$value" in node
    ? (node as Token)
    : undefined;
}

const REFERENCE = /^\{[A-Za-z0-9.-]+\}$/;
const kind = (value: unknown): string =>
  Array.isArray(value) ? "array" : value === null ? "null" : typeof value;
const safe = (value: unknown): boolean =>
  typeof value !== "string" || REFERENCE.test(value) || !/[;{}<>]/.test(value);

function parseValue(old: unknown, text: string): unknown {
  let value: unknown = text;
  try {
    if (typeof old !== "string") value = JSON.parse(text);
  } catch {
    return undefined;
  }
  const items = Array.isArray(value) ? value : [value];
  const fits = kind(value) === kind(old) && items.every(safe);
  return fits && (!Array.isArray(value) || value.length) ? value : undefined;
}

async function set(
  tree: Tree,
  node: Token,
  [path, value]: [string, string],
  paths: Paths,
  json: boolean,
): Promise<Result> {
  if (!existsSync(paths.site)) return bad(`no site folder ${paths.site}`);
  node.$value = parseValue(node.$value, value);
  const failed =
    node.$value !== undefined && checkTokens(tree, [paths.pkg, paths.site]);
  if (failed === false || failed?.[0] === 400)
    return bad(`bad value for ${path}`);
  if (failed) {
    const { result, count } = failed[1];
    const err = `ds: check ${result}${count === undefined ? "" : ` ${count}`}\n`;
    return json
      ? { code: 1, out: line(true, failed[1], ""), err: "" }
      : { code: 1, out: "", err };
  }
  const file = join(paths.pkg, "tokens", "tokens.json");
  await writeFormatted(file, JSON.stringify(tree, null, 2), "json");
  return {
    code: 0,
    out: line(json, { result: "saved", path }, `saved ${path}`),
    err: "",
  };
}

export async function token(
  args: string[],
  paths: Paths,
  json: boolean,
): Promise<Result> {
  const [action, path, value, ...rest] = args;
  const set1 = action === "set" && value !== undefined;
  const fits = set1 || (action === "get" && value === undefined);
  if (!path || rest.length || !fits) return bad(TOKEN_USE);
  const tree = readTree(join(paths.pkg, "tokens", "tokens.json"));
  if (!tree) return bad("cannot read tokens/tokens.json");
  const node = find(tree, path);
  if (!node) return bad(`no token ${path}`);
  if (set1) return set(tree, node, [path, value], paths, json);
  const shown =
    typeof node.$value === "string" ? node.$value : JSON.stringify(node.$value);
  const data = { path, type: node.$type ?? "", value: node.$value };
  return {
    code: 0,
    out: line(json, data, `${path} ${data.type} ${shown}`),
    err: "",
  };
}

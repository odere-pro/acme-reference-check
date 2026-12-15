import { existsSync } from "node:fs";
import { join } from "node:path";
import ts from "typescript";
import { collect, pageOf } from "../workbench/registry.ts";
import { writeAtomic, writeFormatted } from "./save.ts";
import {
  bad,
  fixturesObject,
  keyName,
  read,
  sources,
  type Paths,
  type Result,
} from "./ds.ts";
import type { Build, BuildResult } from "./serve.ts";

export const FIXTURE_USE = "ds fixture add <Name> <fixture>";
const NAME = /^[a-z][a-z0-9]*(-[a-z0-9]+)*$/;

function insert(text: string, fixture: string): string | undefined {
  const file = ts.createSourceFile("f.ts", text, ts.ScriptTarget.Latest, true);
  const object = fixturesObject(file);
  const base = object?.properties.find(
    (item) => ts.isPropertyAssignment(item) && keyName(item.name) === "default",
  );
  if (!object || !base || !ts.isPropertyAssignment(base)) return undefined;
  const comma = object.properties.hasTrailingComma ? "" : ",";
  const close = object.getEnd() - 1;
  const entry = `${comma}${JSON.stringify(fixture)}: ${base.initializer.getText(file)},\n`;
  return text.slice(0, close) + entry + text.slice(close);
}

async function guarded(
  file: string,
  old: string,
  typecheck: Build,
): Promise<BuildResult> {
  const restore = () => writeAtomic(file, old);
  const stop = (signal: NodeJS.Signals) => {
    restore();
    process.kill(process.pid, signal);
  };
  process.once("SIGINT", stop);
  process.once("SIGTERM", stop);
  let kept = false;
  try {
    const checked = await typecheck();
    kept = checked.ok;
    return checked;
  } finally {
    if (!kept) restore();
    process.off("SIGINT", stop);
    process.off("SIGTERM", stop);
  }
}

export async function fixture(
  args: string[],
  paths: Paths,
  json: boolean,
): Promise<Result> {
  const [action, name, key, ...rest] = args;
  if (action !== "add" || !name || !key || rest.length) return bad(FIXTURE_USE);
  if (!NAME.test(key)) return bad(`bad fixture name ${key}`);
  if (!paths.typecheck) return bad("no typecheck");
  const entry = collect(sources(paths.pkg)).find((item) => item.name === name);
  if (!entry) return bad(`no component ${name}`);
  if (Object.hasOwn(entry.fixtures, key)) return bad(`fixture ${key} exists`);
  const file = join(paths.pkg, `${entry.kind}s`, name, `${name}.fixtures.ts`);
  const old = existsSync(file) ? read(file) : "";
  const next = insert(old, key);
  if (next === undefined) return bad(`no default fixture in ${name}`);
  await writeFormatted(file, next, "typescript");
  const checked = await guarded(file, old, paths.typecheck);
  if (!checked.ok) {
    const failed = { result: "typecheck", code: checked.code };
    return json
      ? { code: 1, out: `${JSON.stringify(failed)}\n`, err: "" }
      : { code: 1, out: "", err: `ds: check typecheck ${checked.code}\n` };
  }
  const page = `${pageOf(entry)}${key}/`;
  const stem = `e2e/aria/design-${page.slice(0, -1).replaceAll("/", "-")}`;
  const aria = [`${stem}-dark.yml`, `${stem}-light.yml`];
  const data = { result: "added", name, fixture: key, page, aria };
  const out = json
    ? `${JSON.stringify(data)}\n`
    : `added ${name} ${key} ${page}\n${aria.map((a) => `aria ${a}\n`).join("")}`;
  return { code: 0, out, err: "" };
}

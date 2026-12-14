import { randomUUID } from "node:crypto";
import { renameSync, rmSync, writeFileSync } from "node:fs";
import type { IncomingMessage, ServerResponse } from "node:http";
import { join } from "node:path";
import { format, resolveConfig } from "prettier";
import { buildCss, type Tree } from "../tokens/build.ts";
import { contrastFailures } from "../tokens/contrast.ts";
import { definedNames, lintFiles } from "../tokens/lint.ts";
import type { Route } from "./serve.ts";

export interface SaveOptions {
  pkg: string;
  lintDirs?: string[];
  limit?: number;
}

type Answer = [number, Record<string, string | number>];

function reply(res: ServerResponse, [status, body]: Answer): void {
  res.writeHead(status, { "Content-Type": "application/json" });
  res.end(JSON.stringify(body));
}

function sameOrigin(req: IncomingMessage): boolean {
  const own = `127.0.0.1:${req.socket.localPort}`;
  return req.headers.host === own && req.headers.origin === `http://${own}`;
}

function readBody(
  req: IncomingMessage,
  limit: number,
): Promise<string | undefined> {
  return new Promise((resolve, reject) => {
    const parts: Buffer[] = [];
    let size = 0;
    req.on("data", (part: Buffer) => {
      size += part.length;
      if (size > limit) {
        req.removeAllListeners("data");
        resolve(undefined);
      } else parts.push(part);
    });
    req.on("end", () => resolve(Buffer.concat(parts).toString("utf8")));
    req.on("error", reject);
  });
}

function parse(text: string): Tree | undefined {
  try {
    const value: unknown = JSON.parse(text);
    const object = typeof value === "object" && value !== null;
    return object && !Array.isArray(value) ? (value as Tree) : undefined;
  } catch {
    return undefined;
  }
}

export function checkTokens(tree: Tree, dirs: string[]): Answer | undefined {
  try {
    buildCss(tree);
  } catch {
    return [422, { result: "build" }];
  }
  try {
    const defined = definedNames(tree);
    const unknown = dirs.flatMap((dir) => lintFiles(dir, defined));
    if (unknown.length) return [422, { result: "lint", count: unknown.length }];
    const low = contrastFailures(tree);
    if (low.length) return [422, { result: "contrast", count: low.length }];
    return undefined;
  } catch {
    return [400, { result: "body" }];
  }
}

export function writeAtomic(file: string, text: string): void {
  const temp = `${file}.${randomUUID()}.tmp`;
  try {
    writeFileSync(temp, text, { flag: "wx" });
    renameSync(temp, file);
  } catch (error) {
    rmSync(temp, { force: true });
    throw error;
  }
}

export async function writeFormatted(
  file: string,
  text: string,
  parser: string,
): Promise<void> {
  const config = (await resolveConfig(file)) ?? {};
  writeAtomic(file, await format(text, { ...config, parser }));
}

export function saveTokens(options: SaveOptions): Route {
  const file = join(options.pkg, "tokens", "tokens.json");
  const dirs = [options.pkg, ...(options.lintDirs ?? [])];
  return async (req, res, context) => {
    if (!sameOrigin(req)) return reply(res, [403, { result: "origin" }]);
    const type = (req.headers["content-type"] ?? "").split(";")[0]?.trim();
    if (type !== "application/json") {
      return reply(res, [415, { result: "type" }]);
    }
    const limit = options.limit ?? 262144;
    const length = Number(req.headers["content-length"] ?? 0);
    const text = length > limit ? undefined : await readBody(req, limit);
    if (text === undefined) {
      res.setHeader("Connection", "close");
      return reply(res, [413, { result: "size" }]);
    }
    const tree = parse(text);
    if (!tree) return reply(res, [400, { result: "body" }]);
    const failed = checkTokens(tree, dirs);
    if (failed) return reply(res, failed);
    await writeFormatted(file, JSON.stringify(tree, null, 2), "json");
    context.changed();
    reply(res, [200, { result: "saved" }]);
  };
}

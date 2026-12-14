import { spawn, type StdioOptions } from "node:child_process";
import { createReadStream, existsSync, statSync, watch } from "node:fs";
import {
  createServer,
  type IncomingMessage,
  type ServerResponse,
} from "node:http";
import type { AddressInfo } from "node:net";
import { extname, join, resolve, sep } from "node:path";

export type BuildResult =
  { ok: true; ms: number } | { ok: false; code: number; ms: number };
export type Build = () => Promise<BuildResult>;
export type Watch = (
  dir: string,
  onChange: (file: string) => void,
) => { close(): void };
export interface RouteContext {
  changed(): void;
}
export type Route = (
  req: IncomingMessage,
  res: ServerResponse,
  context: RouteContext,
) => void | Promise<void>;

export interface ServeOptions {
  root: string;
  base: string;
  build: Build;
  watchDirs: string[];
  watch?: Watch;
  debounceMs?: number;
  port?: number;
  routes?: Record<string, Route>;
}

export interface Served {
  url: string;
  first: BuildResult;
  close(): Promise<void>;
}

const HOST = "127.0.0.1";
const EVENTS = "/__ds/events";
const SKIP = new Set(["node_modules", "dist", ".astro", "coverage"]);
const BUILT = join("tokens", "tokens.css");
const TYPES: Record<string, string> = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".mjs": "application/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".csv": "text/csv; charset=utf-8",
  ".xml": "application/xml",
  ".svg": "image/svg+xml",
  ".ico": "image/x-icon",
  ".png": "image/png",
  ".webp": "image/webp",
  ".woff2": "font/woff2",
  ".zip": "application/zip",
};

export function commandBuild(
  command: string,
  args: string[],
  cwd: string,
  now: () => number = performance.now.bind(performance),
  stdio: StdioOptions = "inherit",
): Build {
  return () =>
    new Promise((done) => {
      const start = now();
      const child = spawn(command, args, { cwd, stdio });
      const finish = (code: number) => {
        const ms = Math.round(now() - start);
        done(code === 0 ? { ok: true, ms } : { ok: false, code, ms });
      };
      child.on("error", () => finish(127));
      child.on("close", (code) => finish(code ?? 1));
    });
}

export const fsWatch: Watch = (dir, onChange) =>
  watch(dir, { recursive: true }, (_event, file) => {
    const parts = file?.split(sep) ?? [];
    if (file && !file.endsWith(BUILT) && !parts.some((p) => SKIP.has(p))) {
      onChange(file);
    }
  });

function eventText(result: BuildResult): string {
  const data = result.ok
    ? { status: "ok", ms: result.ms }
    : { status: "failed", code: result.code, ms: result.ms };
  return `event: build\ndata: ${JSON.stringify(data)}\n\n`;
}

function answer(
  res: ServerResponse,
  status: number,
  headers: Record<string, string> = {},
): void {
  res.writeHead(status, headers);
  res.end();
}

function guard(
  res: ServerResponse,
  status: number,
  work: () => void | Promise<void>,
): Promise<void> {
  return Promise.resolve()
    .then(work)
    .catch(() => {
      if (res.headersSent) res.destroy();
      else answer(res, status);
    });
}

function sendFile(
  req: IncomingMessage,
  res: ServerResponse,
  file: string,
  status: number,
): void {
  const info = statSync(file);
  const tag = `"${info.mtimeMs.toString(16)}-${info.size.toString(16)}"`;
  const headers = {
    "Content-Type": TYPES[extname(file)] ?? "application/octet-stream",
    "Cache-Control": "max-age=600",
    "Access-Control-Allow-Origin": "*",
    "Last-Modified": info.mtime.toUTCString(),
    ETag: tag,
  };
  if (status === 200 && req.headers["if-none-match"] === tag) {
    return answer(res, 304, headers);
  }
  res.writeHead(status, { ...headers, "Content-Length": info.size });
  if (req.method === "HEAD") return void res.end();
  createReadStream(file)
    .on("error", () => res.destroy())
    .pipe(res);
}

function staticFiles(
  root: string,
  base: string,
): (req: IncomingMessage, res: ServerResponse) => void {
  const top = resolve(root);
  const missing = (req: IncomingMessage, res: ServerResponse) => {
    const page = join(top, "404.html");
    if (existsSync(page)) return sendFile(req, res, page, 404);
    answer(res, 404);
  };
  return (req, res) => {
    const path = new URL(req.url ?? "/", `http://${HOST}`).pathname;
    if (`${path}/` === base) return answer(res, 301, { Location: base });
    if (!path.startsWith(base)) return missing(req, res);
    let rest: string;
    try {
      rest = decodeURIComponent(path.slice(base.length));
    } catch {
      return answer(res, 400);
    }
    const file = resolve(top, rest);
    if (file !== top && !file.startsWith(top + sep)) return missing(req, res);
    if (!existsSync(file)) return missing(req, res);
    if (statSync(file).isDirectory()) {
      if (!path.endsWith("/")) {
        return answer(res, 301, { Location: `${path}/` });
      }
      const index = join(file, "index.html");
      return existsSync(index)
        ? sendFile(req, res, index, 200)
        : missing(req, res);
    }
    sendFile(req, res, file, 200);
  };
}

export async function serve(options: ServeOptions): Promise<Served> {
  const clients = new Set<ServerResponse>();
  const files = staticFiles(options.root, options.base);
  let building: Promise<void> | undefined;
  let again = false;
  let timer: NodeJS.Timeout | undefined;
  const build = () =>
    options.build().catch((): BuildResult => ({ ok: false, code: 1, ms: 0 }));

  const rebuild = async (): Promise<void> => {
    if (building) {
      again = true;
      return building;
    }
    building = (async () => {
      do {
        again = false;
        const text = eventText(await build());
        clients.forEach((client) => client.write(text));
      } while (again);
    })();
    await building;
    building = undefined;
  };

  const schedule = () => {
    clearTimeout(timer);
    timer = setTimeout(() => void rebuild(), options.debounceMs ?? 300);
  };

  const routes: Record<string, Route> = {
    [`GET ${EVENTS}`]: (req, res) => {
      res.writeHead(200, {
        "Content-Type": "text/event-stream",
        "Cache-Control": "no-cache",
      });
      res.write(": open\n\n");
      clients.add(res);
      req.on("close", () => clients.delete(res));
    },
    ...options.routes,
  };

  const server = createServer((req, res) => {
    const path = new URL(req.url ?? "/", `http://${HOST}`).pathname;
    const route = routes[`${req.method} ${path}`];
    if (route)
      return void guard(res, 500, () => route(req, res, { changed: schedule }));
    if (req.method !== "GET" && req.method !== "HEAD") {
      return answer(res, 405, { Allow: "GET, HEAD" });
    }
    if (path.startsWith("/__ds/")) return answer(res, 404);
    void guard(res, 503, () => files(req, res));
  });

  const first = await build();
  await new Promise<void>((done) =>
    server.listen(options.port ?? 4322, HOST, done),
  );
  const watchers = options.watchDirs.map((dir) =>
    (options.watch ?? fsWatch)(dir, schedule),
  );
  const { port } = server.address() as AddressInfo;

  return {
    url: `http://${HOST}:${port}${options.base}`,
    first,
    close: async () => {
      clearTimeout(timer);
      watchers.forEach((watcher) => watcher.close());
      clients.forEach((client) => client.end());
      await building;
      server.closeAllConnections();
      await new Promise<void>((done) => server.close(() => done()));
    },
  };
}

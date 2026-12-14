import type { Tree } from "../../tokens/build.ts";
import type { Mode } from "./data.ts";

export const EVENTS = "/__ds/events";
export const SAVE = "/__ds/tokens";
export const FILE = "tokens.json";

const COLOUR = "--ui-color-";
const BAD = /[;{}<>]/;

type Node = { [key: string]: unknown };

export type Source = {
  addEventListener: (
    type: string,
    listener: (event: Event & { data?: string }) => void,
  ) => void;
  close: () => void;
};

export type SaveEnv = {
  events: (url: string) => Source;
  post: (url: string, body: string) => Promise<Response>;
  download: (name: string, text: string) => void;
  reload: () => void;
};

function find(node: Node, name: string, path: string[]): Node | undefined {
  for (const [key, child] of Object.entries(node)) {
    if (key.startsWith("$") || typeof child !== "object" || child === null)
      continue;
    const here = [...path, key];
    const found =
      "$value" in child
        ? `--ui-${here.join("-")}` === name
          ? (child as Node)
          : undefined
        : find(child as Node, name, here);
    if (found) return found;
  }
  return undefined;
}

export function applyChanges(
  tokens: Tree,
  changes: Map<string, string>,
  mode: Mode,
): Tree | undefined {
  const tree = structuredClone(tokens);
  for (const [name, value] of changes) {
    const set = name.startsWith(COLOUR) ? `mode-${mode}` : "core";
    const token = find((tree[set] ?? {}) as Node, name, []);
    if (!token || BAD.test(value)) return undefined;
    token.$value = value;
  }
  return tree;
}

async function result(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { result?: unknown };
    return typeof body.result === "string" ? body.result : "body";
  } catch {
    return "body";
  }
}

function built(data: string | undefined): boolean {
  try {
    return (JSON.parse(data ?? "") as { status?: unknown }).status === "ok";
  } catch {
    return false;
  }
}

export function saveTree(tree: Tree, env: SaveEnv): Promise<string> {
  const text = `${JSON.stringify(tree, null, 2)}\n`;
  const source = env.events(EVENTS);
  let opened = false;
  let saved = false;
  return new Promise((done) => {
    const end = (status: string): void => {
      source.close();
      done(status);
    };
    source.addEventListener("error", () => {
      if (saved) return end("Saved, no build event");
      if (opened) return;
      env.download(FILE, text);
      end(`Downloaded ${FILE}`);
    });
    source.addEventListener("open", () => {
      if (opened) return;
      opened = true;
      env.post(SAVE, text).then(
        async (response) => {
          if (response.ok) saved = true;
          else end(`Save failed: ${await result(response)}`);
        },
        () => end("Save failed: network"),
      );
    });
    source.addEventListener("build", (event) => {
      if (!saved) return;
      const ok = built(event.data);
      if (ok) env.reload();
      end(ok ? "Saved" : "Build failed");
    });
  });
}

export function download(doc: Document, name: string, text: string): void {
  const url = URL.createObjectURL(
    new Blob([text], { type: "application/json" }),
  );
  const link = doc.createElement("a");
  link.href = url;
  link.download = name;
  link.hidden = true;
  doc.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 0);
}

export const browserEnv = (doc: Document): SaveEnv => ({
  events: (url) => new EventSource(url),
  post: (url, body) =>
    fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body,
    }),
  download: (name, text) => download(doc, name, text),
  reload: () => doc.defaultView?.location.reload(),
});

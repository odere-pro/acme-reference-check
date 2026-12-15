import { afterEach, describe, expect, it, vi } from "vitest";
import type { Tree } from "../../tokens/build.ts";
import tokens from "../../tokens/tokens.json";
import {
  applyChanges,
  browserEnv,
  download,
  EVENTS,
  SAVE,
  saveTree,
  type SaveEnv,
} from "./save.ts";

type Listener = (event: Event & { data?: string }) => void;

const tree: Tree = {
  core: {
    space: { 1: { $type: "dimension", $value: "8px" } },
    radius: { sm: { $type: "dimension", $value: "2px" } },
  },
  "mode-dark": { color: { bg: { $type: "color", $value: "#121212" } } },
  "mode-light": { color: { bg: { $type: "color", $value: "#fff" } } },
};

function fake(answer: () => Promise<Response>) {
  const listeners = new Map<string, Listener>();
  const calls = {
    urls: [] as string[],
    posts: [] as string[],
    files: [] as string[],
    reloads: 0,
    closed: 0,
  };
  const env: SaveEnv = {
    events: (url) => {
      calls.urls.push(url);
      return {
        addEventListener: (type, listener) =>
          void listeners.set(type, listener),
        close: () => void calls.closed++,
      };
    },
    post: (url, body) => {
      calls.posts.push(`${url} ${body}`);
      return answer();
    },
    download: (name, text) => void calls.files.push(`${name} ${text}`),
    reload: () => void calls.reloads++,
  };
  const fire = (type: string, data = "") =>
    listeners.get(type)?.(Object.assign(new Event(type), { data }));
  return { env, calls, fire };
}

const tick = () => new Promise((done) => setTimeout(done, 0));

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("theme panel save", () => {
  it("R-S6 puts each change in the token of the mode or of the core set and keeps the source", () => {
    const changes = new Map([
      ["--ui-color-bg", "#000000"],
      ["--ui-space-1", "10px"],
      ["--ui-radius-sm", "4px"],
    ]);
    const light = applyChanges(tree, changes, "light") as Tree;
    expect(light["mode-light"]).toEqual({
      color: { bg: { $type: "color", $value: "#000000" } },
    });
    expect(light["mode-dark"]).toEqual(tree["mode-dark"]);
    expect(light.core).toEqual({
      space: { 1: { $type: "dimension", $value: "10px" } },
      radius: { sm: { $type: "dimension", $value: "4px" } },
    });
    expect((tree.core as Tree).space).toEqual({
      1: { $type: "dimension", $value: "8px" },
    });
  });

  it("R-S6 finds the token of each panel field in tokens.json", () => {
    const changes = new Map([
      ["--ui-color-on-bar", "#000000"],
      ["--ui-space-3", "30px"],
      ["--ui-radius-pill", "9px"],
    ]);
    expect(applyChanges(tokens as Tree, changes, "dark")).toBeDefined();
  });

  it("R-S6 refuses an unknown name and a value with a CSS or HTML sign", () => {
    for (const value of ["1px;", "{x}", "a}", "<b>"])
      expect(
        applyChanges(tree, new Map([["--ui-space-1", value]]), "dark"),
      ).toBeUndefined();
    expect(
      applyChanges(tree, new Map([["--ui-space-9", "1px"]]), "dark"),
    ).toBeUndefined();
    expect(
      applyChanges({}, new Map([["--ui-color-bg", "#000"]]), "dark"),
    ).toBeUndefined();
  });

  it("R-S6 gives the file as a download when no ds serve event stream opens", async () => {
    const { env, calls, fire } = fake(async () => new Response("{}"));
    const shown = saveTree(tree, env);
    fire("error");
    expect(await shown).toBe("Downloaded tokens.json");
    expect(calls.urls).toEqual([EVENTS]);
    expect(calls.posts).toEqual([]);
    expect(calls.files).toEqual([
      `tokens.json ${JSON.stringify(tree, null, 2)}\n`,
    ]);
    expect(calls.closed).toBe(1);
  });

  it("R-S6 posts to ds serve and loads the page again on the next good build event", async () => {
    const { env, calls, fire } = fake(
      async () => new Response('{"result":"saved"}'),
    );
    const shown = saveTree(tree, env);
    fire("open");
    fire("build", '{"status":"ok","ms":1}');
    await tick();
    fire("open");
    expect(calls.reloads).toBe(0);
    fire("build", '{"status":"ok","ms":2}');
    expect(await shown).toBe("Saved");
    expect(calls.posts).toEqual([`${SAVE} ${JSON.stringify(tree, null, 2)}\n`]);
    expect(calls.files).toEqual([]);
    expect(calls.reloads).toBe(1);
  });

  it("R-S6 stops the wait when the event stream drops after a saved answer", async () => {
    const { env, calls, fire } = fake(async () => new Response("{}"));
    const shown = saveTree(tree, env);
    fire("open");
    await tick();
    fire("error");
    expect(await shown).toBe("Saved, no build event");
    expect(calls.reloads).toBe(0);
    expect(calls.closed).toBe(1);
  });

  it("R-S6 does not load the page again when the build fails", async () => {
    for (const data of ['{"status":"failed","code":1,"ms":1}', "x"]) {
      const { env, calls, fire } = fake(async () => new Response("{}"));
      const shown = saveTree(tree, env);
      fire("open");
      await tick();
      fire("build", data);
      expect(await shown).toBe("Build failed");
      expect(calls.reloads).toBe(0);
    }
  });

  it("R-S6 shows the result code of a refused save and of a network error", async () => {
    const answers: [() => Promise<Response>, string][] = [
      [
        async () =>
          new Response('{"result":"contrast","count":2}', { status: 422 }),
        "Save failed: contrast",
      ],
      [async () => new Response("x", { status: 500 }), "Save failed: body"],
      [async () => new Response("{}", { status: 403 }), "Save failed: body"],
      [async () => Promise.reject(new Error("x")), "Save failed: network"],
    ];
    for (const [answer, text] of answers) {
      const { env, calls, fire } = fake(answer);
      const shown = saveTree(tree, env);
      fire("open");
      expect(await shown).toBe(text);
      expect(calls.reloads).toBe(0);
      expect(calls.closed).toBe(1);
    }
  });

  it("R-S6 downloads a JSON blob through a link and removes the link", () => {
    const create = vi.fn(() => "blob:x");
    vi.stubGlobal(
      "URL",
      class extends URL {
        static override createObjectURL = create;
        static override revokeObjectURL = vi.fn();
      },
    );
    const clicks: string[] = [];
    const click = vi
      .spyOn(HTMLAnchorElement.prototype, "click")
      .mockImplementation(function (this: HTMLAnchorElement) {
        clicks.push(`${this.download} ${this.getAttribute("href")}`);
      });
    download(document, "tokens.json", "{}");
    expect(clicks).toEqual(["tokens.json blob:x"]);
    expect((create.mock.calls[0] as unknown as [Blob])[0].type).toBe(
      "application/json",
    );
    expect(document.querySelector("a[download]")).toBeNull();
    click.mockRestore();
  });

  it("R-S6 posts the set as JSON to the same origin in the browser", async () => {
    const fetch = vi.fn(async () => new Response("{}"));
    vi.stubGlobal("fetch", fetch);
    await browserEnv(document).post(SAVE, "{}");
    expect(fetch).toHaveBeenCalledWith(SAVE, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: "{}",
    });
  });
});

import { afterEach, beforeEach, describe, expect, it } from "vitest";
import {
  bindAll,
  bindModeSwitch,
  browserEnv,
  currentMode,
  isShortcut,
  keyboard,
  nextMode,
  SHORTCUT,
  type ModeEnv,
} from "./mode.ts";

type Listener = () => void;

const bound: (() => void)[] = [];
const bind = (node: HTMLElement, env: ModeEnv) =>
  bound[bound.push(bindModeSwitch([node], env)) - 1] as () => void;

function fakeEnv(prefersLight = false) {
  const listeners = new Set<Listener>();
  const saved: string[] = [];
  const env: ModeEnv = {
    root: document.documentElement,
    doc: document,
    query: {
      matches: prefersLight,
      addEventListener: (_: string, fn: Listener) => listeners.add(fn),
      removeEventListener: (_: string, fn: Listener) => listeners.delete(fn),
    } as unknown as ModeEnv["query"],
    storage: { setItem: (_: string, value: string) => saved.push(value) },
  };
  return { env, listeners, saved };
}

function button(): HTMLButtonElement {
  const node = document.createElement("button");
  node.dataset.uiMode = "";
  node.dataset.dark = "Dark";
  node.dataset.light = "Light";
  node.dataset.toDark = "To dark";
  node.dataset.toLight = "To light";
  document.body.append(node);
  return node;
}

const press = (
  key: string,
  init: KeyboardEventInit = {},
  target: EventTarget = document.body,
) =>
  target.dispatchEvent(
    new KeyboardEvent("keydown", { key, bubbles: true, ...init }),
  );

describe("mode", () => {
  beforeEach(() => {
    delete document.documentElement.dataset.theme;
    document.body.replaceChildren();
  });

  afterEach(() => bound.splice(0).forEach((unbind) => unbind()));

  it("R-S6 takes the stored mode first and the system mode next", () => {
    const root = document.documentElement;
    expect(currentMode(root, true)).toBe("light");
    expect(currentMode(root, false)).toBe("dark");
    root.dataset.theme = "dark";
    expect(currentMode(root, true)).toBe("dark");
    expect([nextMode("dark"), nextMode("light")]).toEqual(["light", "dark"]);
  });

  it("R-S6 takes the key only without a modifier and outside a field", () => {
    const input = document.createElement("input");
    document.body.append(input);
    const event = (
      init: KeyboardEventInit,
      target: EventTarget = document.body,
    ) => {
      const e = new KeyboardEvent("keydown", init);
      Object.defineProperty(e, "target", { value: target });
      return e;
    };
    expect(isShortcut(event({ key: "T" }), "t")).toBe(true);
    expect(isShortcut(event({ key: "t", metaKey: true }), "t")).toBe(false);
    expect(isShortcut(event({ key: "t" }, input), "t")).toBe(false);
    expect(isShortcut(event({ key: "x" }), "t")).toBe(false);
  });

  it("R-S6 switches the mode on a click and on the key, and stores the choice", () => {
    const { env, saved } = fakeEnv();
    const node = button();
    bind(node, env);
    expect(node.textContent).toBe("Dark");
    expect(node.getAttribute("aria-label")).toBe("Dark: To light");
    node.click();
    expect(env.root.dataset.theme).toBe("light");
    expect(node.textContent).toBe("Light");
    press("t");
    expect(env.root.dataset.theme).toBe("dark");
    expect(saved).toEqual(["light", "dark"]);
  });

  it("R-S6 paints again when the system mode changes and stops after unbind", () => {
    const { env, listeners } = fakeEnv(true);
    const node = button();
    const unbind = bind(node, env);
    expect(node.textContent).toBe("Light");
    expect(listeners.size).toBe(1);
    env.query = { ...env.query, matches: false };
    listeners.forEach((fn) => fn());
    expect(node.textContent).toBe("Dark");
    unbind();
    expect(listeners.size).toBe(0);
    press("t");
    expect(env.root.dataset.theme).toBeUndefined();
  });

  it("R-S6 keeps working when the storage refuses the write", () => {
    const { env } = fakeEnv();
    env.storage = {
      setItem: () => {
        throw new Error("full");
      },
    };
    const node = button();
    bind(node, env);
    node.click();
    expect(env.root.dataset.theme).toBe("light");
  });

  it("R-S6 binds each switch of the page with one key listener", () => {
    const { env } = fakeEnv();
    const nodes = [button(), button()];
    bound.push(bindAll(document, env));
    expect(nodes.map((n) => n.textContent)).toEqual(["Dark", "Dark"]);
    nodes[0]?.click();
    expect(env.root.dataset.theme).toBe("light");
    expect(nodes.map((n) => n.textContent)).toEqual(["Light", "Light"]);
    press("t");
    expect(env.root.dataset.theme).toBe("dark");
    expect(nodes.map((n) => n.textContent)).toEqual(["Dark", "Dark"]);
  });

  it("R-S6 reads the system mode and the storage of the window", () => {
    const env = browserEnv(window);
    expect(env.root).toBe(document.documentElement);
    expect(typeof env.query.matches).toBe("boolean");
    expect(env.storage).toBe(window.localStorage);
  });

  it("R-S6 lists the default shortcut in its keyboard data, and the key switches the mode", () => {
    expect(keyboard.map((entry) => entry.key)).toEqual(["Enter, Space", "T"]);
    const { env } = fakeEnv();
    bind(button(), env);
    press(SHORTCUT);
    expect(document.documentElement.dataset.theme).toBe("light");
  });

  it("R-S6 switches the mode on the key of the shortcut prop and not on the default key", () => {
    const { env } = fakeEnv();
    const node = button();
    node.dataset.shortcut = "k";
    bind(node, env);
    press("t");
    expect(document.documentElement.dataset.theme).toBeUndefined();
    press("k");
    expect(document.documentElement.dataset.theme).toBe("light");
  });
});

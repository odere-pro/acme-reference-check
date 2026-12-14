export type Mode = "dark" | "light";

export const MODE_KEY = "theme";

export const SHORTCUT = "t";

export const keyboard = [
  { key: "Enter, Space", does: "Switches the mode on the focused button" },
  {
    key: SHORTCUT.toUpperCase(),
    does: "Switches the mode from anywhere on the page. The shortcut prop can set another key",
  },
];

export type ModeEnv = {
  root: HTMLElement;
  doc: Document;
  query: Pick<
    MediaQueryList,
    "matches" | "addEventListener" | "removeEventListener"
  >;
  storage: Pick<Storage, "setItem"> | undefined;
};

const FIELDS = "input, textarea, select, [contenteditable]";

export const nextMode = (mode: Mode): Mode =>
  mode === "dark" ? "light" : "dark";

export function currentMode(root: HTMLElement, prefersLight: boolean): Mode {
  const stored = root.dataset.theme;
  if (stored === "dark" || stored === "light") return stored;
  return prefersLight ? "light" : "dark";
}

export function isShortcut(event: KeyboardEvent, key: string): boolean {
  if (event.altKey || event.ctrlKey || event.metaKey) return false;
  const target = event.target;
  if (target instanceof Element && target.closest(FIELDS)) return false;
  return event.key.toLowerCase() === key.toLowerCase();
}

function store(env: ModeEnv, mode: Mode): void {
  try {
    env.storage?.setItem(MODE_KEY, mode);
  } catch {
    return;
  }
}

export function bindModeSwitch(
  buttons: readonly HTMLElement[],
  env: ModeEnv,
): () => void {
  const shortcut = buttons[0]?.dataset.shortcut ?? SHORTCUT;
  const mode = (): Mode => currentMode(env.root, env.query.matches);
  const paint = (): void => {
    const dark = mode() === "dark";
    buttons.forEach((button) => {
      const data = button.dataset;
      const shown = (dark ? data.dark : data.light) ?? "";
      button.textContent = shown;
      button.setAttribute(
        "aria-label",
        `${shown}: ${(dark ? data.toLight : data.toDark) ?? ""}`,
      );
    });
  };
  const toggle = (): void => {
    const next = nextMode(mode());
    env.root.dataset.theme = next;
    store(env, next);
    paint();
  };
  const onKey = (event: KeyboardEvent): void => {
    if (isShortcut(event, shortcut)) toggle();
  };
  buttons.forEach((button) => button.addEventListener("click", toggle));
  env.doc.addEventListener("keydown", onKey);
  env.query.addEventListener("change", paint);
  paint();
  return () => {
    buttons.forEach((button) => button.removeEventListener("click", toggle));
    env.doc.removeEventListener("keydown", onKey);
    env.query.removeEventListener("change", paint);
  };
}

function safeStorage(win: Window): Storage | undefined {
  try {
    return win.localStorage;
  } catch {
    return undefined;
  }
}

export const browserEnv = (win: Window): ModeEnv => ({
  root: win.document.documentElement,
  doc: win.document,
  query: win.matchMedia("(prefers-color-scheme: light)"),
  storage: safeStorage(win),
});

export const bindAll = (doc: Document, env: ModeEnv): (() => void) =>
  bindModeSwitch([...doc.querySelectorAll<HTMLElement>("[data-ui-mode]")], env);

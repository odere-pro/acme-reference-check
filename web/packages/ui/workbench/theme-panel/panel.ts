import { currentMode } from "../../behaviours/mode.ts";
import { AA, contrast, long, PAIRS } from "../../tokens/contrast.ts";
import type { Mode, PanelData } from "./data.ts";
import { applyChanges, browserEnv, saveTree, type SaveEnv } from "./save.ts";
import "./panel.css";

export type Check = { pair: string; ratio: number; pass: boolean };

export type Panel = {
  changes: Map<string, string>;
  close: () => void;
};

const COLOUR = "--ui-color-";

export const checks = (colours: Record<string, string>, key: string): Check[] =>
  PAIRS.filter((pair) => pair.includes(key)).map(([text, ground]) => {
    const ratio = contrast(colours[text] ?? "", colours[ground] ?? "");
    return { pair: `${text} on ${ground}`, ratio, pass: ratio >= AA };
  });

const shown = (check: Check): string => {
  const ratio = Number.isFinite(check.ratio)
    ? `${check.ratio.toFixed(2)}:1`
    : "n/a";
  return `${check.pair}: ${ratio} ${check.pass ? "PASS" : "FAIL"}`;
};

function element<K extends keyof HTMLElementTagNameMap>(
  doc: Document,
  tag: K,
  text?: string,
): HTMLElementTagNameMap[K] {
  const node = doc.createElement(tag);
  if (text !== undefined) node.textContent = text;
  return node;
}

function group(
  doc: Document,
  title: string,
  values: Record<string, string>,
  type: string,
): HTMLFieldSetElement {
  const set = element(doc, "fieldset");
  set.append(element(doc, "legend", title));
  for (const [name, value] of Object.entries(values)) {
    const label = element(doc, "label", name);
    const field = element(doc, "input");
    field.id = `ui-theme-panel${name}`;
    field.name = name;
    field.type = type;
    field.value = type === "color" ? long(value).toLowerCase() : value;
    label.htmlFor = field.id;
    set.append(label, field);
  }
  return set;
}

export function mount(
  doc: Document,
  data: PanelData,
  mode: Mode,
  onClose: () => void,
  env: SaveEnv = browserEnv(doc),
): Panel {
  const root = doc.documentElement;
  const colours = { ...data.modes[mode] };
  const changes = new Map<string, string>();
  const panel = element(doc, "div");
  panel.className = "ui-theme-panel";
  panel.setAttribute("role", "dialog");
  panel.setAttribute("aria-label", "Theme panel");
  const close = element(doc, "button", "Close");
  close.type = "button";
  const status = element(doc, "div");
  status.setAttribute("role", "status");
  const list = element(doc, "ul");
  const note = element(doc, "p");
  status.append(list, note);
  const save = element(doc, "button", "Save tokens");
  save.type = "button";
  const coloured = Object.fromEntries(
    Object.entries(colours).map(([key, value]) => [`${COLOUR}${key}`, value]),
  );
  panel.append(
    element(doc, "h2", `Theme: ${mode}`),
    close,
    group(doc, "Colour", coloured, "color"),
    group(doc, "Space", data.space, "text"),
    group(doc, "Radius", data.radius, "text"),
    save,
    status,
  );
  const onSave = (): void => {
    const tree = changes.size
      ? applyChanges(data.tokens, changes, mode)
      : undefined;
    if (!tree) {
      note.textContent = changes.size ? "Save refused: value" : "No change";
      return;
    }
    save.disabled = true;
    note.textContent = "Saving";
    void saveTree(tree, env).then((text) => {
      note.textContent = text;
      save.disabled = false;
    });
  };
  const onInput = (event: Event): void => {
    const field = event.target as HTMLInputElement;
    root.style.setProperty(field.name, field.value);
    changes.set(field.name, field.value);
    const key = field.name.startsWith(COLOUR)
      ? field.name.slice(COLOUR.length)
      : "";
    if (key) colours[key] = field.value;
    list.replaceChildren(
      ...(key ? checks(colours, key) : []).map((check) =>
        element(doc, "li", shown(check)),
      ),
    );
  };
  const before = doc.activeElement as HTMLElement | null;
  const watcher = new MutationObserver(() => {
    for (const name of changes.keys())
      if (name.startsWith(COLOUR)) root.style.removeProperty(name);
    hide();
  });
  let open = true;
  const hide = (): void => {
    if (!open) return;
    open = false;
    watcher.disconnect();
    panel.remove();
    before?.focus?.();
    onClose();
  };
  panel.addEventListener("input", onInput);
  panel.addEventListener("keydown", (event) => {
    if (event.key === "Escape") hide();
  });
  close.addEventListener("click", hide);
  save.addEventListener("click", onSave);
  doc.body.append(panel);
  watcher.observe(root, { attributeFilter: ["data-theme"] });
  panel.querySelector("input")?.focus();
  return { changes, close: hide };
}

export async function openPanel(
  doc: Document,
  url: string,
  onClose: () => void,
): Promise<Panel> {
  const response = await fetch(url);
  if (!response.ok) throw new Error("theme panel data");
  const data = (await response.json()) as PanelData;
  const light =
    doc.defaultView?.matchMedia?.("(prefers-color-scheme: light)").matches ??
    false;
  return mount(doc, data, currentMode(doc.documentElement, light), onClose);
}

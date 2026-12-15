import { isShortcut } from "./mode.ts";

export const PANEL_KEY = "d";
export const PANEL_HASH = "#design";

export type PanelHandle = { close: () => void };

export type PanelEnv = {
  doc: Pick<Document, "addEventListener" | "removeEventListener">;
  win: Pick<Window, "addEventListener" | "removeEventListener">;
  location: { hash: string };
  open: (onClose: () => void) => Promise<PanelHandle>;
};

export function bindThemePanel(env: PanelEnv): () => void {
  let shown: Promise<PanelHandle | undefined> | undefined;
  const closed = (): void => {
    shown = undefined;
  };
  const open = (): void => {
    shown ??= env.open(closed).catch(() => {
      closed();
      return undefined;
    });
  };
  const onKey = (event: KeyboardEvent): void => {
    if (!isShortcut(event, PANEL_KEY)) return;
    if (shown) void shown.then((panel) => panel?.close());
    else open();
  };
  const onHash = (): void => {
    if (env.location.hash === PANEL_HASH) open();
  };
  env.doc.addEventListener("keydown", onKey);
  env.win.addEventListener("hashchange", onHash);
  onHash();
  return () => {
    env.doc.removeEventListener("keydown", onKey);
    env.win.removeEventListener("hashchange", onHash);
  };
}

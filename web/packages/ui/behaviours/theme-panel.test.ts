import { afterEach, describe, expect, it } from "vitest";
import { bindThemePanel, type PanelEnv } from "./theme-panel.ts";

const unbinds: (() => void)[] = [];

function fakeEnv(hash = "", fail = false) {
  const calls: string[] = [];
  const env: PanelEnv = {
    doc: document,
    win: window,
    location: { hash },
    open: async (onClose) => {
      calls.push("open");
      if (fail) {
        fail = false;
        throw new Error("load");
      }
      return {
        close: () => {
          calls.push("close");
          onClose();
        },
      };
    },
  };
  unbinds.push(bindThemePanel(env));
  return { env, calls };
}

const press = (
  key: string,
  init: KeyboardEventInit = {},
  target: EventTarget = document,
) =>
  target.dispatchEvent(
    new KeyboardEvent("keydown", { key, bubbles: true, ...init }),
  );
const settle = () => new Promise((done) => setTimeout(done, 0));

afterEach(() => {
  unbinds.splice(0).forEach((unbind) => unbind());
  document.body.replaceChildren();
});

describe("theme panel loader", () => {
  it("R-S6 opens the panel on D and closes it on the next D", async () => {
    const { calls } = fakeEnv();
    press("d");
    press("D");
    await settle();
    expect(calls).toEqual(["open", "close"]);
    press("d");
    await settle();
    expect(calls).toEqual(["open", "close", "open"]);
  });

  it("R-S6 ignores D with Alt, Ctrl or Meta and D inside a field", async () => {
    const { calls } = fakeEnv();
    press("d", { altKey: true });
    press("d", { ctrlKey: true });
    press("d", { metaKey: true });
    const field = document.createElement("input");
    document.body.append(field);
    press("d", {}, field);
    const area = document.createElement("textarea");
    const editable = document.createElement("div");
    editable.setAttribute("contenteditable", "");
    document.body.append(area, editable);
    press("d", {}, area);
    press("d", {}, editable);
    press("x");
    await settle();
    expect(calls).toEqual([]);
  });

  it("R-S6 opens the panel on the #design hash at load and on a hash change", async () => {
    const first = fakeEnv("#design");
    await settle();
    expect(first.calls).toEqual(["open"]);
    const second = fakeEnv();
    second.env.location.hash = "#other";
    window.dispatchEvent(new Event("hashchange"));
    second.env.location.hash = "#design";
    window.dispatchEvent(new Event("hashchange"));
    window.dispatchEvent(new Event("hashchange"));
    await settle();
    expect(second.calls).toEqual(["open"]);
    expect(first.calls).toEqual(["open"]);
  });

  it("R-S6 tries again after a load that failed", async () => {
    const { calls } = fakeEnv("", true);
    press("d");
    await settle();
    press("d");
    await settle();
    expect(calls).toEqual(["open", "open"]);
  });

  it("R-S6 removes its listeners", async () => {
    const { calls } = fakeEnv();
    unbinds.splice(0).forEach((unbind) => unbind());
    press("d");
    window.dispatchEvent(new Event("hashchange"));
    await settle();
    expect(calls).toEqual([]);
  });
});

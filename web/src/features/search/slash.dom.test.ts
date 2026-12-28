import { describe, expect, it } from "vitest";
import { bindSlash } from "./slash";

const press = (target: EventTarget, init: KeyboardEventInit): boolean =>
  target.dispatchEvent(
    new KeyboardEvent("keydown", { bubbles: true, cancelable: true, ...init }),
  );

describe("slash key", () => {
  it("R-S4 opens the search on the slash key, but not in a field, in a dialog or with a modifier key", () => {
    document.body.replaceChildren();
    const field = document.createElement("input");
    const text = document.createElement("p");
    document.body.append(field, text);
    let opened = 0;
    bindSlash(document, () => opened++);
    expect(press(text, { key: "/" })).toBe(false);
    expect(opened).toBe(1);
    press(text, { key: "k" });
    press(field, { key: "/" });
    press(text, { key: "/", ctrlKey: true });
    press(text, { key: "/", metaKey: true });
    expect(opened).toBe(1);
    const dialog = document.createElement("dialog");
    dialog.setAttribute("open", "");
    document.body.append(dialog);
    press(text, { key: "/" });
    expect(opened).toBe(1);
    dialog.remove();
    press(document.body, { key: "/" });
    expect(opened).toBe(2);
  });
});

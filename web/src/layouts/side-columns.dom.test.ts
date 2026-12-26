import { beforeEach, describe, expect, it, vi } from "vitest";
import {
  bindSideColumns,
  closedKey,
  dragValue,
  keyValue,
  nextPreset,
  shareKey,
  type Side,
} from "./side-columns";

const root = document.documentElement;

const part = (name: string, side: Side): HTMLElement => {
  const found = document.querySelector<HTMLElement>(
    `[data-column-${name}="${side}"]`,
  );
  if (!found) throw new Error(`no ${name} of the ${side} column`);
  return found;
};

const press = (side: Side, key: string): void => {
  part("handle", side).dispatchEvent(new KeyboardEvent("keydown", { key }));
};

function page(sides: Side[]): void {
  const frame = document.createElement("div");
  frame.className = "ui-frame";
  for (const side of sides) {
    const toggle = document.createElement("button");
    toggle.dataset["columnToggle"] = side;
    const handle = document.createElement("div");
    handle.dataset["columnHandle"] = side;
    const column = document.createElement("aside");
    column.dataset["slot"] = side;
    frame.append(column);
    document.body.append(toggle, handle);
  }
  document.body.append(frame);
}

beforeEach(() => {
  vi.restoreAllMocks();
  document.body.replaceChildren();
  localStorage.clear();
  root.removeAttribute("style");
  for (const side of ["left", "right"]) {
    root.removeAttribute(`data-${side}-closed`);
    root.style.setProperty(`--site-${side}-share`, "0.5");
  }
});

describe("the side columns", () => {
  it("R-S6 the arrow keys move the edge in the direction of the arrow", () => {
    expect(keyValue("left", "ArrowRight", 50)).toBe(55);
    expect(keyValue("left", "ArrowLeft", 50)).toBe(45);
    expect(keyValue("right", "ArrowRight", 50)).toBe(45);
    expect(keyValue("right", "ArrowLeft", 50)).toBe(55);
    expect(keyValue("left", "ArrowRight", 98)).toBe(100);
    expect(keyValue("left", "Home", 50)).toBe(0);
    expect(keyValue("left", "End", 50)).toBe(100);
    expect(keyValue("left", "a", 50)).toBeUndefined();
  });

  it("R-S6 a drag changes the width by its part of the range", () => {
    expect(dragValue("left", 50, 20, 200)).toBe(45);
    expect(dragValue("right", 50, 45, 200)).toBe(20);
    expect(dragValue("left", 999, 20, 200)).toBe(100);
    expect(dragValue("left", 50, 20, 0)).toBe(20);
  });

  it("R-S6 a click on the edge gives the next width, then the first one", () => {
    expect([0, 35, 50, 100].map(nextPreset)).toEqual([50, 50, 100, 0]);
  });

  it("R-S6 a key changes the width and saves it", () => {
    page(["left", "right"]);
    bindSideColumns(window);
    expect(part("handle", "left").getAttribute("aria-valuenow")).toBe("50");
    press("left", "ArrowRight");
    press("right", "Home");
    press("right", "a");
    expect(part("handle", "left").getAttribute("aria-valuenow")).toBe("55");
    expect(root.style.getPropertyValue("--site-left-share")).toBe("0.55");
    expect(localStorage.getItem(shareKey("left"))).toBe("55");
    expect(localStorage.getItem(shareKey("right"))).toBe("0");
  });

  it("R-S6 the button closes and opens its column and saves the state", () => {
    page(["left", "right"]);
    bindSideColumns(window);
    const toggle = part("toggle", "right");
    expect(toggle.getAttribute("aria-expanded")).toBe("true");
    toggle.click();
    expect(root.hasAttribute("data-right-closed")).toBe(true);
    expect(root.hasAttribute("data-left-closed")).toBe(false);
    expect(toggle.getAttribute("aria-expanded")).toBe("false");
    expect(localStorage.getItem(closedKey("right"))).toBe("true");
    toggle.click();
    expect(root.hasAttribute("data-right-closed")).toBe(false);
    expect(localStorage.getItem(closedKey("right"))).toBe("false");
  });

  it("R-S6 a page with one column works, also when the storage fails", () => {
    page(["left"]);
    vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {
      throw new Error("blocked");
    });
    bindSideColumns(window);
    part("toggle", "left").click();
    expect(root.hasAttribute("data-left-closed")).toBe(true);
  });
});

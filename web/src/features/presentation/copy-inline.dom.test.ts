import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { bindInlineCopy } from "./copy-inline";

function page(): {
  doc: Document;
  button: HTMLElement;
  other: HTMLElement;
  live: HTMLElement;
} {
  const doc = document.implementation.createHTMLDocument("");
  const button = doc.createElement("button");
  button.setAttribute("data-copy-inline", "");
  const code = doc.createElement("code");
  code.textContent = " make eval ";
  button.append(code);
  const other = doc.createElement("button");
  const live = doc.createElement("span");
  live.dataset["done"] = "Copied";
  doc.body.append(button, other, live);
  return { doc, button, other, live };
}

describe("copy of a command in a sentence", () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  it("R-S4 copies the command, says so and goes back after 2 s", async () => {
    const { doc, button, other, live } = page();
    const copied: string[] = [];
    const clipboard = {
      writeText: (text: string) => {
        copied.push(text);
        return Promise.resolve();
      },
    };
    bindInlineCopy(doc, clipboard, live);
    other.click();
    expect(copied).toEqual([]);
    button.querySelector("code")?.click();
    await Promise.resolve();
    expect(copied).toEqual(["make eval"]);
    expect(button.dataset["state"]).toBe("done");
    expect(live.textContent).toBe("Copied make eval");
    vi.advanceTimersByTime(2000);
    expect(button.dataset["state"]).toBeUndefined();
    expect(live.textContent).toBe("");
  });

  it("R-S4 does nothing when the browser has no clipboard or refuses the copy", async () => {
    const { doc, button, live } = page();
    bindInlineCopy(doc, undefined, live);
    button.click();
    expect(button.dataset["state"]).toBeUndefined();
    const second = page();
    bindInlineCopy(
      second.doc,
      { writeText: () => Promise.reject(new Error("no")) },
      null,
    );
    second.button.click();
    await Promise.resolve();
    await Promise.resolve();
    expect(second.button.dataset["state"]).toBeUndefined();
  });
});

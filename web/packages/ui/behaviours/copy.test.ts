import { afterEach, describe, expect, it, vi } from "vitest";
import { bindCopy } from "./copy.ts";

function setup() {
  document.body.replaceChildren();
  const wrap = document.createElement("div");
  const pre = document.createElement("pre");
  pre.textContent = "  make check  ";
  const button = document.createElement("button");
  button.dataset.label = "Copy";
  button.dataset.done = "Copied";
  button.dataset.failed = "Select the text";
  button.textContent = "Copy";
  wrap.append(pre, button);
  document.body.append(wrap);
  return { pre, button };
}

const flush = async () => {
  for (let i = 0; i < 10; i += 1) await Promise.resolve();
};

describe("copy", () => {
  afterEach(() => vi.useRealTimers());

  it("R-S6 copies the trimmed text and says so, then shows the label again", async () => {
    const { pre, button } = setup();
    const written: string[] = [];
    bindCopy(
      button,
      pre,
      { writeText: async (text) => void written.push(text) },
      5,
    );
    button.click();
    await flush();
    expect(written).toEqual(["make check"]);
    expect(button.textContent).toBe("Copied");
    await new Promise((resolve) => setTimeout(resolve, 10));
    expect(button.textContent).toBe("Copy");
  });

  it("R-S6 asks the reader to select the text when the copy fails", async () => {
    const { pre, button } = setup();
    bindCopy(
      button,
      pre,
      { writeText: () => Promise.reject(new Error("denied")) },
      5,
    );
    button.click();
    await flush();
    expect(button.textContent).toBe("Select the text");
  });

  it("R-S6 shows the failed text without a clipboard or when the write throws", async () => {
    const { pre, button } = setup();
    bindCopy(button, pre, undefined, 5);
    button.click();
    await flush();
    expect(button.textContent).toBe("Select the text");
    const other = setup();
    bindCopy(
      other.button,
      other.pre,
      {
        writeText: () => {
          throw new Error("not secure");
        },
      },
      5,
    );
    other.button.click();
    await flush();
    expect(other.button.textContent).toBe("Select the text");
  });

  it("R-S6 writes empty text when the button has no texts", async () => {
    document.body.replaceChildren();
    const pre = document.createElement("pre");
    const button = document.createElement("button");
    document.body.append(pre, button);
    bindCopy(button, pre, { writeText: async () => undefined }, 5);
    button.click();
    await flush();
    expect(button.textContent).toBe("");
  });
});

import { describe, expect, it } from "vitest";
import { bindDock } from "./dock";

const root = document.documentElement;

describe("place of the search", () => {
  it("R-S4 moves the search to the bar while the left column is hidden, and back", async () => {
    const [home, spare, search] = [1, 2, 3].map(() =>
      document.createElement("div"),
    );
    if (!home || !spare || !search) throw new Error("no box");
    home.append(search);
    document.body.replaceChildren(home, spare);
    let visible = true;
    home.checkVisibility = () => visible;
    bindDock(window, search, spare);
    expect(search.parentElement).toBe(home);
    visible = false;
    root.setAttribute("data-left-collapsed", "");
    await Promise.resolve();
    expect(search.parentElement).toBe(spare);
    visible = true;
    window.dispatchEvent(new Event("resize"));
    expect(search.parentElement).toBe(home);
  });

  it("R-S4 does nothing for a search with no parent", () => {
    const search = document.createElement("div");
    bindDock(window, search, document.createElement("div"));
    expect(search.parentElement).toBeNull();
  });
});

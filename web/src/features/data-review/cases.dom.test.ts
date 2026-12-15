import { describe, expect, it } from "vitest";
import { bindCases } from "./cases";

function page(): {
  table: HTMLElement;
  panel: HTMLElement;
  rows: HTMLElement[];
} {
  document.body.replaceChildren();
  const table = document.createElement("table");
  const body = table.createTBody();
  for (const id of ["case-01", "case-02", "case-09"]) {
    body.insertRow().insertCell().textContent = id;
  }
  const note = document.createElement("template");
  note.id = "note-case-01";
  note.content.append("Note one");
  const other = document.createElement("template");
  other.id = "note-case-02";
  other.content.append("Note two");
  const panel = document.createElement("div");
  panel.hidden = true;
  document.body.append(table, panel, note, other);
  bindCases(table, panel);
  return { table, panel, rows: [...body.querySelectorAll<HTMLElement>("tr")] };
}

describe("case notes", () => {
  it("R-S4 shows the note of a case on a click and hides it on a second click", () => {
    const { panel, rows } = page();
    const [one, two, none] = rows;
    one?.click();
    expect(panel.hidden).toBe(false);
    expect(panel.textContent).toBe("Note one");
    expect(one?.hasAttribute("data-open")).toBe(true);
    two?.click();
    expect(panel.textContent).toBe("Note two");
    expect(one?.hasAttribute("data-open")).toBe(false);
    expect(two?.hasAttribute("data-open")).toBe(true);
    two?.click();
    expect(panel.hidden).toBe(true);
    expect(panel.textContent).toBe("");
    expect(none?.hasAttribute("tabindex")).toBe(false);
  });

  it("R-S4 opens a note with the Enter key and the space key only", () => {
    const { panel, rows } = page();
    const [one] = rows;
    one?.dispatchEvent(new KeyboardEvent("keydown", { key: "Tab" }));
    expect(panel.hidden).toBe(true);
    one?.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter" }));
    expect(panel.textContent).toBe("Note one");
    one?.dispatchEvent(new KeyboardEvent("keydown", { key: " " }));
    expect(panel.hidden).toBe(true);
  });
});

import { describe, expect, it } from "vitest";
import { bindCases } from "./cases";

function note(id: string, text: string): HTMLTemplateElement {
  const template = document.createElement("template");
  template.id = `note-${id}`;
  const close = document.createElement("button");
  close.setAttribute("data-case-close", "");
  template.content.append(close, text);
  return template;
}

function page(): {
  table: HTMLTableElement;
  panel: HTMLElement;
  chip: HTMLElement;
  rows: HTMLTableRowElement[];
} {
  document.body.replaceChildren();
  const table = document.createElement("table");
  const body = table.createTBody();
  for (const id of ["case-01", "case-02", "case-09"]) {
    const row = body.insertRow();
    row.insertCell().textContent = id;
    row.insertCell().textContent = "dev";
  }
  const panel = document.createElement("div");
  panel.hidden = true;
  const bar = document.createElement("div");
  const chip = document.createElement("button");
  chip.dataset.value = "PASS";
  bar.append(chip);
  document.body.append(
    bar,
    table,
    panel,
    note("case-01", "Note one"),
    note("case-02", "Note two"),
  );
  bindCases(table, panel, bar);
  return { table, panel, chip, rows: [...body.querySelectorAll("tr")] };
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

  it("R-S4 shows the note in a row directly under its case, across each column", () => {
    const { table, panel, rows } = page();
    const [one, two] = rows;
    one?.click();
    const under = one?.nextElementSibling;
    expect(under?.contains(panel)).toBe(true);
    expect(under?.querySelector("td")?.colSpan).toBe(2);
    two?.click();
    expect(one?.nextElementSibling).toBe(two);
    expect(two?.nextElementSibling?.contains(panel)).toBe(true);
    two?.click();
    expect(table.querySelectorAll("tbody tr")).toHaveLength(3);
  });

  it("R-S4 closes the note with its close button or the Escape key and gives the focus to its row", () => {
    const { table, panel, rows } = page();
    const [one] = rows;
    one?.click();
    panel.querySelector<HTMLElement>("[data-case-close]")?.click();
    expect(panel.hidden).toBe(true);
    expect(one?.hasAttribute("data-open")).toBe(false);
    expect(document.activeElement).toBe(one);
    one?.click();
    panel.dispatchEvent(
      new KeyboardEvent("keydown", { key: "Escape", bubbles: true }),
    );
    expect(panel.hidden).toBe(true);
    expect(table.querySelectorAll("tbody tr")).toHaveLength(3);
  });

  it("R-S4 gives the note the width of the visible part of the table, also after a resize", () => {
    const { table, panel, rows } = page();
    const frame = document.createElement("div");
    table.replaceWith(frame);
    frame.append(table);
    let width = 0;
    Object.defineProperty(frame, "clientWidth", { get: () => width });
    const size = (): string => panel.style.getPropertyValue("--case-view-size");
    rows[0]?.click();
    expect(size()).toBe("");
    width = 640;
    rows[1]?.click();
    expect(size()).toBe("640px");
    width = 480;
    window.dispatchEvent(new Event("resize"));
    expect(size()).toBe("480px");
  });

  it("R-S4 closes the note before a filter counts the rows", () => {
    const { table, panel, chip, rows } = page();
    let counted = -1;
    chip.addEventListener("click", () => {
      counted = table.querySelectorAll("tbody tr").length;
    });
    rows[0]?.click();
    expect(table.querySelectorAll("tbody tr")).toHaveLength(4);
    chip.click();
    expect(counted).toBe(3);
    expect(panel.hidden).toBe(true);
  });

  it("R-S4 gives each case its ID, and a link to a case opens its note", () => {
    window.location.hash = "#case-02";
    const { panel, rows } = page();
    const [one, two, none] = rows;
    expect([one?.id, two?.id, none?.id]).toEqual(["case-01", "case-02", ""]);
    expect(panel.textContent).toBe("Note two");
    window.location.hash = "#case-01";
    window.dispatchEvent(new Event("hashchange"));
    expect(panel.textContent).toBe("Note one");
    window.dispatchEvent(new Event("hashchange"));
    expect(one?.hasAttribute("data-open")).toBe(true);
    window.location.hash = "";
  });
});

import { describe, expect, it } from "vitest";
import { bindLargeDiagrams } from "./large-diagram";

function box(doc: Document) {
  const root = doc.createElement("div");
  root.setAttribute("data-diagram", "");
  const figure = doc.createElement("figure");
  const view = doc.createElement("div");
  view.setAttribute("data-diagram-view", "");
  const caption = doc.createElement("figcaption");
  figure.append(view, caption);
  const open = doc.createElement("button");
  open.setAttribute("data-diagram-open", "");
  open.hidden = true;
  const dialog = doc.createElement("dialog");
  const close = doc.createElement("button");
  close.setAttribute("data-diagram-close", "");
  dialog.append(close);
  root.append(figure, open, dialog);
  doc.body.append(root);
  return { figure, view, caption, open, dialog, close };
}

describe("large diagram", () => {
  it("R-S4 moves the diagram into the dialog, and back to its place on close", () => {
    document.body.replaceChildren();
    const { figure, view, caption, open, dialog, close } = box(document);
    bindLargeDiagrams(document);
    expect(open.hidden).toBe(false);
    open.click();
    expect(dialog.open).toBe(true);
    expect(view.parentElement).toBe(dialog);
    close.click();
    expect(dialog.open).toBe(false);
    expect(view.parentElement).toBe(figure);
    expect(view.nextElementSibling).toBe(caption);
    open.click();
    dialog.click();
    expect(dialog.open).toBe(false);
    expect(view.parentElement).toBe(figure);
  });

  it("R-S4 leaves the button hidden when a diagram has no dialog", () => {
    document.body.replaceChildren();
    const { dialog, open } = box(document);
    dialog.remove();
    bindLargeDiagrams(document);
    expect(open.hidden).toBe(true);
  });
});

export function bindLargeDiagrams(page: Document): void {
  for (const box of page.querySelectorAll<HTMLElement>("[data-diagram]")) {
    const open = box.querySelector<HTMLElement>("[data-diagram-open]");
    const close = box.querySelector<HTMLElement>("[data-diagram-close]");
    const view = box.querySelector<HTMLElement>("[data-diagram-view]");
    const dialog = box.querySelector("dialog");
    const home = view?.parentElement;
    if (!open || !close || !view || !dialog || !home) continue;
    const mark = page.createComment("");
    open.addEventListener("click", () => {
      view.before(mark);
      dialog.append(view);
      dialog.showModal();
    });
    close.addEventListener("click", () => dialog.close());
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) dialog.close();
    });
    dialog.addEventListener("close", () => mark.replaceWith(view));
    open.hidden = false;
  }
}

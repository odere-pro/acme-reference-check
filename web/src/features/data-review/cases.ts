export function bindCases(
  table: HTMLElement,
  panel: HTMLElement,
  bar: HTMLElement | null = null,
): void {
  const holder = table.ownerDocument.createElement("tr");
  const cell = table.ownerDocument.createElement("td");
  holder.append(cell);
  let open: HTMLElement | null = null;
  const close = (): void => {
    open?.removeAttribute("data-open");
    open = null;
    holder.remove();
    panel.replaceChildren();
    panel.hidden = true;
  };
  const fit = (): void => {
    const width = table.parentElement?.clientWidth ?? 0;
    if (width > 0) panel.style.setProperty("--case-view-size", `${width}px`);
  };
  const leave = (row: HTMLElement): void => {
    close();
    row.focus();
  };
  const show = (row: HTMLElement, note: HTMLTemplateElement): void => {
    const same = open === row;
    close();
    if (same) return;
    open = row;
    row.setAttribute("data-open", "");
    panel.replaceChildren(note.content.cloneNode(true));
    panel.hidden = false;
    cell.colSpan = row.children.length;
    cell.append(panel);
    row.after(holder);
    fit();
    panel
      .querySelector("[data-case-close]")
      ?.addEventListener("click", () => leave(row));
    holder.scrollIntoView({ block: "nearest" });
  };
  holder.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && open) leave(open);
  });
  table.ownerDocument.defaultView?.addEventListener("resize", fit);
  bar?.addEventListener(
    "click",
    (event) => {
      if (
        event.target instanceof Element &&
        event.target.closest("[data-value]")
      )
        close();
    },
    true,
  );
  for (const row of table.querySelectorAll<HTMLElement>("tbody tr")) {
    const id = row.firstElementChild?.textContent?.trim() ?? "";
    const note = table.ownerDocument.getElementById(`note-${id}`);
    if (!(note instanceof HTMLTemplateElement)) continue;
    row.tabIndex = 0;
    row.addEventListener("click", () => show(row, note));
    row.addEventListener("keydown", (event) => {
      if (event.key !== "Enter" && event.key !== " ") return;
      event.preventDefault();
      show(row, note);
    });
  }
}

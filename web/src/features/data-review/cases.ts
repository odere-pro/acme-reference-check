export function bindCases(table: HTMLElement, panel: HTMLElement): void {
  let open: HTMLElement | null = null;
  const show = (row: HTMLElement, note: HTMLTemplateElement): void => {
    const same = open === row;
    open?.removeAttribute("data-open");
    open = same ? null : row;
    panel.replaceChildren(...(same ? [] : [note.content.cloneNode(true)]));
    panel.hidden = same;
    if (!same) row.setAttribute("data-open", "");
  };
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

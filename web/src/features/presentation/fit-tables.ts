export function markFit(table: HTMLElement): void {
  table.toggleAttribute("data-fits", table.scrollWidth <= table.clientWidth);
}

export function bindFit(
  page: Document,
  observe: (table: HTMLElement, change: () => void) => void,
): void {
  for (const table of page.querySelectorAll<HTMLElement>(".prose .ui-table")) {
    markFit(table);
    observe(table, () => markFit(table));
  }
}

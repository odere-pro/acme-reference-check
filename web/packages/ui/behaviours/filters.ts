export const keyboard = [
  { key: "Enter, Space", does: "Presses the focused chip and shows its rows" },
];

export const shows = (tags: string, filter: string): boolean =>
  filter === "" || tags.split(" ").includes(filter);

export const countText = (template: string, shown: number, total: number) =>
  template.replace("{shown}", String(shown)).replace("{total}", String(total));

export function bindFilters(bar: HTMLElement, rows: HTMLElement[]): void {
  const buttons = [...bar.querySelectorAll<HTMLElement>("[data-value]")];
  const count = bar.querySelector("output");
  const apply = (pressed: HTMLElement): void => {
    const filter = pressed.dataset.value ?? "";
    buttons.forEach((button) =>
      button.setAttribute("aria-pressed", String(button === pressed)),
    );
    let shown = 0;
    for (const row of rows) {
      row.hidden = !shows(row.dataset.tags ?? "", filter);
      shown += row.hidden ? 0 : 1;
    }
    if (count)
      count.textContent = countText(
        bar.dataset.count ?? "",
        shown,
        rows.length,
      );
  };
  buttons.forEach((button) =>
    button.addEventListener("click", () => apply(button)),
  );
  if (buttons[0]) apply(buttons[0]);
}

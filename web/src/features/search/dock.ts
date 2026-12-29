export function bindDock(
  win: Window,
  search: HTMLElement,
  spare: HTMLElement,
): void {
  const home = search.parentElement;
  if (home === null) return;
  const place = (): void => {
    const box = home.checkVisibility() ? home : spare;
    if (search.parentElement !== box) box.append(search);
  };
  new MutationObserver(place).observe(win.document.documentElement, {
    attributeFilter: ["data-left-collapsed"],
  });
  win.addEventListener("resize", place);
  place();
}

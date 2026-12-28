const TYPING = "input, textarea, select, [contenteditable]";

export function bindSlash(page: Document, open: () => void): void {
  page.addEventListener("keydown", (event) => {
    if (event.key !== "/" || event.defaultPrevented) return;
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    if (event.target instanceof Element && event.target.closest(TYPING)) return;
    if (page.querySelector("dialog[open]") !== null) return;
    event.preventDefault();
    open();
  });
}

const ALL = "";

const within = (event: Event, selector: string): HTMLElement | null =>
  event.target instanceof Element
    ? event.target.closest<HTMLElement>(selector)
    : null;

export function bindRoles(page: Document): void {
  const bar = page.querySelector<HTMLElement>("[data-faq-roles]");
  if (bar === null) return;
  const chips = [...bar.querySelectorAll<HTMLElement>("button[data-role]")];
  const status = bar.querySelector<HTMLElement>("[role=status]");
  const items = [...page.querySelectorAll<HTMLElement>(".qa[data-role]")];
  const blocks = new Map<HTMLElement, string>();
  for (const item of items)
    blocks.set(
      item.closest<HTMLElement>("[data-section]") ?? item,
      item.dataset["role"] ?? ALL,
    );
  const show = (role: string): void => {
    for (const chip of chips)
      chip.setAttribute("aria-pressed", String(chip.dataset["role"] === role));
    for (const [block, own] of blocks) {
      block.hidden = role !== ALL && own !== role;
      if (block.id === "") continue;
      for (const link of page.querySelectorAll<HTMLElement>(
        `.ui-toc a[href="#${block.id}"]`,
      ))
        (link.closest<HTMLElement>("li") ?? link).hidden = block.hidden;
    }
    const shown = items.filter((item) => item.closest("[hidden]") === null);
    if (status)
      status.textContent = (status.dataset["template"] ?? "")
        .replace("{shown}", String(shown.length))
        .replace("{total}", String(items.length));
  };
  const reveal = (hash: string): HTMLElement | null => {
    const target = hash.length > 1 ? page.getElementById(hash.slice(1)) : null;
    if (target === null || target.closest("[hidden]") === null) return null;
    show(ALL);
    return target;
  };
  bar.addEventListener("click", (event) => {
    const chip = within(event, "button[data-role]");
    if (chip) show(chip.dataset["role"] ?? ALL);
  });
  page.addEventListener(
    "click",
    (event) => {
      const link = within(event, 'a[href^="#"]');
      if (link) reveal(link.getAttribute("href") ?? "");
    },
    true,
  );
  page.defaultView?.addEventListener("hashchange", () => {
    reveal(page.location.hash)?.scrollIntoView({ behavior: "instant" });
  });
  bar.hidden = false;
  reveal(page.location.hash)?.scrollIntoView({ behavior: "instant" });
}

export type PartBox = { top: number; sections: number[] };

export function lastAbove(tops: number[], line: number): number {
  let found = tops.length ? 0 : -1;
  tops.forEach((top, i) => {
    if (top <= line) found = i;
  });
  return found;
}

export function spyState(parts: PartBox[], line: number) {
  const part = lastAbove(
    parts.map((box) => box.top),
    line,
  );
  const sections = parts[part]?.sections ?? [];
  const first = sections[0];
  const section =
    first !== undefined && first <= line ? lastAbove(sections, line) : -1;
  return { part, section };
}

const mark = (node: Element, on: boolean): void => {
  if (on) node.setAttribute("aria-current", "location");
  else node.removeAttribute("aria-current");
};

export function bindScrollspy(doc: Document, win: Window): () => void {
  const parts = [...doc.querySelectorAll<HTMLElement>("main [data-part]")];
  const links = [...doc.querySelectorAll<HTMLElement>("[data-part-link]")];
  const tocs = [...doc.querySelectorAll<HTMLElement>("[data-toc]")];
  const counters = [...doc.querySelectorAll<HTMLElement>("[data-ui-counter]")];
  const sectionsOf = parts.map((part) => [
    ...part.querySelectorAll<HTMLElement>(":scope > [data-section]"),
  ]);
  const top = (node: Element): number => node.getBoundingClientRect().top;
  let shown = "";
  const update = (): void => {
    const state = spyState(
      parts.map((part, i) => ({
        top: top(part),
        sections: (sectionsOf[i] ?? []).map(top),
      })),
      win.innerHeight * 0.3,
    );
    const part = parts[state.part];
    const number = part?.dataset.part ?? "";
    const section = sectionsOf[state.part]?.[state.section];
    links.forEach((link) => mark(link, link.dataset.partLink === number));
    tocs.forEach((toc) => {
      toc.hidden = toc.dataset.toc !== number;
    });
    doc.querySelectorAll("[data-toc] a").forEach((a) => {
      mark(a, !!section && a.getAttribute("href") === `#${section.id}`);
    });
    counters.forEach((counter) => {
      counter.textContent = (counter.dataset.text ?? "")
        .replace("{part}", number)
        .replace("{total}", String(parts.length));
    });
    const id = section?.id ?? part?.id ?? "";
    if (id && id !== shown && win.scrollY > 0) {
      shown = id;
      win.history.replaceState(null, "", `#${id}`);
    }
  };
  let queued = false;
  const onScroll = (): void => {
    if (queued) return;
    queued = true;
    win.requestAnimationFrame(() => {
      queued = false;
      update();
    });
  };
  win.addEventListener("scroll", onScroll, { passive: true });
  win.addEventListener("resize", update);
  win.addEventListener("hashchange", update);
  if (parts.length) update();
  return () => {
    win.removeEventListener("scroll", onScroll);
    win.removeEventListener("resize", update);
    win.removeEventListener("hashchange", update);
  };
}

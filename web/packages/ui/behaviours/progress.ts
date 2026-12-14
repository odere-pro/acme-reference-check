export function percentRead(y: number, height: number, view: number): number {
  const room = height - view;
  return room > 0 ? Math.min(100, Math.round((100 * y) / room)) : 100;
}

export function bindProgress(box: HTMLElement): (percent: number) => void {
  const bar = box.querySelector("progress");
  const out = box.querySelector("[data-ui-progress-text]");
  const text = box.dataset.text ?? "{percent}";
  return (percent) => {
    if (bar) bar.value = (percent * bar.max) / 100;
    if (out) out.textContent = text.replace("{percent}", String(percent));
  };
}

export function watchProgress(doc: Document, win: Window): () => void {
  const paints = [
    ...doc.querySelectorAll<HTMLElement>("[data-ui-progress]"),
  ].map(bindProgress);
  const update = (): void => {
    const percent = percentRead(
      win.scrollY,
      doc.documentElement.scrollHeight,
      win.innerHeight,
    );
    paints.forEach((paint) => paint(percent));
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
  update();
  return () => {
    win.removeEventListener("scroll", onScroll);
    win.removeEventListener("resize", update);
  };
}

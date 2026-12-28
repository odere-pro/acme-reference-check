export const SIDES = ["left", "right"] as const;
export type Side = (typeof SIDES)[number];

const STEP = 5;
const PRESETS = [0, 50, 100];
const CLICK_SLACK = 3;

const shareName = (side: Side): string => `--site-${side}-share`;
const closedName = (side: Side): string => `data-${side}-closed`;
export const shareKey = (side: Side): string => `site-${side}-share`;
export const closedKey = (side: Side): string => `site-${side}-closed`;

const clamp = (value: number): number =>
  Math.min(100, Math.max(0, Math.round(value)));

export const nextPreset = (value: number): number =>
  PRESETS.find((preset) => preset > value) ?? 0;

export function keyValue(
  side: Side,
  key: string,
  value: number,
): number | undefined {
  const wider = side === "left" ? "ArrowRight" : "ArrowLeft";
  const narrower = side === "left" ? "ArrowLeft" : "ArrowRight";
  if (key === wider) return clamp(value + STEP);
  if (key === narrower) return clamp(value - STEP);
  if (key === "Home") return 0;
  if (key === "End") return 100;
  return undefined;
}

export function dragValue(
  side: Side,
  moved: number,
  start: number,
  range: number,
): number {
  if (range <= 0) return start;
  const wider = side === "left" ? moved : -moved;
  return clamp(start + (wider / range) * 100);
}

function save(win: Window, key: string, value: string): void {
  try {
    win.localStorage.setItem(key, value);
  } catch {
    return;
  }
}

function bindSide(win: Window, side: Side): void {
  const doc = win.document;
  const root = doc.documentElement;
  const toggle = doc.querySelector<HTMLElement>(
    `[data-column-toggle="${side}"]`,
  );
  const handle = doc.querySelector<HTMLElement>(
    `[data-column-handle="${side}"]`,
  );
  const column = doc.querySelector<HTMLElement>(
    `.ui-frame > [data-slot="${side}"]`,
  );
  if (!toggle || !handle || !column) return;

  const read = (): number =>
    clamp(
      Number(win.getComputedStyle(root).getPropertyValue(shareName(side))) *
        100,
    );
  const show = (value: number): void => {
    root.style.setProperty(shareName(side), String(value / 100));
    handle.setAttribute("aria-valuenow", String(value));
  };
  const keep = (value: number): void => {
    show(value);
    save(win, shareKey(side), String(value));
  };
  const measureRange = (): number => {
    const value = read();
    show(0);
    const least = column.getBoundingClientRect().width;
    show(100);
    const most = column.getBoundingClientRect().width;
    show(value);
    return most - least;
  };
  const showClosed = (): void => {
    toggle.setAttribute(
      "aria-expanded",
      String(!root.hasAttribute(closedName(side))),
    );
  };

  handle.setAttribute("aria-valuenow", String(read()));
  showClosed();

  toggle.addEventListener("click", () => {
    const closed = root.toggleAttribute(closedName(side));
    save(win, closedKey(side), String(closed));
    showClosed();
  });

  handle.addEventListener("blur", () => {
    handle.removeAttribute("data-pointer");
  });

  handle.addEventListener("keydown", (event) => {
    handle.removeAttribute("data-pointer");
    const value = keyValue(side, event.key, read());
    if (value === undefined) return;
    event.preventDefault();
    keep(value);
  });

  handle.addEventListener("pointerdown", (event) => {
    if (event.button !== 0) return;
    event.preventDefault();
    handle.setAttribute("data-pointer", "");
    handle.focus();
    handle.setPointerCapture(event.pointerId);
    const drag = new AbortController();
    const from = event.clientX;
    const start = read();
    const range = measureRange();
    let dragged = false;
    const options = { signal: drag.signal };
    handle.addEventListener(
      "pointermove",
      (move) => {
        const moved = move.clientX - from;
        dragged ||= Math.abs(moved) > CLICK_SLACK;
        if (dragged) show(dragValue(side, moved, start, range));
      },
      options,
    );
    handle.addEventListener(
      "pointerup",
      () => {
        drag.abort();
        keep(dragged ? read() : nextPreset(start));
      },
      options,
    );
    handle.addEventListener(
      "pointercancel",
      () => {
        drag.abort();
        show(start);
      },
      options,
    );
  });
}

export function bindSideColumns(win: Window): void {
  for (const side of SIDES) bindSide(win, side);
}

export const CHART = { width: 760, label: 280, right: 70 } as const;

const SPAN = CHART.width - CHART.label - CHART.right;
const NUMBER = /-?\d+(?:\.\d+)?/;

export type Goal = { op: "<=" | ">="; value: number };
export type Segment = { x: string; w: string };
export type BulletRow = {
  y: number;
  top: number;
  trackW: string;
  valueW: string;
  targetX: string;
  textX: string;
};

const fixed = (value: number): string => value.toFixed(1);
const width = (value: number): string => fixed(Math.max(value, 1));

export const general = (value: number): string =>
  String(Number(value.toPrecision(6)));

function roundEven(value: number): number {
  const down = Math.floor(value);
  if (value - down !== 0.5) return Math.round(value);
  return down % 2 === 0 ? down : down + 1;
}

export const percent = (value: number): string => `${roundEven(value * 100)}%`;

export function firstNumber(text: string): number | null {
  const found = NUMBER.exec(text);
  return found ? Number(found[0]) : null;
}

export function parseGoal(target: string): Goal {
  const [op = "", value = ""] = target.trim().split(/\s+/);
  if (op !== "<=" && op !== ">=") throw new Error(`unknown goal: ${op}`);
  return { op, value: Number(value) };
}

export function stackLayout(
  values: number[],
  target: number,
  measured: number,
) {
  const scale = SPAN / (target * 1.1);
  let x = CHART.label;
  const segments: Segment[] = values.map((value) => {
    const w = value * scale;
    const segment = { x: fixed(x), w: width(w - 2) };
    x += w;
    return segment;
  });
  const tx = CHART.label + target * scale;
  return {
    segments,
    total: values.reduce((sum, value) => sum + value, 0),
    target,
    measured,
    totalX: fixed(Math.max(x, tx) + 8),
    targetX: fixed(tx),
    measuredW: width(measured * scale),
    measuredTextX: fixed(CHART.label + measured * scale + 6),
  };
}

export function bulletLayout(rows: { value: number; target: number }[]) {
  let y = 8;
  const out: BulletRow[] = rows.map(({ value, target }) => {
    const top = Math.max(value, target) * 1.25;
    const scale = SPAN / top;
    const row = {
      y,
      top,
      trackW: width(top * scale),
      valueW: width(value * scale),
      targetX: fixed(CHART.label + target * scale),
      textX: fixed(CHART.label + top * scale + 6),
    };
    y += 34;
    return row;
  });
  return { rows: out, height: y };
}

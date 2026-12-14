import type { Dataset } from "../../data/schema";

export type Signal = {
  label: string;
  value: number;
  target: number;
  unit: string;
};

export const SIGNAL_LEGEND = { value: "Baseline here", target: "Target" };

export function signals(rows: Dataset<"signals">): Signal[] {
  return rows.map((row) => ({
    label: row.signal,
    value: Number(row.value),
    target: Number(row.target),
    unit: row.unit,
  }));
}

import type { Dataset } from "../../data/schema";
import { spaced, statusLabel } from "./tones";

type EvalRow = Dataset<"evals">[number];
type ReviewRow = Dataset<"review">[number];
export type EvalTable = { split: string; caption: string; csv: string };

const SPLITS = [
  { split: "all", caption: "All cases" },
  { split: "dev", caption: "Dev split" },
  { split: "test", caption: "Test split" },
];
const LOW = "95% CI low";
const HIGH = "95% CI high";

const quoted = (cell: string): string =>
  /[",\r\n]/.test(cell) ? `"${cell.replaceAll('"', '""')}"` : cell;

export const csvText = (head: string[], rows: string[][]): string =>
  [head, ...rows].map((row) => row.map(quoted).join(",")).join("\n") + "\n";

export function reviewCsv(rows: ReviewRow[]): string {
  const head = [
    "id",
    "split",
    "tags",
    "clinical_question",
    "current_medication",
    "ecg",
    "recent_labs",
    "result",
    "baseline_misses",
  ];
  return csvText(
    head.map(spaced),
    rows.map((row) => [
      row.id,
      row.split,
      row.tags,
      statusLabel(row.clinical_question),
      statusLabel(row.current_medication),
      statusLabel(row.ecg),
      statusLabel(row.recent_labs),
      row.result,
      row.baseline_misses,
    ]),
  );
}

export function evalTables(rows: EvalRow[]): EvalTable[] {
  const head = ["metric", "target", "about", "status", "model", "hits"];
  return SPLITS.map(({ split, caption }) => ({
    split,
    caption,
    own: rows.filter((row) => row.split === split),
  }))
    .filter(({ own }) => own.length > 0)
    .map(({ split, caption, own }) => ({
      split,
      caption,
      csv: csvText(
        [...head, "total", LOW, HIGH, "baseline"],
        own.map((row) => [
          row.metric,
          row.target,
          row.about,
          row.status,
          row.model,
          row.hits,
          row.total,
          row.ci_low,
          row.ci_high,
          row.baseline,
        ]),
      ),
    }));
}

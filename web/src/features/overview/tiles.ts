import type { Dataset } from "../../data/schema";

type EvalRow = Dataset<"evals">[number];
export type Tile = {
  label: string;
  value: string;
  detail: string;
  note: string;
  met: boolean;
};

const TILES = [
  [
    "recall_missing",
    "Missing information found",
    "{hits} of {total} missing elements, over the {runs} runs",
  ],
  [
    "false_alarms_per_complete",
    "False warnings",
    "{hits} of {total} runs on complete referrals showed a gap",
  ],
  [
    "pass_k",
    "Same right answer each time",
    "Chance that a case is right in all {runs} runs",
  ],
] as const;
const GOAL: Record<string, string> = { "<=": "or less", ">=": "or more" };
const ALL_RUNS = /^cases_pass_all_(\d+)_runs$/;

export function percent(value: number): string {
  const scaled = value * 100;
  const floor = Math.floor(scaled);
  const half = scaled - floor === 0.5;
  const whole = half ? floor + (floor % 2) : Math.round(scaled);
  return `${whole}%`;
}

export function goal(target: string): string {
  const [op = "", number = "", ...rest] = target.trim().split(/\s+/);
  const word = GOAL[op];
  if (word === undefined || number === "" || rest.length > 0)
    throw new Error(`the eval target has no known operator: ${target}`);
  return `Goal: ${percent(Number(number))} ${word}`;
}

export function runsOf(evals: EvalRow[]): string {
  const found = evals
    .map((row) => ALL_RUNS.exec(row.metric))
    .find((m) => m !== null);
  if (!found?.[1]) throw new Error("the eval data has no all-runs row");
  return found[1];
}

export function tiles(key: EvalRow[], evals: EvalRow[]): Tile[] {
  const runs = runsOf(evals);
  return TILES.flatMap(([metric, label, detail]) => {
    const row = key.find((r) => r.metric === metric);
    if (row === undefined) return [];
    const base = /-?\d+(?:\.\d+)?/.exec(row.baseline)?.[0];
    const fields: Record<string, string> = {
      hits: row.hits,
      total: row.total,
      runs,
    };
    return [
      {
        label,
        value: percent(Number(row.model)),
        detail: detail.replace(
          /\{(\w+)\}/g,
          (_, name: string) => fields[name] ?? "",
        ),
        met: row.status === "PASS",
        note: `Rules alone: ${base === undefined ? "none" : percent(Number(base))} · ${goal(row.target)}`,
      },
    ];
  });
}

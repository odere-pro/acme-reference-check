import type { Dataset } from "../../data/schema";

export type ModelRow = Dataset<"models">[number];
export type Kind = "name" | "num" | "why" | "";
export type Column = { key: keyof ModelRow; label: string; kind: Kind };
export type Badge = "PASS" | "FAIL" | "REVIEW" | "SKIP";

export const MODEL_COLUMNS: Column[] = [
  { key: "name", label: "Model", kind: "name" },
  { key: "route", label: "Route", kind: "" },
  { key: "role", label: "Role", kind: "" },
  { key: "open_weights", label: "Open weights", kind: "" },
  { key: "maker", label: "Maker", kind: "" },
  { key: "retention", label: "Retention", kind: "" },
  { key: "usd_in", label: "USD\u00a0in /\u00a01M", kind: "num" },
  { key: "usd_out", label: "USD\u00a0out /\u00a01M", kind: "num" },
  { key: "why", label: "Why", kind: "why" },
];
export const FAILED_COLUMNS: Column[] = [
  { key: "name", label: "Model", kind: "name" },
  { key: "result", label: "Result", kind: "" },
  { key: "why", label: "Why", kind: "why" },
];
const ORDER = ["Pass", "Too slow", "Fail", "Not measured"];
const BADGE: Record<string, Badge> = {
  Pass: "PASS",
  Fail: "FAIL",
  "Too slow": "REVIEW",
  "Not measured": "SKIP",
};

export function badgeOf(result: string): Badge {
  return BADGE[result] ?? "SKIP";
}

function rank(result: string): number {
  const at = ORDER.indexOf(result);
  if (at === -1) throw new Error(`the model has an unknown result: ${result}`);
  return at;
}

export function modelLists(models: ModelRow[]): {
  passed: ModelRow[];
  failed: ModelRow[];
} {
  const passed = models.filter((m) => m.result === "Pass");
  const failed = models
    .filter((m) => m.result !== "Pass")
    .sort((a, b) => rank(a.result) - rank(b.result));
  return { passed, failed };
}

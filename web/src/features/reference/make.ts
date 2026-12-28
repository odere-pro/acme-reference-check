import type { Dataset } from "../../data/schema";
import type { UiNode } from "../../lib/nodes";

type Make = Dataset<"make">;

export const MAKE_TABLE = "make-targets";

const GROUPS: { key: string; label: string; targets: RegExp }[] = [
  {
    key: "run",
    label: "Set up and run",
    targets: /^(help|setup|hooks|run|api|demo-check|bundle)$/,
  },
  {
    key: "web",
    label: "Website",
    targets: /^web-/,
  },
  {
    key: "eval",
    label: "Model and eval",
    targets: /^(eval.*|bench|probe|test-model|test-hash|label-check|ai-.*)$/,
  },
  {
    key: "test",
    label: "Test",
    targets: /^(test.*|check|verify.*|mutation|slice-check|plan|why)$/,
  },
  {
    key: "lint",
    label: "Lint and docs",
    targets: /^(fmt|lint.*|type|trace|docs|diagrams)$/,
  },
  {
    key: "rules",
    label: "Privacy and rules",
    targets: /^(pii-.*|secrets|privacy-.*|route|regcheck)$/,
  },
];
const OTHER = { key: "other", label: "Other" };

export const groupOf = (target: string): { key: string; label: string } =>
  GROUPS.find((group) => group.targets.test(target)) ?? OTHER;

const grouped = (make: Make) =>
  [...GROUPS, OTHER]
    .map(({ key, label }) => ({
      key,
      label,
      rows: make.filter((row) => groupOf(row.target).key === key),
    }))
    .filter((group) => group.rows.length > 0);

export const makeFilters = (make: Make): { value: string; label: string }[] => [
  { value: "", label: "All" },
  ...grouped(make).map(({ key, label }) => ({ value: key, label })),
];

const text = (value: string): UiNode => ({ type: "text", value });
const el = (
  tag: string,
  attrs: Record<string, string>,
  ...children: UiNode[]
): UiNode => ({ type: "element", tag, attrs, children });

export function makeNodes(make: Make): UiNode[] {
  const head = ["Target", "Group", "What it does"];
  const rows = grouped(make).flatMap(({ key, label, rows }) =>
    rows.map((row) =>
      el(
        "tr",
        { "data-values": key },
        el("td", {}, el("code", {}, text(`make ${row.target}`))),
        el("td", { class: "nowrap" }, text(label)),
        el("td", {}, text(row.help)),
      ),
    ),
  );
  return [
    el(
      "table",
      { id: MAKE_TABLE, "aria-label": "make targets" },
      el(
        "thead",
        {},
        el("tr", {}, ...head.map((name) => el("th", {}, text(name)))),
      ),
      el("tbody", {}, ...rows),
    ),
  ];
}

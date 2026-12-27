import { charts } from "@odere-pro/ui-components-kit-core";
import type { Dataset } from "../../data/schema";

const UNIT = "s";

export type LatencyProps = {
  steps: { label: string; seconds: number }[];
  target: number;
  measured: number;
  modelBudget: number;
};

export function latencyProps(
  rows: Dataset<"latency">,
  key: Dataset<"key">,
  target: number,
): LatencyProps {
  const steps = rows.map((row) => ({
    label: row.step,
    seconds: Number(row.budget_s),
  }));
  const model = steps.find((step) =>
    step.label.toLowerCase().includes("model"),
  );
  const p95 = key.find((row) => row.metric === "p95_latency_s");
  if (model === undefined)
    throw new Error("the latency budget has no model step");
  if (p95 === undefined)
    throw new Error("the key eval rows have no p95 latency");
  return {
    steps,
    target,
    measured: Number(p95.model),
    modelBudget: model.seconds,
  };
}

export type LatencyBars = {
  steps: { label: string; value: number }[];
  unit: string;
  target: string;
};

export function latencyBars(props: LatencyProps): LatencyBars {
  return {
    steps: props.steps.map((step) => ({
      label: `${step.label}, ${charts.withUnit(step.seconds, UNIT)}`,
      value: step.seconds,
    })),
    unit: UNIT,
    target: `Target ${charts.withUnit(props.target, UNIT)}`,
  };
}

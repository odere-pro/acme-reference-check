export const widgetNames = [
  "tiles",
  "pulls",
  "models",
  "tests",
  "cli",
  "make",
  "openapi",
  "api_example",
  "api_statuses",
  "review",
  "evals",
  "diagram",
  "nfr",
  "patterns",
  "pattern_why",
  "sidecar",
  "latency",
  "faq",
] as const;

export type WidgetName = (typeof widgetNames)[number];

export function widgetOf(name: string): WidgetName {
  const found = widgetNames.find((known) => known === name);
  if (found === undefined)
    throw new Error(`the page names an unknown widget: {{${name}}}`);
  return found;
}

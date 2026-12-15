export const widgetNames = [
  "tiles",
  "pulls",
  "models",
  "tests",
  "cli",
  "make",
  "openapi",
  "api",
  "review",
  "evals",
  "diagram",
  "nfr",
  "patterns",
  "pattern_why",
  "sidecar",
  "latency",
  "signals",
  "faq",
  "todos",
] as const;

export type WidgetName = (typeof widgetNames)[number];

export function widgetOf(name: string): WidgetName {
  const found = widgetNames.find((known) => known === name);
  if (found === undefined)
    throw new Error(`the page names an unknown widget: {{${name}}}`);
  return found;
}

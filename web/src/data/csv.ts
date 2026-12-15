const files = import.meta.glob<string>("./*.csv", {
  eager: true,
  query: "?raw",
  import: "default",
});

export const csvFiles: Record<string, string> = Object.fromEntries(
  Object.entries(files).map(([path, text]) => [path.slice(2, -4), text]),
);

export function csvOf(name: string): string {
  const text = csvFiles[name];
  if (text === undefined)
    throw new Error(
      `site data ${name}.csv is missing: run uv run python scripts/site_export.py`,
    );
  return text;
}

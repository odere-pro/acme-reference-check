import {
  datasetNames,
  schemas,
  type Dataset,
  type DatasetName,
  type SiteData,
} from "./schema";

export function parseDataset<K extends DatasetName>(
  name: K,
  raw: unknown,
): Dataset<K> {
  const result = schemas[name].safeParse(raw);
  if (!result.success) {
    const issues = result.error.issues.map(
      (issue) => `${issue.path.join(".") || "(root)"}: ${issue.message}`,
    );
    throw new Error(
      `site data ${name}.json is not valid: ${issues.join("; ")}`,
    );
  }
  return result.data as Dataset<K>;
}

export function loadSiteData(files: Record<string, unknown>): SiteData {
  const entries = datasetNames.map((name) => {
    const raw = files[`./${name}.json`];
    if (raw === undefined) {
      throw new Error(
        `site data ${name}.json is missing: run uv run python scripts/site_export.py`,
      );
    }
    return [name, parseDataset(name, raw)];
  });
  return Object.fromEntries(entries) as SiteData;
}

import { GUIDELINES } from "./guidelines/pages.ts";
import { patterns } from "./patterns.ts";
import { registry } from "./registry-files.ts";
import { workbench } from "./registry.ts";

export const data = workbench(
  registry,
  patterns.map((pattern) => pattern.name),
  GUIDELINES.map((guideline) => guideline.page),
);

export const GET = () =>
  new Response(`${JSON.stringify(data, null, 2)}\n`, {
    headers: { "Content-Type": "application/json" },
  });

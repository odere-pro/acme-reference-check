import { patterns } from "./patterns.ts";
import { registry, workbench } from "./registry.ts";

export const data = workbench(
  registry,
  patterns.map((pattern) => pattern.name),
);

export const GET = () =>
  new Response(`${JSON.stringify(data, null, 2)}\n`, {
    headers: { "Content-Type": "application/json" },
  });

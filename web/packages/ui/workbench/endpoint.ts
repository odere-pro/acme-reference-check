import { registry, workbench } from "./registry.ts";

export const GET = () =>
  new Response(`${JSON.stringify(workbench(registry), null, 2)}\n`, {
    headers: { "Content-Type": "application/json" },
  });

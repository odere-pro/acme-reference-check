import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import type { APIRoute } from "astro";
import { repoRoot } from "../../lib/repo-files";

const folder = (): string => join(repoRoot(), "docs", "diagrams");

export function getStaticPaths() {
  return readdirSync(folder())
    .filter((file) => file.endsWith(".svg"))
    .map((file) => ({ params: { name: file.slice(0, -4) } }));
}

export const GET: APIRoute = ({ params }) =>
  new Response(readFileSync(join(folder(), `${params.name ?? ""}.svg`)), {
    headers: { "Content-Type": "image/svg+xml" },
  });

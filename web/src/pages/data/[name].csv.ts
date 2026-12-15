import type { APIRoute } from "astro";
import { csvFiles, csvOf } from "../../data/csv";

export function getStaticPaths() {
  return Object.keys(csvFiles).map((name) => ({ params: { name } }));
}

export const GET: APIRoute = ({ params }) =>
  new Response(csvOf(params.name ?? ""), {
    headers: { "Content-Type": "text/csv; charset=utf-8" },
  });

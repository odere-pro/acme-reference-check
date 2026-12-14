import type { APIRoute } from "astro";
import { siteData } from "../data";

export const GET: APIRoute = () =>
  new Response(`${JSON.stringify(siteData.openapi, null, 2)}\n`, {
    headers: { "Content-Type": "application/json" },
  });

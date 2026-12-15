import type { Tree } from "../../tokens/build.ts";
import tokens from "../../tokens/tokens.json";
import { swatchesCss } from "./colour.ts";

export const GET = () =>
  new Response(swatchesCss(tokens as unknown as Tree), {
    headers: { "Content-Type": "text/css" },
  });

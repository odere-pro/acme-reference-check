import type { Tree } from "../../tokens/build.ts";
import tokens from "../../tokens/tokens.json";
import { scalesCss, themeCss } from "./scales.ts";

export const GET = () =>
  new Response(
    `${scalesCss(tokens as unknown as Tree)}\n${themeCss(tokens as unknown as Tree)}`,
    { headers: { "Content-Type": "text/css" } },
  );

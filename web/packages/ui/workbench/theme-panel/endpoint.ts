import type { Tree } from "../../tokens/build.ts";
import tokens from "../../tokens/tokens.json";
import { panelData } from "./data.ts";

export const GET = () =>
  new Response(`${JSON.stringify(panelData(tokens as Tree))}\n`, {
    headers: { "Content-Type": "application/json" },
  });

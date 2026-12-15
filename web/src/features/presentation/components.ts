import type { AstroComponentFactory } from "astro/runtime/server/index.js";
import Tiles from "../overview/Tiles.astro";
import Models from "../try/Models.astro";
import Pulls from "../try/Pulls.astro";
import type { WidgetName } from "./registry";

export const widgetComponents: Partial<
  Record<WidgetName, AstroComponentFactory>
> = {
  tiles: Tiles,
  pulls: Pulls,
  models: Models,
};

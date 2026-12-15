import type { AstroComponentFactory } from "astro/runtime/server/index.js";
import Tiles from "../overview/Tiles.astro";
import Api from "../reference/Api.astro";
import Cli from "../reference/Cli.astro";
import Make from "../reference/Make.astro";
import Openapi from "../reference/Openapi.astro";
import Tests from "../reference/Tests.astro";
import Models from "../try/Models.astro";
import Pulls from "../try/Pulls.astro";
import type { WidgetName } from "./registry";

export const widgetComponents: Partial<
  Record<WidgetName, AstroComponentFactory>
> = {
  tiles: Tiles,
  pulls: Pulls,
  models: Models,
  tests: Tests,
  cli: Cli,
  make: Make,
  openapi: Openapi,
  api: Api,
};

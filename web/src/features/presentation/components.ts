import type { AstroComponentFactory } from "astro/runtime/server/index.js";
import Diagram from "../architecture/Diagram.astro";
import Latency from "../architecture/Latency.astro";
import Nfr from "../architecture/Nfr.astro";
import PatternWhy from "../architecture/PatternWhy.astro";
import Patterns from "../architecture/Patterns.astro";
import Sidecar from "../architecture/Sidecar.astro";
import Todos from "../backlog/Todos.astro";
import Evals from "../data-review/Evals.astro";
import Review from "../data-review/Review.astro";
import Faq from "../faq/Faq.astro";
import Tiles from "../overview/Tiles.astro";
import Signals from "../practices/Signals.astro";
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
  diagram: Diagram,
  nfr: Nfr,
  patterns: Patterns,
  pattern_why: PatternWhy,
  sidecar: Sidecar,
  latency: Latency,
  review: Review,
  evals: Evals,
  signals: Signals,
  faq: Faq,
  todos: Todos,
};

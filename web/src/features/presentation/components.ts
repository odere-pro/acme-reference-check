import type { AstroComponentFactory } from "astro/runtime/server/index.js";
import type { WidgetName } from "./registry";

export const widgetComponents: Partial<
  Record<WidgetName, AstroComponentFactory>
> = {};

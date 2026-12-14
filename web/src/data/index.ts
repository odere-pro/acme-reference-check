import { loadSiteData } from "./load";

export const siteData = loadSiteData(
  import.meta.glob("./*.json", { eager: true, import: "default" }),
);

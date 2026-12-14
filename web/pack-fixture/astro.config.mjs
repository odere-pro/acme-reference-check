import { defineConfig } from "astro/config";
import workbench from "odere_ds/workbench";

export default defineConfig({
  output: "static",
  integrations: [workbench()],
  build: { inlineStylesheets: "never" },
  vite: { build: { assetsInlineLimit: 0 } },
});

import { defineConfig } from "astro/config";
import workbench from "odere_ds/workbench";
import { CSP } from "./src/lib/csp.ts";

export default defineConfig({
  site: "https://odere-pro.github.io",
  base: "/acme-reference-check",
  output: "static",
  trailingSlash: "always",
  integrations: [workbench({ csp: CSP })],
  build: {
    inlineStylesheets: "never",
  },
  vite: {
    build: { assetsInlineLimit: 0 },
  },
});

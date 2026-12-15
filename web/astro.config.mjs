import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://odere-pro.github.io",
  base: "/acme-reference-check",
  output: "static",
  trailingSlash: "always",
  build: {
    inlineStylesheets: "never",
  },
  vite: {
    build: { assetsInlineLimit: 0 },
  },
});

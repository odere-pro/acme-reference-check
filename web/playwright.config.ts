import { defineConfig, devices } from "@playwright/test";

const PORT = Number(process.env["E2E_PORT"] ?? 4391);

export default defineConfig({
  testDir: "e2e",
  testMatch: "**/*.test.ts",
  fullyParallel: true,
  forbidOnly: !!process.env["CI"],
  retries: 0,
  snapshotPathTemplate: "{testDir}/aria/{arg}{ext}",
  expect: {
    toHaveScreenshot: {
      pathTemplate: "{testDir}/__snapshots__/{arg}{ext}",
      maxDiffPixelRatio: 0.01,
    },
  },
  updateSnapshots: process.env["CI"] ? "none" : "missing",
  reporter: process.env["CI"] ? "github" : "list",
  use: {
    baseURL: `http://127.0.0.1:${PORT}/acme-reference-check/`,
    timezoneId: "UTC",
    locale: "en-GB",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: {
    command: `pnpm exec astro preview --host 127.0.0.1 --port ${PORT}`,
    url: `http://127.0.0.1:${PORT}/acme-reference-check/`,
    reuseExistingServer: false,
  },
});

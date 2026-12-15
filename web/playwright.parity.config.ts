import { defineConfig, devices } from "@playwright/test";

const PORT = Number(process.env["E2E_PORT"] ?? 4391);
const OLD_PORT = Number(process.env["PARITY_PORT"] ?? 4392);

export default defineConfig({
  testDir: "parity",
  testMatch: "**/*.test.ts",
  fullyParallel: true,
  forbidOnly: !!process.env["CI"],
  retries: 0,
  reporter: process.env["CI"] ? "github" : "list",
  use: {
    baseURL: `http://127.0.0.1:${PORT}/acme-reference-check/`,
    timezoneId: "UTC",
    locale: "en-GB",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: [
    {
      command: `npx astro preview --host 127.0.0.1 --port ${PORT}`,
      url: `http://127.0.0.1:${PORT}/acme-reference-check/`,
      reuseExistingServer: false,
    },
    {
      command: `python3 -m http.server ${OLD_PORT} --bind 127.0.0.1 --directory ../site`,
      url: `http://127.0.0.1:${OLD_PORT}/`,
      stderr: "ignore",
      reuseExistingServer: false,
    },
  ],
});

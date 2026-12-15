import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    environment: "node",
    include: ["**/*.test.ts"],
    exclude: ["node_modules/**"],
    coverage: {
      provider: "v8",
      include: ["**/*.ts"],
      exclude: [
        "**/*.test.ts",
        "**/*.fixtures.ts",
        "vitest.config.ts",
        "index.ts",
        "**/cli-*.ts",
      ],
      thresholds: { lines: 85, functions: 85, branches: 85, statements: 85 },
    },
  },
});

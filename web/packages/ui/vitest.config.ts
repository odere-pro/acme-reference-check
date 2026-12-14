import { getViteConfig } from "astro/config";
import type {} from "vitest/config";

export default getViteConfig({
  test: {
    projects: [
      {
        extends: true,
        test: {
          name: "dom",
          environment: "happy-dom",
          include: [
            "behaviours/**/*.test.ts",
            "workbench/theme-panel/**/*.test.ts",
          ],
        },
      },
      {
        extends: true,
        test: {
          name: "node",
          environment: "node",
          include: ["**/*.test.ts"],
          exclude: [
            "behaviours/**",
            "workbench/theme-panel/**/*.test.ts",
            "node_modules/**",
          ],
        },
      },
    ],
    coverage: {
      provider: "v8",
      include: ["**/*.ts"],
      exclude: [
        "**/*.test.ts",
        "**/*.fixtures.ts",
        "**/*.types.ts",
        "vitest.config.ts",
        "index.ts",
        "**/cli-*.ts",
      ],
      thresholds: { lines: 85, functions: 85, branches: 85, statements: 85 },
    },
  },
});

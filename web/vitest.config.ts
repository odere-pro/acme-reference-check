import { getViteConfig } from "astro/config";
import type { ViteUserConfig } from "vitest/config";

const DOM = [
  "packages/ui/behaviours/**/*.test.ts",
  "packages/ui/workbench/theme-panel/**/*.test.ts",
  "src/**/*.dom.test.ts",
];

const config: ViteUserConfig = {
  test: {
    projects: [
      {
        extends: true,
        test: { name: "dom", environment: "happy-dom", include: DOM },
      },
      {
        extends: true,
        test: {
          name: "node",
          include: ["src/**/*.test.ts", "packages/**/*.test.ts"],
          exclude: [...DOM, "**/node_modules/**"],
        },
      },
    ],
    coverage: {
      provider: "v8",
      include: ["src/**/*.ts", "packages/**/*.ts"],
      exclude: [
        "**/*.test.ts",
        "**/*.d.ts",
        "**/*.fixtures.ts",
        "**/*.types.ts",
        "**/vitest.config.ts",
        "**/cli-*.ts",
      ],
      reporter: ["text"],
      thresholds: { lines: 85, functions: 85, branches: 85, statements: 85 },
    },
  },
};

export default getViteConfig(config);

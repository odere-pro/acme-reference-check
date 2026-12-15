import { getViteConfig } from "astro/config";
import type { ViteUserConfig } from "vitest/config";

const config: ViteUserConfig = {
  test: {
    include: ["src/**/*.test.ts", "packages/**/*.test.ts"],
    coverage: {
      provider: "v8",
      include: ["src/**/*.ts", "packages/**/*.ts"],
      exclude: ["**/*.test.ts", "**/*.d.ts"],
      reporter: ["text"],
      thresholds: { lines: 85, functions: 85, branches: 85, statements: 85 },
    },
  },
};

export default getViteConfig(config);

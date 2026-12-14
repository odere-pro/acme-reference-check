import js from "@eslint/js";
import { defineConfig } from "eslint/config";
import astro from "eslint-plugin-astro";
import boundaries from "eslint-plugin-boundaries";
import noUnsanitized from "eslint-plugin-no-unsanitized";
import globals from "globals";
import tseslint from "typescript-eslint";

const NO_HTML = [
  {
    selector:
      "MemberExpression:matches([property.name=/^(inner|outer)HTML$/], [property.value=/^(inner|outer)HTML$/])",
    message: "Do not use innerHTML or outerHTML. Build DOM nodes.",
  },
  {
    selector: "CallExpression[callee.property.name='insertAdjacentHTML']",
    message: "Do not use insertAdjacentHTML. Build DOM nodes.",
  },
];

export default defineConfig(
  {
    ignores: [
      "dist/",
      "**/.astro/",
      "node_modules/",
      "coverage/",
      "test-results/",
      "playwright-report/",
    ],
  },
  js.configs.recommended,
  tseslint.configs.strict,
  astro.configs.recommended,
  noUnsanitized.configs.recommended,
  {
    languageOptions: { globals: { ...globals.browser, ...globals.node } },
    plugins: { boundaries },
    settings: {
      "import/resolver": {
        node: { extensions: [".ts", ".mjs", ".js", ".astro"] },
      },
      "boundaries/elements": [
        { type: "ui", pattern: "packages/ui/**", partialMatch: false },
        { type: "app", pattern: "src/**", partialMatch: false },
      ],
    },
    rules: {
      "boundaries/dependencies": [
        2,
        {
          default: "allow",
          policies: [
            {
              from: { element: { type: "ui" } },
              disallow: { to: { element: { type: "app" } } },
              message: "odere_ds imports nothing from web/src.",
            },
          ],
        },
      ],
      "no-restricted-syntax": ["error", ...NO_HTML],
      "astro/no-set-html-directive": "error",
    },
  },
);

import { describe, expect, it } from "vitest";
import { apiTable, cliTable } from "./reference";

const cli = {
  options: [
    { command: "refgap check", option: "bundle", default: "", help: "file" },
    {
      command: "refgap-api",
      option: "none",
      default: "host:1",
      help: "see `/docs`",
    },
  ],
};

describe("reference tables", () => {
  it("R-S4 maps each path and method of the OpenAPI schema to a row", () => {
    const table = apiTable({
      openapi: "3.1.0",
      paths: {
        "/health": { get: { summary: "It runs", responses: { "200": {} } } },
        "/v1/check": {
          post: {
            summary: "Check it",
            requestBody: {
              content: {
                "a/fhir": {},
                "a/json": {},
                "text/plain": { "x-refused": true },
              },
            },
            responses: { "200": {}, "422": {} },
          },
        },
      },
    });
    expect(table.openapi).toBe("3.1.0");
    expect(table.source).toBe("openapi.json");
    expect(table.align).toEqual(["left", "left", "left"]);
    expect(table.rows).toEqual([
      [
        { text: "GET /health", kind: "code" },
        { text: "It runs", kind: "markdown" },
        { text: "`200`", kind: "markdown" },
      ],
      [
        { text: "POST /v1/check", kind: "code" },
        { text: "Check it. Body: `a/fhir` or `a/json`", kind: "markdown" },
        { text: "`200` `422`", kind: "markdown" },
      ],
    ]);
  });

  it("R-S4 marks the CLI options and defaults as code, but not none", () => {
    expect(cliTable(cli).rows).toEqual([
      [
        { text: "refgap check <bundle>", kind: "code" },
        { text: "", kind: "text" },
        { text: "file", kind: "markdown" },
      ],
      [
        { text: "refgap-api", kind: "code" },
        { text: "host:1", kind: "code" },
        { text: "see `/docs`", kind: "markdown" },
      ],
    ]);
  });
});

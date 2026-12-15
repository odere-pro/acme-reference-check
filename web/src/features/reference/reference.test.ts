import { describe, expect, it } from "vitest";
import { apiTable, cliTable, exitTable, makeTable } from "./reference";

const cli = {
  options: [
    { command: "refgap check", option: "bundle", default: "", help: "file" },
    { command: "refgap-api", option: "none", default: "host:1", help: "api" },
  ],
  exits: [{ case: "No gap", code: "0", output: "the report" }],
  variables: [],
};

describe("reference tables", () => {
  it("R-S4 maps each path and method of the OpenAPI schema to a row", () => {
    const table = apiTable({
      openapi: "3.1.0",
      paths: {
        "/health": { get: { responses: { "200": {} } } },
        "/v1/check": {
          post: {
            requestBody: { content: { "text/plain": {}, "a/json": {} } },
            responses: { "200": {}, "422": {} },
          },
        },
      },
    });
    expect(table.head).toHaveLength(4);
    expect(table.rows).toEqual([
      [
        { text: "GET", code: false },
        { text: "/health", code: true },
        { text: "none", code: false },
        { text: "200", code: false },
      ],
      [
        { text: "POST", code: false },
        { text: "/v1/check", code: true },
        { text: "text/plain, a/json", code: true },
        { text: "200, 422", code: false },
      ],
    ]);
  });

  it("R-S4 marks the CLI options and defaults as code, but not none", () => {
    expect(cliTable(cli).rows).toEqual([
      [
        { text: "refgap check", code: true },
        { text: "bundle", code: true },
        { text: "", code: false },
        { text: "file", code: false },
      ],
      [
        { text: "refgap-api", code: true },
        { text: "none", code: false },
        { text: "host:1", code: true },
        { text: "api", code: false },
      ],
    ]);
  });

  it("R-S4 maps the exit codes and the make targets", () => {
    expect(exitTable(cli).rows[0]?.[1]).toEqual({ text: "0", code: true });
    expect(makeTable([{ target: "check", help: "All gates" }]).rows).toEqual([
      [
        { text: "make check", code: true },
        { text: "All gates", code: false },
      ],
    ]);
  });
});

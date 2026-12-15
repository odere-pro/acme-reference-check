import { describe, expect, it } from "vitest";
import {
  apiTable,
  cliTable,
  exitTable,
  makeTable,
  variableTable,
} from "./reference";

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
  exits: [{ case: "Bad bundle", code: "2", output: "`bad_bundle`" }],
  variables: [
    { variable: "`REFGAP_MODEL`", option: "`--model`", empty: "The default" },
  ],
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
    expect(table.openapi).toBe("3.1.0");
    expect(table.source).toBe("openapi.json");
    expect(table.align).toEqual(["left", "left", "left", "left"]);
    expect(table.rows).toEqual([
      [
        { text: "GET", kind: "text" },
        { text: "/health", kind: "code" },
        { text: "none", kind: "text" },
        { text: "200", kind: "text" },
      ],
      [
        { text: "POST", kind: "text" },
        { text: "/v1/check", kind: "code" },
        { text: "`text/plain`, `a/json`", kind: "markdown" },
        { text: "200, 422", kind: "text" },
      ],
    ]);
  });

  it("R-S4 marks the CLI options and defaults as code, but not none", () => {
    expect(cliTable(cli).rows).toEqual([
      [
        { text: "refgap check", kind: "code" },
        { text: "bundle", kind: "code" },
        { text: "", kind: "text" },
        { text: "file", kind: "markdown" },
      ],
      [
        { text: "refgap-api", kind: "code" },
        { text: "none", kind: "text" },
        { text: "host:1", kind: "code" },
        { text: "see `/docs`", kind: "markdown" },
      ],
    ]);
  });

  it("R-S4 keeps the Markdown of the exit codes and the variables", () => {
    const exits = exitTable(cli);
    expect(exits.align).toEqual(["left", "right", "left"]);
    expect(exits.rows[0]).toEqual([
      { text: "Bad bundle", kind: "markdown" },
      { text: "2", kind: "text" },
      { text: "`bad_bundle`", kind: "markdown" },
    ]);
    const variables = variableTable(cli);
    expect(variables.head).toEqual([
      "Variable",
      "CLI option",
      "Value when empty",
    ]);
    expect(variables.rows[0]?.map((cell) => cell.kind)).toEqual([
      "markdown",
      "markdown",
      "markdown",
    ]);
  });

  it("R-S4 maps the make targets", () => {
    expect(makeTable([{ target: "check", help: "All gates" }]).rows).toEqual([
      [
        { text: "make check", kind: "code" },
        { text: "All gates", kind: "text" },
      ],
    ]);
  });
});

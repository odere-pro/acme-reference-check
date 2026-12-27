import { describe, expect, it } from "vitest";
import type { ModelRow } from "./models";
import { badgeOf, FAILED_COLUMNS, MODEL_COLUMNS, modelLists } from "./models";
import { pullCommands } from "./pulls";

const model = (name: string, result: string): ModelRow => ({
  name,
  route: "local",
  role: "listed",
  open_weights: "yes",
  maker: "M",
  jurisdiction: "EU",
  retention: "local",
  usd_in: "0",
  usd_out: "0",
  result,
  why: "w",
});

describe("try models", () => {
  it("R-S4 splits the models that pass from the others, in the result order", () => {
    const lists = modelLists([
      model("a", "Fail"),
      model("b", "Pass"),
      model("c", "Not measured"),
      model("d", "Too slow"),
    ]);
    expect(lists.passed.map((m) => m.name)).toEqual(["b"]);
    expect(lists.failed.map((m) => m.name)).toEqual(["d", "a", "c"]);
    expect(() => modelLists([model("a", "Fail"), model("e", "Odd")])).toThrow(
      "the model has an unknown result: Odd",
    );
  });

  it("R-S4 maps each result to a badge", () => {
    expect(
      ["Pass", "Fail", "Too slow", "Not measured", "Odd"].map(badgeOf),
    ).toEqual(["PASS", "FAIL", "REVIEW", "SKIP", "SKIP"]);
  });

  it("R-S4 keeps the columns of the old tables", () => {
    expect(MODEL_COLUMNS.map((c) => c.label)).toEqual([
      "Model",
      "Route",
      "Role",
      "Open weights",
      "Maker",
      "Retention",
      "USD\u00a0in /\u00a01M",
      "USD\u00a0out /\u00a01M",
      "Why",
    ]);
    expect(FAILED_COLUMNS.map((c) => c.key)).toEqual(["name", "result", "why"]);
  });

  it("R-S4 writes one pull command for each local model", () => {
    expect(
      pullCommands({ primary: "gemma4:e4b", others: ["qwen3.5:4b", "llama"] }),
    ).toEqual({
      primary: "ollama pull gemma4:e4b",
      others: "ollama pull qwen3.5:4b\nollama pull llama",
    });
  });
});

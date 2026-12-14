import { describe, expect, it } from "vitest";
import { loadSiteData, parseDataset } from "./load";
import { datasetNames } from "./schema";
import unmaskedNote from "./tests/fixtures/unmasked-note.json";

const note = {
  text: "Referral for [NAME-1], [PNR-1].",
  medications: [{ text: "Ramipril 5 mg", status: "active" }],
  labs: [{ code: "2345-7", effective: "2026-10-14" }],
  bundle: '{ "fullUrl": "urn:uuid:7f1c0a52-0001-4a00-8000-000000000001" }',
};
const evalRow = {
  split: "all",
  metric: "pass_k",
  target: ">= 0.9",
  about: "a",
  status: "PASS",
  model: "0.950",
  hits: "19",
  total: "20",
  ci_low: "0.76",
  ci_high: "0.99",
  baseline: "",
};

const good: Record<string, unknown> = {
  models: [
    {
      name: "local/m",
      route: "local",
      role: "default",
      open_weights: "yes",
      maker: "M",
      jurisdiction: "EU",
      retention: "local",
      usd_in: "0",
      usd_out: "0",
      result: "Pass",
      why: "w",
    },
  ],
  evals: [evalRow],
  key: [evalRow],
  review: [
    {
      id: "case-01",
      split: "dev",
      tags: "complete",
      clinical_question: "present",
      current_medication: "present",
      ecg: "missing",
      recent_labs: "present",
      result: "PASS",
      model_misses: "",
      baseline_misses: "10",
    },
  ],
  cases: [
    { id: "case-01", split: "dev", tag: "complete", elements_not_present: "0" },
  ],
  latency: [{ step: "Model call", budget_s: "2.0" }],
  signals: [
    { signal: "PR size", value: "182.5", target: "300", unit: "lines" },
  ],
  openapi: {
    openapi: "3.1.0",
    info: {},
    paths: { "/v1/check": { post: { responses: { "200": {} } } } },
  },
  make: [{ target: "check", help: "The one gate" }],
  cli: {
    options: [
      { command: "refgap check", option: "bundle", default: "", help: "h" },
    ],
    exits: [{ case: "The check ran", code: "0", output: "JSON" }],
    variables: [],
  },
  pulls: { primary: "gemma4:e4b", others: ["qwen3.5:4b"] },
  todos: [
    {
      title: "The project",
      items: [
        { folder: "root", source: "TODO.md", base: ".", item: "An item" },
      ],
    },
  ],
  faq: [{ number: 1, role: "PM", question: "Q?", answer: "A." }],
  notes: { "case-01": note },
  parts: [{ name: "index", label: "Idea", minutes: 3 }],
  architecture: {
    latency_target_s: 2,
    nfr: { table: "| NFR | Target and measured |", sources: ["eval/cost.py"] },
    patterns: "| Pattern | Where |",
    pattern_why: "| Pattern | Why | Decision |",
    sidecar: "The sidecar runs in the app process.",
  },
  data_review: { statuses: ["present"] },
  usage: { tests: "Run `make test`.", api: "Start the API." },
  author: {
    repo: "https://github.com/o/r",
    branch: "main",
    links: [{ name: "GitHub", url: "https://github.com/o/r" }],
  },
};

const files = (data: Record<string, unknown>) =>
  Object.fromEntries(
    Object.entries(data).map(([name, value]) => [`./${name}.json`, value]),
  );

describe("site data loader", () => {
  it("R-S4 loads each dataset of the export when the data is valid", () => {
    const data = loadSiteData(files(good));
    expect(Object.keys(data).sort()).toEqual([...datasetNames].sort());
    expect(data.pulls.primary).toBe("gemma4:e4b");
  });

  it("R-S4 fails the build when a dataset file is missing", () => {
    const rest = Object.fromEntries(
      Object.entries(good).filter(([name]) => name !== "faq"),
    );
    expect(() => loadSiteData(files(rest))).toThrow(
      "site data faq.json is missing",
    );
  });

  it("R-S4 fails the build when a file has no schema", () => {
    expect(() => loadSiteData({ ...files(good), "./old.json": [] })).toThrow(
      "site data has files that no schema checks: ./old.json",
    );
  });

  it("R-S4 fails the build when a dataset is not the right shape", () => {
    expect(() => parseDataset("make", {})).toThrow(
      "make.json is not valid: (root)",
    );
  });

  it("R-S4 fails the build when a note holds a personal identity number with a space", () => {
    expect(() =>
      parseDataset("notes", { "case-02": unmaskedNote["case-02"] }),
    ).toThrow("unmasked personal identity number");
  });

  it("R-S4 fails the build when a medication holds an unmasked personal identity number", () => {
    const [entry] = Object.values(unmaskedNote);
    const bad = {
      "case-01": {
        ...note,
        medications: [{ text: entry?.text ?? "", status: "active" }],
      },
    };
    expect(() => parseDataset("notes", bad)).toThrow(
      "unmasked personal identity number",
    );
  });

  it("R-S4 fails the build when the masked bundle holds an unmasked personal identity number", () => {
    expect(() =>
      parseDataset("notes", { "case-03": unmaskedNote["case-03"] }),
    ).toThrow("the bundle holds an unmasked personal identity number");
  });

  it("R-S4 accepts the resource UUIDs of a masked bundle", () => {
    expect(parseDataset("notes", { "case-01": note })).toEqual({
      "case-01": note,
    });
  });

  it("R-S4 fails the build when the usage text holds an unmasked personal identity number", () => {
    const [entry] = Object.values(unmaskedNote);
    const bad = entry?.text ?? "";
    expect(() => parseDataset("usage", { tests: "t", api: bad })).toThrow(
      "unmasked personal identity number",
    );
  });

  it("R-S4 fails the build when a row has an extra field", () => {
    expect(() =>
      parseDataset("make", [{ target: "check", help: "h", extra: "x" }]),
    ).toThrow("site data make.json is not valid");
  });

  it("R-S4 fails the build when a number field holds text", () => {
    expect(() =>
      parseDataset("signals", [
        { signal: "s", value: "many", target: "300", unit: "lines" },
      ]),
    ).toThrow("0.value");
  });

  it("R-S4 fails the build when a note holds an unmasked personal identity number", () => {
    expect(() => parseDataset("notes", unmaskedNote)).toThrow(
      "unmasked personal identity number",
    );
  });

  it("R-S4 fails the build when a review label is not a known status", () => {
    const row = {
      ...(good.review as Record<string, string>[])[0],
      ecg: "maybe",
    };
    expect(() => parseDataset("review", [row])).toThrow("0.ecg");
  });
});

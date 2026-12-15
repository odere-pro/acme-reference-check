import type { Dataset, SiteData } from "../../schema";

type EvalRow = Dataset<"evals">[number];
const evalRow = (metric: string, extra: Partial<EvalRow>): EvalRow => ({
  split: "all",
  metric,
  target: ">= 0.9",
  about: "a",
  status: "PASS",
  model: "0.950",
  hits: "19",
  total: "20",
  ci_low: "0.76",
  ci_high: "0.99",
  baseline: "",
  ...extra,
});
type ModelRow = Dataset<"models">[number];
const model = (name: string, result: string, why: string): ModelRow => ({
  name,
  route: "local",
  role: "listed",
  open_weights: "yes",
  maker: "Maker A",
  jurisdiction: "EU",
  retention: "local",
  usd_in: "0.25",
  usd_out: "1.5",
  result,
  why,
});

export const siteData: Partial<SiteData> = {
  author: {
    repo: "https://github.com/example/repo",
    branch: "main",
    links: [{ name: "Blog", url: "https://example.org/blog" }],
  },
  key: [
    evalRow("recall_missing", { model: "0.975", hits: "39", total: "40" }),
    evalRow("false_alarms_per_complete", {
      target: "<= 0.2",
      model: "0.000",
      hits: "0",
      baseline: "1.000 = 20 of 20",
    }),
    evalRow("p95_latency_s", { target: "report", model: "1.620" }),
  ],
  evals: [evalRow("cases_pass_all_5_runs", { status: "REPORT" })],
  models: [
    model("local/model-a", "Pass", "19 of 20 stable cases"),
    model("cloud/model-b", "Fail", "6 of 20 stable cases"),
    model("local/model-c", "Too slow", "p95 over the budget"),
  ],
  pulls: { primary: "model-a:4b", others: ["model-c:2b", "model-d:1b"] },
  usage: {
    tests: "| Command | Needs |\n|---|---|\n| `make check` | Nothing more |",
    api: "Send a POST to `/check`. The answer has the status `200`.",
  },
  cli: {
    options: [
      {
        command: "refgap check",
        option: "--checklist",
        default: "src/rules/a.yaml",
        help: "the checklist of the unit",
      },
      { command: "refgap-api", option: "none", default: "", help: "a | b" },
    ],
    exits: [{ case: "A gap", code: "1", output: "The findings" }],
    variables: [
      { variable: "`REFGAP_MODEL`", option: "`--model`", empty: "The default" },
    ],
  },
  make: [{ target: "check", help: "The gate <all>" }],
  parts: [
    { name: "index", label: "Idea", minutes: 3 },
    { name: "faq", label: "FAQ", minutes: 1 },
  ],
  latency: [
    { step: "Mask the text", budget_s: "0.1" },
    { step: "Model call", budget_s: "1.5" },
  ],
  architecture: {
    latency_target_s: 2,
    nfr: {
      table:
        "| NFR | Target and measured |\n|---|---|\n| Latency | Target: 2 s or less. Measured: 1.6 s |",
      sources: ["eval/cost.py", "docs/architecture.md"],
    },
    patterns: "| Pattern | Where |\n|---|---|\n| Gateway | `src/gateway` |",
    pattern_why:
      "| Pattern | Why | Decision |\n|---|---|---|\n| Gateway | One door | ADR |",
    sidecar:
      "The kernel runs in the same process.\n\n## Pipeline\n\nThe steps.\n\n### Fallback path\n\nThe path.",
  },
  signals: [
    { signal: "Lines of a change", value: "120", target: "300", unit: "lines" },
  ],
  review: [
    {
      id: "case-01",
      split: "dev",
      tags: "complete",
      clinical_question: "present",
      current_medication: "present",
      ecg: "present",
      recent_labs: "present",
      result: "PASS",
      model_misses: "",
      baseline_misses: "10",
    },
    {
      id: "case-02",
      split: "test",
      tags: "stated_absent conflict",
      clinical_question: "present",
      current_medication: "conflict",
      ecg: "stated_absent",
      recent_labs: "missing",
      result: "FAIL",
      model_misses: "ecg",
      baseline_misses: "2",
    },
  ],
  notes: {
    "case-01": {
      text: "Referral to cardiology for [NAME-1].",
      medications: [{ text: "Drug A 5 mg", status: "active" }],
      labs: [],
      bundle: '{ "fullUrl": "urn:uuid:7f1c0a52-0001-4a00-8000-000000000001" }',
    },
    "case-02": {
      text: "Short note.",
      medications: [],
      labs: [{ code: "lab-1", effective: "2026-01-02" }],
      bundle: "{}",
    },
  },
  faq: [
    {
      number: 1,
      role: "For users",
      question: "What is `make check`?",
      answer: "The **one** gate.",
    },
    { number: 2, role: "For users", question: "Q two?", answer: "A two." },
    {
      number: 3,
      role: "For reviewers",
      question: "Q three?",
      answer: "A three.",
    },
  ],
  todos: [
    {
      title: "The code",
      items: [
        {
          folder: "src",
          source: "src/TODO.md",
          base: "src",
          item: "Fix the **parser**",
        },
      ],
    },
  ],
  openapi: {
    openapi: "3.1.0",
    paths: {
      "/check": {
        post: {
          requestBody: { content: { "application/fhir+json": {} } },
          responses: { "200": {}, "422": {} },
        },
      },
    },
  },
};

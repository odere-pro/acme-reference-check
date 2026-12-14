import { z } from "astro/zod";

const text = z.string();
const decimal = z.string().regex(/^(\d+(\.\d+)?)?$/);
const status = z.enum([
  "present",
  "missing",
  "unclear",
  "stated_absent",
  "conflict",
  "outdated",
  "draft",
]);
const caseId = z.string().regex(/^case-\d\d$/);
const pnr = /\b(\d{2})?\d{6}[-+ ]?\d{4}\b/;
const masked = text.refine(
  (value) => !pnr.test(value),
  "the text holds an unmasked personal identity number",
);
const uuid =
  /\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b/gi;
const maskedJson = text.refine(
  (value) => !pnr.test(value.replace(uuid, "")),
  "the bundle holds an unmasked personal identity number",
);
const medicationStatus = z.enum([
  "active",
  "completed",
  "entered-in-error",
  "intended",
  "stopped",
  "on-hold",
  "unknown",
  "not-taken",
  "recorded",
]);

const evalRow = z.strictObject({
  split: z.enum(["all", "dev", "test"]),
  metric: text,
  target: text,
  about: text,
  status: z.enum(["PASS", "FAIL", "REPORT", "SKIP", "REVIEW"]),
  model: text,
  hits: decimal,
  total: decimal,
  ci_low: decimal,
  ci_high: decimal,
  baseline: text,
});

export const schemas = {
  models: z.array(
    z.strictObject({
      name: text.min(1),
      route: text,
      role: z.enum(["default", "listed", "record"]),
      open_weights: z.enum(["yes", "no", ""]),
      maker: text,
      jurisdiction: text,
      retention: text,
      usd_in: decimal,
      usd_out: decimal,
      result: text.min(1),
      why: text,
    }),
  ),
  evals: z.array(evalRow).min(1),
  key: z.array(evalRow).min(1),
  review: z.array(
    z.strictObject({
      id: caseId,
      split: z.enum(["dev", "test"]),
      tags: text,
      clinical_question: status,
      current_medication: status,
      ecg: status,
      recent_labs: status,
      result: z.enum(["PASS", "FAIL"]),
      model_misses: text,
      baseline_misses: decimal,
    }),
  ),
  cases: z.array(
    z.strictObject({
      id: caseId,
      split: z.enum(["dev", "test"]),
      tag: text,
      elements_not_present: decimal,
    }),
  ),
  latency: z
    .array(z.strictObject({ step: text.min(1), budget_s: decimal.min(1) }))
    .min(1),
  signals: z.array(
    z.strictObject({
      signal: text.min(1),
      value: decimal.min(1),
      target: decimal.min(1),
      unit: z.enum(["%", "lines"]),
    }),
  ),
  openapi: z.looseObject({
    openapi: text,
    paths: z.record(
      text,
      z.record(
        text,
        z.looseObject({
          requestBody: z
            .looseObject({ content: z.record(text, z.unknown()).optional() })
            .optional(),
          responses: z.record(text, z.unknown()).optional(),
        }),
      ),
    ),
  }),
  make: z
    .array(z.strictObject({ target: text.min(1), help: text.min(1) }))
    .min(1),
  cli: z.strictObject({
    options: z
      .array(
        z.strictObject({
          command: text,
          option: text,
          default: text,
          help: text,
        }),
      )
      .min(1),
    exits: z
      .array(z.strictObject({ case: text, code: decimal.min(1), output: text }))
      .min(1),
    variables: z.array(
      z.strictObject({ variable: text, option: text, empty: text }),
    ),
  }),
  pulls: z.strictObject({ primary: text.min(1), others: z.array(text.min(1)) }),
  todos: z.array(
    z.strictObject({
      title: text.min(1),
      items: z.array(
        z.strictObject({
          folder: text,
          source: text.regex(/TODO\.md$/),
          base: text,
          item: text.min(1),
        }),
      ),
    }),
  ),
  faq: z.array(
    z.strictObject({
      number: z.number().int().positive(),
      role: text,
      question: text,
      answer: text,
    }),
  ),
  notes: z.record(
    caseId,
    z.strictObject({
      text: masked,
      medications: z.array(
        z.strictObject({ text: masked, status: medicationStatus }),
      ),
      labs: z.array(z.strictObject({ code: text, effective: z.iso.date() })),
      bundle: maskedJson.min(1),
    }),
  ),
  parts: z
    .array(
      z.strictObject({
        name: text.regex(/^[\w-]+$/),
        label: text.min(1),
        minutes: z.number().int().positive(),
      }),
    )
    .min(1),
  architecture: z.strictObject({
    latency_target_s: z.number().positive(),
    nfr: z.strictObject({
      table: text.min(1),
      sources: z.array(text.min(1)).min(1),
    }),
    patterns: text.min(1),
    pattern_why: text.min(1),
    sidecar: text.min(1),
  }),
  data_review: z.strictObject({
    statuses: z.array(status).min(1),
  }),
  usage: z.strictObject({ tests: masked.min(1), api: masked.min(1) }),
  author: z.strictObject({
    repo: z.url(),
    branch: text.min(1),
    links: z.array(z.strictObject({ name: text.min(1), url: z.url() })).min(1),
  }),
};

export type DatasetName = keyof typeof schemas;
export type Dataset<K extends DatasetName> = z.infer<(typeof schemas)[K]>;
export type SiteData = { [K in DatasetName]: Dataset<K> };
export const datasetNames = Object.keys(schemas) as DatasetName[];

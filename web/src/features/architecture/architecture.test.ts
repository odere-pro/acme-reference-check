import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import type { Dataset } from "../../data/schema";
import type { UiNode } from "../../lib/nodes";
import { repoRoot } from "../../lib/repo-files";
import { html } from "../../lib/test-html";
import { diagram, figureLinks } from "./diagrams";
import { latencyBars, latencyProps } from "./latency";
import { markNfr } from "./nfr";

const SVG = `<svg viewBox="0 0 10 10" xmlns="http://www.w3.org/2000/svg"><title>Data flow</title><defs><marker id="arrow"><path d="M0 0"/></marker></defs><path d="M1 1" stroke-width="2" marker-end="url(#arrow)"/><text text-anchor="middle">A</text></svg>`;
const p95 = {
  split: "all",
  metric: "p95_latency_s",
  target: "report",
  about: "a",
  status: "REPORT",
  model: "2.004",
  hits: "",
  total: "",
  ci_low: "",
  ci_high: "",
  baseline: "",
} as Dataset<"key">[number];

describe("architecture", () => {
  it("R-S4 gives each diagram its own ids and keeps the SVG attribute names", () => {
    const found = diagram("data-flow", SVG);
    expect(found.id).toBe("figure-data-flow");
    expect(found.caption).toBe("Data flow");
    const out = html(found.nodes);
    expect(out).toContain('<marker id="data-flow-arrow">');
    expect(out).toContain('marker-end="url(#data-flow-arrow)"');
    expect(out).toContain('stroke-width="2"');
    expect(out).toContain('text-anchor="middle"');
    expect(out).toContain('viewBox="0 0 10 10"');
  });

  it("R-S4 refuses a diagram with an element that the site does not allow", () => {
    expect(() =>
      diagram("bad", "<svg><foreignObject></foreignObject></svg>"),
    ).toThrow("does not allow");
  });

  it("R-S4 maps each diagram of docs/diagrams with a title", () => {
    const folder = join(repoRoot(), "docs", "diagrams");
    const names = readdirSync(folder).filter((file) => file.endsWith(".svg"));
    expect(names.length).toBeGreaterThan(0);
    for (const file of names) {
      const name = file.replace(/\.svg$/, "");
      const found = diagram(name, readFileSync(join(folder, file), "utf8"));
      expect(found.caption).not.toBe(name);
      expect(found.nodes.length).toBeGreaterThan(0);
    }
  });

  it("R-S4 uses the name when a diagram has no title", () => {
    expect(diagram("plain", "<svg></svg>").caption).toBe("plain");
  });

  it("R-S4 links a diagram of the sidecar text to its figure, so the page shows it one time", () => {
    const text: UiNode = { type: "text", value: "Steps." };
    const list: UiNode = {
      type: "element",
      tag: "li",
      attrs: {},
      children: [{ type: "widget", name: "diagram", arg: "ci-cd" }],
    };
    const nodes: UiNode[] = [
      text,
      {
        type: "widget",
        name: "diagram",
        arg: "data-flow",
        caption: "Data flow",
      },
      { type: "widget", name: "nfr", arg: "" },
      list,
    ];
    const link = (name: string, label: string): UiNode => ({
      type: "element",
      tag: "p",
      attrs: {},
      children: [
        { type: "text", value: "Diagram: " },
        {
          type: "element",
          tag: "a",
          attrs: { href: `#figure-${name}` },
          children: [{ type: "text", value: label }],
        },
      ],
    });
    expect(figureLinks(nodes)).toEqual([
      text,
      link("data-flow", "Data flow"),
      { type: "widget", name: "nfr", arg: "" },
      { ...list, children: [link("ci-cd", "ci-cd")] },
    ]);
  });

  it("R-S4 maps the latency budget, the target and the measured p95", () => {
    const rows = [
      { step: "Sign hook", budget_s: "0.05" },
      { step: "Model call", budget_s: "1.50" },
    ];
    expect(latencyProps(rows, [p95], 2)).toEqual({
      steps: [
        { label: "Sign hook", seconds: 0.05 },
        { label: "Model call", seconds: 1.5 },
      ],
      target: 2,
      measured: 2.004,
      modelBudget: 1.5,
    });
    expect(latencyBars(latencyProps(rows, [p95], 2))).toEqual({
      steps: [
        { label: "Sign hook, 0.05 s", value: 0.05 },
        { label: "Model call, 1.5 s", value: 1.5 },
      ],
      unit: "s",
      measured: "Model call, measured p95, 2.004 s",
      target: "Target 2 s",
      targetTop: expect.stringMatching(/^\d+(\.\d+)?%$/),
    });
    expect(() =>
      latencyProps([{ step: "Sign hook", budget_s: "1" }], [p95], 2),
    ).toThrow("no model step");
    expect(() => latencyProps(rows, [], 2)).toThrow("no p95 latency");
  });

  it("R-S4 marks the target and the measured value in each NFR cell", () => {
    const cell = (value: string): UiNode => ({
      type: "element",
      tag: "td",
      attrs: {},
      children: [{ type: "text", value }],
    });
    const nodes: UiNode[] = [
      {
        type: "element",
        tag: "tr",
        attrs: {},
        children: [
          cell("Target: 2 s or less. Measured: 1.8 s"),
          cell("Latency"),
          {
            type: "element",
            tag: "td",
            attrs: {},
            children: [
              {
                type: "element",
                tag: "code",
                attrs: {},
                children: [{ type: "text", value: "Target: a" }],
              },
              { type: "text", value: "Target: b. Measured: c" },
              { type: "text", value: "Target: d" },
            ],
          },
        ],
      },
      { type: "text", value: "Target: x" },
      { type: "widget", name: "nfr", arg: "" },
    ];
    expect(html(markNfr(nodes))).toBe(
      "<tr><td><strong>Target:</strong> 2 s or less.<br></br><strong>Measured:</strong> 1.8 s</td><td>Latency</td><td><code>Target: a</code><strong>Target:</strong> b.<br></br><strong>Measured:</strong> cTarget: d</td></tr>Target: x{{nfr}}",
    );
  });
});

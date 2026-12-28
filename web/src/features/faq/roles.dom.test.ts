import { describe, expect, it } from "vitest";
import { bindRoles } from "./roles";

type Build = (
  tag: string,
  attrs?: Record<string, string>,
  ...children: (Node | string)[]
) => HTMLElement;

const builder =
  (doc: Document): Build =>
  (tag, attrs = {}, ...children) => {
    const node = doc.createElement(tag);
    for (const [name, value] of Object.entries(attrs))
      node.setAttribute(name, value);
    node.append(...children);
    return node;
  };

const chip = (el: Build, role: string, ...label: (Node | string)[]) =>
  el("button", { "data-role": role, "aria-pressed": String(!role) }, ...label);

const question = (el: Build, n: number, role: string) =>
  el("div", { class: "qa", id: `q${n}`, "data-role": role });

function page(content: (el: Build) => Node[]): Document {
  const doc = document.implementation.createHTMLDocument("");
  doc.body.append(...content(builder(doc)));
  return doc;
}

const full = (el: Build): Node[] => [
  el(
    "nav",
    { class: "ui-toc" },
    el(
      "ul",
      {},
      el("li", {}, el("a", { href: "#gp" }, "GP")),
      el("li", {}, el("a", { href: "#lead" }, "Tech lead")),
    ),
  ),
  el(
    "div",
    { "data-faq-roles": "", hidden: "" },
    chip(el, "", "All"),
    chip(el, "1", el("span", {}, "GP")),
    chip(el, "2", "Tech lead"),
    el("p", {
      role: "status",
      "data-template": "{shown} of {total} questions",
    }),
  ),
  el(
    "section",
    { "data-section": "", id: "gp" },
    question(el, 1, "1"),
    question(el, 2, "1"),
  ),
  el("section", { "data-section": "", id: "lead" }, question(el, 3, "2")),
  el("a", { id: "out", href: "#q3" }, "Q3"),
  el("a", { id: "other", href: "#gp" }, "GP"),
];

const state = (doc: Document) => ({
  pressed: [...doc.querySelectorAll("button[data-role]")].map((button) =>
    button.getAttribute("aria-pressed"),
  ),
  hidden: [...doc.querySelectorAll("section")].map((block) => block.hidden),
  links: [...doc.querySelectorAll("li")].map((row) => row.hidden),
  status: doc.querySelector("[role=status]")?.textContent,
});

describe("FAQ role chips", () => {
  it("R-S4 shows the questions of one role, and all roles again", () => {
    const doc = page(full);
    bindRoles(doc);
    expect(doc.querySelector<HTMLElement>("[data-faq-roles]")?.hidden).toBe(
      false,
    );
    doc.querySelector<HTMLElement>('[data-role="1"] span')?.click();
    expect(state(doc)).toEqual({
      pressed: ["false", "true", "false"],
      hidden: [false, true],
      links: [false, true],
      status: "2 of 3 questions",
    });
    doc.querySelector<HTMLElement>('[data-role=""]')?.click();
    expect(state(doc)).toEqual({
      pressed: ["true", "false", "false"],
      hidden: [false, false],
      links: [false, false],
      status: "3 of 3 questions",
    });
  });

  it("R-S4 shows all roles when a link goes to a hidden question", () => {
    const doc = page(full);
    bindRoles(doc);
    doc.querySelector<HTMLElement>('[data-role="1"]')?.click();
    doc.querySelector<HTMLElement>("#other")?.click();
    expect(state(doc).hidden).toEqual([false, true]);
    doc.querySelector<HTMLElement>("#out")?.click();
    expect(state(doc).hidden).toEqual([false, false]);
    expect(state(doc).pressed).toEqual(["true", "false", "false"]);
  });

  it("R-S4 hides a question alone when it is not in a section, and does nothing on a page with no chips", () => {
    const doc = page((el) => [
      el(
        "div",
        { "data-faq-roles": "", hidden: "" },
        chip(el, "", "All"),
        chip(el, "2", "Tech lead"),
      ),
      question(el, 1, "1"),
      question(el, 2, "2"),
    ]);
    bindRoles(doc);
    doc.querySelector<HTMLElement>('[data-role="2"]')?.click();
    expect(
      [...doc.querySelectorAll<HTMLElement>(".qa")].map((item) => item.hidden),
    ).toEqual([true, false]);
    const empty = page((el) => [el("p", {}, "x")]);
    expect(() => bindRoles(empty)).not.toThrow();
  });
});

import { describe, expect, it } from "vitest";
import { bindScrollspy } from "./scrollspy.ts";

function page() {
  document.body.replaceChildren();
  const nav = document.createElement("nav");
  const main = document.createElement("main");
  for (const n of ["1", "2"]) {
    const link = document.createElement("a");
    link.dataset.partLink = n;
    nav.append(link);
    const toc = document.createElement("nav");
    toc.dataset.toc = n;
    const a = document.createElement("a");
    a.href = `#s${n}`;
    toc.append(a);
    nav.append(toc);
    const part = document.createElement("section");
    part.dataset.part = n;
    part.id = `p${n}`;
    const section = document.createElement("section");
    section.dataset.section = "";
    section.id = `s${n}`;
    part.append(section);
    if (n === "2") {
      const below = { top: 5000 } as DOMRect;
      part.getBoundingClientRect = () => below;
      section.getBoundingClientRect = () => below;
    }
    main.append(part);
  }
  const counter = document.createElement("p");
  counter.dataset.uiCounter = "";
  counter.dataset.text = "Part {part} of {total}";
  document.body.append(nav, main, counter);
  return nav;
}

describe("scrollspy binder", () => {
  it("R-S6 marks the first part as current, hides the other list and stops after unbind", () => {
    const nav = page();
    const stop = bindScrollspy(document, window);
    const links = [...nav.querySelectorAll("[data-part-link]")];
    expect(links.map((a) => a.hasAttribute("aria-current"))).toEqual([
      true,
      false,
    ]);
    const tocs = [...nav.querySelectorAll<HTMLElement>("[data-toc]")];
    expect(tocs.map((t) => t.hidden)).toEqual([false, true]);
    expect(document.querySelector("[data-ui-counter]")?.textContent).toBe(
      "Part 1 of 2",
    );
    window.dispatchEvent(new Event("scroll"));
    window.dispatchEvent(new Event("resize"));
    stop();
  });

  it("R-S6 marks the section in view and writes it into the address", async () => {
    const nav = page();
    const line = { top: -100 } as DOMRect;
    const first = document.getElementById("s1");
    const part = document.getElementById("p1");
    if (first) first.getBoundingClientRect = () => line;
    if (part) part.getBoundingClientRect = () => line;
    Object.defineProperty(window, "scrollY", { value: 50, configurable: true });
    const stop = bindScrollspy(document, window);
    expect(
      nav
        .querySelector('[data-toc] a[href="#s1"]')
        ?.getAttribute("aria-current"),
    ).toBe("location");
    expect(window.location.hash).toBe("#s1");
    window.dispatchEvent(new Event("scroll"));
    window.dispatchEvent(new Event("scroll"));
    await new Promise((resolve) => requestAnimationFrame(resolve));
    stop();
    Object.defineProperty(window, "scrollY", { value: 0, configurable: true });
  });

  it("R-S6 does nothing on a page with no parts", () => {
    document.body.replaceChildren();
    const counter = document.createElement("p");
    counter.dataset.uiCounter = "";
    document.body.append(counter);
    bindScrollspy(document, window)();
    expect(counter.textContent).toBe("");
  });
});

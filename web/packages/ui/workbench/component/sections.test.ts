import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import Badge from "../../components/Badge/Badge.astro";
import type { RegistryEntry } from "../registry.ts";
import Behaviour from "./Behaviour.astro";
import PropsTable from "./PropsTable.astro";
import SiteUse from "./SiteUse.astro";
import States from "./States.astro";

const container = await AstroContainer.create();
const parse = (html: string) =>
  new new Window().DOMParser().parseFromString(html, "text/html");
const render = async (view: typeof States, entry: RegistryEntry) =>
  parse(await container.renderToString(view, { props: { entry } }));

const entry = (kind: RegistryEntry["kind"], types?: string): RegistryEntry => ({
  name: "Badge",
  kind,
  component: Badge,
  fixtures: {
    long: { label: "LONG" },
    warn: { label: "WARN" },
    default: { label: "PASS" },
  },
  ...(types === undefined ? {} : { types }),
});

describe("workbench component sections", () => {
  it("R-S6 shows the props table with its caption and one row for each prop", async () => {
    const doc = await render(
      PropsTable,
      entry("component", "export type Props = { label: string };"),
    );
    expect(doc.querySelector("caption")?.textContent).toBe(
      "The props of Badge, from Badge.types.ts",
    );
    expect(doc.querySelectorAll("tbody tr").length).toBe(1);
  });

  it("R-S6 says that no prop is found when the folder has no types file", async () => {
    const doc = await render(PropsTable, entry("component"));
    expect(doc.querySelector("table")).toBeNull();
    expect(doc.querySelector("p")?.textContent).toContain("no prop");
  });

  it("R-S6 renders each fixture of a component in its state group, in order", async () => {
    const doc = await render(States, entry("component"));
    expect(
      [...doc.querySelectorAll("section")].map((section) => section.id),
    ).toEqual(["state-default", "state-variants", "state-long"]);
    expect(doc.querySelector("#fixture-warn")?.textContent).toContain("WARN");
    expect(doc.querySelector("#fixture-warn a")?.getAttribute("href")).toBe(
      "warn/",
    );
  });

  it("R-S6 names the fixtures of a layout and does not render the layout", async () => {
    const doc = await render(States, entry("layout"));
    expect(doc.querySelector("#fixture-long")?.textContent).toContain(
      "A layout makes a full page.",
    );
    expect(doc.body.textContent).not.toContain("LONG");
  });

  it("R-S6 shows the behaviour row and the keyboard table of a component", async () => {
    const doc = parse(
      await container.renderToString(Behaviour, {
        props: { name: "ModeSwitch" },
      }),
    );
    const cells = [...doc.querySelectorAll("#behaviour td")].map(
      (cell) => cell.textContent,
    );
    expect(cells[0]).toBe("mode.ts");
    expect(
      [...doc.querySelectorAll("#keyboard tbody tr td:first-child")].map(
        (cell) => cell.textContent,
      ),
    ).toEqual(["Enter, Space", "T"]);
    expect(doc.querySelector("#keyboard caption")?.textContent).toBe(
      "The keys that ModeSwitch handles",
    );
  });

  it("R-S6 says that a component uses no behaviour and handles no key", async () => {
    const doc = parse(
      await container.renderToString(Behaviour, { props: { name: "Badge" } }),
    );
    expect(doc.querySelector("#behaviour p")?.textContent).toBe(
      "Badge uses no behaviour.",
    );
    expect(doc.querySelector("#keyboard p")?.textContent).toBe(
      "Badge handles no key of its own.",
    );
  });

  it("R-S6 lists the site files that import a component, or says that none does", async () => {
    const used = parse(
      await container.renderToString(SiteUse, {
        props: { name: "Badge", files: ["src/pages/index.astro"] },
      }),
    );
    expect(used.querySelector("#site li")?.textContent).toBe(
      "src/pages/index.astro",
    );
    const unused = parse(
      await container.renderToString(SiteUse, {
        props: { name: "Lead", files: [] },
      }),
    );
    expect(unused.querySelector("#site p")?.textContent).toBe(
      "No file of the site imports Lead.",
    );
  });
});

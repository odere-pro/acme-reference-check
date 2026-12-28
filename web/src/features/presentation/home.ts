import { readFileSync } from "node:fs";
import { join } from "node:path";
import { siteData } from "../../data";
import type { UiNode } from "../../lib/nodes";
import { repoRoot } from "../../lib/repo-files";
import { markWidgets, partText } from "../../lib/segments";
import { sidecarNodes } from "../architecture/nodes";
import { faqNodes } from "../faq/nodes";
import { markdownNodes, PARTS_BASE } from "./markdown";

export type HomeSection = { id: string; label: string; nodes: UiNode[] };
export type HomePart = {
  id: string;
  source: string;
  number: string;
  label: string;
  kicker: string;
  title: string;
  lead: string;
  intro: UiNode[];
  sections: HomeSection[];
};

const SECTION_WIDGETS: Record<string, () => Promise<UiNode[]>> = {
  faq: faqNodes,
  sidecar: sidecarNodes,
};

export function textOf(nodes: UiNode[]): string {
  return nodes
    .map((node) =>
      node.type === "text"
        ? node.value
        : node.type === "element"
          ? textOf(node.children)
          : "",
    )
    .join("");
}

export function unique(text: string, seen: Set<string>): string {
  const base =
    text
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-|-$/g, "") || "section";
  let name = base;
  for (let count = 2; seen.has(name); count++) name = `${base}-${count}`;
  seen.add(name);
  return name;
}

export const anchorLabel = (title: string): string => `Link to: ${title}`;

function withIds(node: UiNode, seen: Set<string>): UiNode {
  if (node.type !== "element") return node;
  const children = node.children.map((child) => withIds(child, seen));
  if (!/^h[34]$/.test(node.tag)) return { ...node, children };
  const title = textOf(node.children);
  const id = unique(title, seen);
  const link: UiNode[] =
    node.tag === "h3"
      ? [
          { type: "text", value: " " },
          {
            type: "element",
            tag: "a",
            attrs: {
              class: "anchor",
              href: `#${id}`,
              "aria-label": anchorLabel(title),
            },
            children: [{ type: "text", value: "#" }],
          },
        ]
      : [];
  return {
    ...node,
    attrs: { ...node.attrs, id },
    children: [...children, ...link],
  };
}

export function sectionsOf(
  nodes: UiNode[],
  seen: Set<string>,
): { intro: UiNode[]; sections: HomeSection[] } {
  const intro: UiNode[] = [];
  const sections: HomeSection[] = [];
  for (const node of nodes) {
    if (node.type === "element" && node.tag === "h2") {
      const title = textOf(node.children);
      sections.push({ id: unique(title, seen), label: title, nodes: [] });
    } else (sections.at(-1)?.nodes ?? intro).push(withIds(node, seen));
  }
  return { intro, sections };
}

async function expand(nodes: UiNode[]): Promise<UiNode[]> {
  const out: UiNode[] = [];
  for (const node of nodes) {
    const nodesOf = node.type === "widget" && SECTION_WIDGETS[node.name];
    out.push(...(nodesOf ? await nodesOf() : [node]));
  }
  return out;
}

const LOOKUP = new Set(["docs", "faq", "data"]);

const readPart = (name: string): string =>
  readFileSync(join(repoRoot(), PARTS_BASE, `${name}.md`), "utf8");

export async function homeParts(read = readPart): Promise<HomePart[]> {
  const seen = new Set<string>();
  const out: HomePart[] = [];
  for (const [at, part] of siteData.parts.entries()) {
    const { title, lead, body } = partText(read(part.name));
    const nodes = await expand(
      await markdownNodes(markWidgets(body), PARTS_BASE),
    );
    const id = unique(`part ${part.label}`, seen);
    const number = String(at + 1);
    const time = LOOKUP.has(part.name) ? "" : ` · ${part.minutes} min`;
    out.push({
      id,
      source: `${PARTS_BASE}/${part.name}.md`,
      number,
      label: `${number} ${part.label}${time}`,
      kicker: `${number} · ${part.label}${time}`,
      title,
      lead,
      ...sectionsOf(nodes, seen),
    });
  }
  return out;
}

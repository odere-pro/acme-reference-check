import type { SearchDialogProps } from "@odere-pro/ui-components-kit-core";
import type { Dataset } from "../../data/schema";
import type { UiNode } from "../../lib/nodes";
import { questionId } from "../faq/faq";
import type { HomePart } from "../presentation/home";

export type SearchGroup = SearchDialogProps["groups"][number];
type Item = SearchGroup["items"][number];
type Mark = { id: string; label: string };
export type SearchData = {
  make: Dataset<"make">;
  faq: Dataset<"faq">;
  review: Dataset<"review">;
};

export const FILTERS = [
  { value: "", label: "All" },
  { value: "section", label: "Sections" },
  { value: "target", label: "Make targets" },
  { value: "question", label: "Questions" },
  { value: "case", label: "Cases" },
];
export const ICONS = {
  section: "text_align_left",
  target: "window_console",
  question: "question_circle",
  case: "document",
};
const MAKE_WIDGET = "make";

const textOf = (nodes: UiNode[]): string =>
  nodes
    .map((node) =>
      node.type === "text"
        ? node.value
        : node.type === "element" && node.tag !== "a"
          ? textOf(node.children)
          : "",
    )
    .join("")
    .trim();

function marks(
  nodes: UiNode[],
  home: Mark,
  widgets: Map<string, Mark>,
): Mark[] {
  const out: Mark[] = [];
  let last = home;
  for (const node of nodes) {
    if (node.type === "widget") widgets.set(node.name, last);
    if (node.type !== "element") continue;
    const id = node.attrs["id"];
    if (node.tag === "h3" && typeof id === "string") {
      last = { id, label: textOf(node.children) };
      out.push(last);
    } else out.push(...marks(node.children, last, widgets));
  }
  return out;
}

export function searchGroups(
  parts: HomePart[],
  data: SearchData,
): SearchGroup[] {
  const widgets = new Map<string, Mark>();
  const link = (mark: Mark, context: string): Item => ({
    label: mark.label,
    href: `#${mark.id}`,
    context,
    filter: "section",
    icon: ICONS.section,
  });
  const sections = parts.flatMap((part) => [
    link({ id: part.id, label: part.title }, `Part ${part.number}`),
    ...part.sections.flatMap((section) => [
      link(section, part.title),
      ...marks(section.nodes, section, widgets).map((mark) =>
        link(mark, section.label),
      ),
    ]),
  ]);
  const home = widgets.get(MAKE_WIDGET);
  const targets = data.make.map((row): Item => ({
    label: `make ${row.target}`,
    ...(home === undefined ? {} : { href: `#${home.id}` }),
    context: row.help,
    filter: "target",
    icon: ICONS.target,
  }));
  const questions = data.faq.map((row): Item => ({
    label: row.question.replaceAll("`", ""),
    href: `#${questionId(row.number)}`,
    context: row.role,
    endText: `Q${row.number}`,
    filter: "question",
    icon: ICONS.question,
  }));
  const cases = data.review.map((row): Item => ({
    label: row.id,
    href: `#${row.id}`,
    context: [row.split, row.tags].filter(Boolean).join(", "),
    endText: row.result,
    filter: "case",
    icon: ICONS.case,
  }));
  return [
    { label: "Sections", items: sections },
    { label: "Make targets", items: targets },
    { label: "Questions", items: questions },
    { label: "Cases", items: cases },
  ].filter((group) => group.items.length > 0);
}

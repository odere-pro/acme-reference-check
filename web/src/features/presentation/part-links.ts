import type { UiNode } from "../../lib/nodes";
import { type HomePart, textOf } from "./home";

export type MenuItem = { id: string; label: string };

export const nameOf = (part: HomePart): string =>
  part.label.replace(/^\d+ /, "").replace(/ · \d+ min$/, "");

function heads(nodes: UiNode[]): MenuItem[] {
  return nodes.flatMap((node) => {
    if (node.type !== "element") return [];
    const id = node.attrs["id"];
    if (node.tag !== "h3" || typeof id !== "string")
      return heads(node.children);
    const own = node.children.filter(
      (child) => !(child.type === "element" && child.tag === "a"),
    );
    return [{ id, label: textOf(own).trim() }];
  });
}

export const menuOf = (part: HomePart): (MenuItem & { items: MenuItem[] })[] =>
  part.sections.map((section, at) => ({
    id: section.id,
    label: `${part.number}.${at + 1} ${section.label}`,
    items: heads(section.nodes),
  }));

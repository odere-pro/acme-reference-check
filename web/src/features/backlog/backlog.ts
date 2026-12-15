import type { Dataset } from "../../data/schema";

export type BacklogItem = {
  label: string;
  source: string;
  base: string;
  markdown: string;
};
export type BacklogGroup = { title: string; items: BacklogItem[] };

export function backlog(todos: Dataset<"todos">): BacklogGroup[] {
  return todos.map((group) => ({
    title: group.title,
    items: group.items.map((item) => ({
      label: item.folder,
      source: item.source,
      base: item.base,
      markdown: item.item,
    })),
  }));
}

export function openCount(groups: BacklogGroup[]): number {
  return groups.reduce((sum, group) => sum + group.items.length, 0);
}

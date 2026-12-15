import type { Cell, Table } from "./reference";

const escaped = (text: string): string => text.replace(/([|<\\])/g, "\\$1");

function cellText(cell: Cell): string {
  if (cell.kind === "code") return `\`${cell.text.replace(/\|/g, "\\|")}\``;
  if (cell.kind === "markdown") return cell.text.replace(/\|/g, "\\|");
  return escaped(cell.text);
}

export function tableMarkdown(table: Table): string {
  const line = (cells: string[]) => `| ${cells.join(" | ")} |`;
  const rule = table.align.map((a) => (a === "right" ? "---:" : "---"));
  return [
    line(table.head.map(escaped)),
    line(rule),
    ...table.rows.map((row) => line(row.map(cellText))),
  ].join("\n");
}

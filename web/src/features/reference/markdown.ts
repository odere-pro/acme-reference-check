import type { Cell, Table } from "./reference";

const escaped = (text: string): string => text.replace(/([|<\\])/g, "\\$1");

function cellText(cell: Cell): string {
  if (cell.kind === "code") {
    const body = cell.text.replace(/\|/g, "\\|");
    return body.includes("`") ? `\`\` ${body} \`\`` : `\`${body}\``;
  }
  if (cell.kind === "markdown")
    return cell.text.replace(/\|/g, "\\|").replace(/</g, "\\<");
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

export const fenced = (language: "bash" | "json", text: string): string =>
  `\`\`\`${language}\n${text}\n\`\`\``;

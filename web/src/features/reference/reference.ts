import type { Dataset } from "../../data/schema";

export type Cell = { text: string; kind: "text" | "code" | "markdown" };
export type Table = {
  head: string[];
  align: ("left" | "right")[];
  rows: Cell[][];
};
export type ApiTable = Table & { openapi: string; source: string };

const plain = (text: string): Cell => ({ text, kind: "text" });
const code = (text: string): Cell => ({ text, kind: "code" });
const markdown = (text: string): Cell => ({ text, kind: "markdown" });
const left = (head: string[]): Table["align"] => head.map(() => "left");

export function apiTable(schema: Dataset<"openapi">): ApiTable {
  const head = ["Endpoint", "What it does", "Status codes"];
  const rows = Object.entries(schema.paths).flatMap(([path, methods]) =>
    Object.entries(methods).map(([method, op]) => {
      const media = Object.entries(op.requestBody?.content ?? {})
        .filter(([, body]) => body["x-refused"] !== true)
        .map(([name]) => `\`${name}\``);
      const body = media.length > 0 ? `. Body: ${media.join(" or ")}` : "";
      return [
        code(`${method.toUpperCase()} ${path}`),
        markdown(`${op.summary}${body}`),
        markdown(
          Object.keys(op.responses ?? {})
            .map((status) => `\`${status}\``)
            .join(" "),
        ),
      ];
    }),
  );
  return {
    head,
    align: left(head),
    rows,
    openapi: schema.openapi,
    source: "openapi.json",
  };
}

export function cliTable(cli: Dataset<"cli">): Table {
  const head = ["Command", "Default", "What it is"];
  const option = (name: string): string =>
    name === "none" ? "" : name.startsWith("-") ? ` ${name}` : ` <${name}>`;
  return {
    head,
    align: left(head),
    rows: cli.options.map((row) => [
      code(`${row.command}${option(row.option)}`),
      row.default ? code(row.default) : plain(""),
      markdown(row.help),
    ]),
  };
}

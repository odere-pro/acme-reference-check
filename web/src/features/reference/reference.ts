import type { Dataset } from "../../data/schema";

export type Cell = { text: string; code: boolean };
export type Table = { head: string[]; rows: Cell[][] };

const plain = (text: string): Cell => ({ text, code: false });
const code = (text: string): Cell => ({ text, code: true });

export function apiTable(schema: Dataset<"openapi">): Table {
  const rows = Object.entries(schema.paths).flatMap(([path, methods]) =>
    Object.entries(methods).map(([method, op]) => {
      const body = op["requestBody"] as
        { content?: Record<string, unknown> } | undefined;
      const media = Object.keys(body?.content ?? {});
      return [
        plain(method.toUpperCase()),
        code(path),
        media.length > 0 ? code(media.join(", ")) : plain("none"),
        plain(Object.keys(op.responses ?? {}).join(", ")),
      ];
    }),
  );
  return {
    head: ["Method", "Path", "Body media types", "Status codes"],
    rows,
  };
}

export function cliTable(cli: Dataset<"cli">): Table {
  return {
    head: ["Command", "Option", "Default", "What it is"],
    rows: cli.options.map((row) => [
      code(row.command),
      row.option === "none" ? plain("none") : code(row.option),
      row.default ? code(row.default) : plain(""),
      plain(row.help),
    ]),
  };
}

export function exitTable(cli: Dataset<"cli">): Table {
  return {
    head: ["Case", "Exit code", "Output"],
    rows: cli.exits.map((row) => [
      plain(row.case),
      code(row.code),
      plain(row.output),
    ]),
  };
}

export function makeTable(make: Dataset<"make">): Table {
  return {
    head: ["Target", "What it does"],
    rows: make.map((row) => [code(`make ${row.target}`), plain(row.help)]),
  };
}

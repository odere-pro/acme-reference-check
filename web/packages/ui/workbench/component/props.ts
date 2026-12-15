import type { RegistryEntry } from "../registry.ts";
import { readProps } from "./read-props.ts";

const LIMIT = 40;

export const shown = (value: unknown) => {
  const text = JSON.stringify(value) ?? "";
  return text.length > LIMIT ? `${text.slice(0, LIMIT - 2)}…` : text;
};

export const propRows = (
  entry: Pick<RegistryEntry, "types" | "fixtures">,
): string[][] => {
  const base = (entry.fixtures.default ?? {}) as Record<string, unknown>;
  return readProps(entry.types ?? "").map((prop) => [
    prop.name,
    prop.type,
    prop.optional ? "yes" : "no",
    shown(base[prop.name]),
  ]);
};

import type { Tree } from "./build.ts";

const channel = (value: number): number => {
  const c = value / 255;
  return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
};

export const long = (hex: string): string =>
  hex.length === 4 ? `#${[...hex.slice(1)].map((c) => c + c).join("")}` : hex;

const luminance = (hex: string): number => {
  const [r = 0, g = 0, b = 0] = [1, 3, 5].map((i) =>
    channel(Number.parseInt(long(hex).slice(i, i + 2), 16)),
  );
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};

export const AA = 4.5;

const TEXT = [
  "text",
  "muted",
  "accent",
  "link",
  "pass",
  "fail",
  "warn",
  "neutral",
];

const GROUNDS = ["bg", "surface", "raised"];

export const PAIRS: [string, string][] = [
  ...TEXT.flatMap((text) =>
    GROUNDS.map((ground): [string, string] => [text, ground]),
  ),
  ["on-bar", "done"],
  ["surface", "accent"],
];

export function contrast(a: string, b: string): number {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return ((hi ?? 0) + 0.05) / ((lo ?? 0) + 0.05);
}

export function modeColours(
  tokens: Tree,
  mode: string,
): Record<string, string> {
  const colour = ((tokens[mode] as Tree | undefined)?.color ?? {}) as Tree;
  const flat = Object.entries(colour).filter(
    ([, node]) => typeof node === "object" && node !== null && "$value" in node,
  );
  return Object.fromEntries(
    flat.map(([key, node]) => [
      key,
      String((node as { $value: unknown }).$value),
    ]),
  );
}

export function contrastFailures(tokens: Tree): string[] {
  return ["mode-dark", "mode-light"].flatMap((mode) => {
    const colours = modeColours(tokens, mode);
    return PAIRS.filter(
      ([a, b]) => !(contrast(colours[a] ?? "", colours[b] ?? "") >= AA),
    ).map(([a, b]) => `${mode}: ${a} on ${b}`);
  });
}

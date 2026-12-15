import { cssName, flatten, type Tree } from "../../tokens/build.ts";
import { AA, contrast, modeColours, PAIRS } from "../../tokens/contrast.ts";

export type Swatch = { name: string; value: string; className: string };
export type Group = { id: string; swatches: Swatch[] };
export type Check = {
  text: string;
  ground: string;
  ratio: number;
  pass: boolean;
};

const PREFIX = cssName("");

export const modeSets = (tokens: Tree): string[] =>
  Object.keys(tokens).filter((set) => set.startsWith("mode-"));

export const groups = (tokens: Tree): Group[] =>
  ["core", ...modeSets(tokens)].map((set) => {
    const id = set.replace(/^mode-/, "");
    const color = ((tokens[set] as Tree | undefined)?.color ?? {}) as Tree;
    return {
      id,
      swatches: flatten({ color }).map(([name, value]) => ({
        name,
        value,
        className: `swatch-${id}-${name.slice(PREFIX.length)}`,
      })),
    };
  });

export const checks = (tokens: Tree, set: string): Check[] => {
  const colours = modeColours(tokens, set);
  return PAIRS.map(([text, ground]) => {
    const ratio = contrast(colours[text] ?? "", colours[ground] ?? "");
    return { text, ground, ratio, pass: ratio >= AA };
  });
};

export const ratioText = (ratio: number): string =>
  Number.isFinite(ratio) ? `${ratio.toFixed(2)}:1` : "n/a";

export const swatchesCss = (tokens: Tree): string =>
  groups(tokens)
    .flatMap((group) => group.swatches)
    .map(
      ({ className, value }) =>
        `.${className} {\n  background-color: ${value};\n}\n`,
    )
    .join("\n");

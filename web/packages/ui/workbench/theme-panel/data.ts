import { flatten, type Tree } from "../../tokens/build.ts";
import { modeColours } from "../../tokens/contrast.ts";

export type Mode = "dark" | "light";

export type PanelData = {
  modes: Record<Mode, Record<string, string>>;
  space: Record<string, string>;
  radius: Record<string, string>;
  tokens: Tree;
};

const scale = (tokens: Tree, name: string): Record<string, string> => {
  const core = (tokens.core ?? {}) as Tree;
  return Object.fromEntries(flatten({ [name]: core[name] ?? {} } as Tree));
};

export const panelData = (tokens: Tree): PanelData => ({
  modes: {
    dark: modeColours(tokens, "mode-dark"),
    light: modeColours(tokens, "mode-light"),
  },
  space: scale(tokens, "space"),
  radius: scale(tokens, "radius"),
  tokens,
});

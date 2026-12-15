import type { Props } from "./ModeSwitch.types.ts";

export const fixtures: Record<string, Props> = {
  default: {
    dark: "◐ Dark",
    light: "◑ Light",
    toDark: "Switch to dark mode",
    toLight: "Switch to light mode",
  },
  otherKey: {
    dark: "Dark",
    light: "Light",
    toDark: "Use dark",
    toLight: "Use light",
    shortcut: "m",
  },
};

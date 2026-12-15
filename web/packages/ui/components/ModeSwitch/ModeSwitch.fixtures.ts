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
  long: {
    dark: "◐ Use the dark mode",
    light: "◑ Use the light mode",
    toDark: "Switch the full site to the dark mode",
    toLight: "Switch the full site to the light mode",
  },
};

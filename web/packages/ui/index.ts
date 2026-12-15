export { default as ModeSwitch } from "./components/ModeSwitch/ModeSwitch.astro";
export type { Props as ModeSwitchProps } from "./components/ModeSwitch/ModeSwitch.types.ts";
export {
  MODE_KEY,
  currentMode,
  isShortcut,
  nextMode,
  type Mode,
} from "./behaviours/mode.ts";
export type { Tree as TokenTree } from "./tokens/build.ts";

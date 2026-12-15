import type { Props } from "./CopyButton.types.ts";

export const fixtures: Record<string, Props> = {
  default: { label: "Copy", done: "Copied", failed: "Select the text" },
  long: {
    label: "Copy the command",
    done: "The command is on the clipboard",
    failed: "Select the text of the command and copy it with the keyboard",
  },
};

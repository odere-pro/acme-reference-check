export const fromPage = (current: string, target: string) =>
  `${"../".repeat(current.split("/").filter(Boolean).length)}${target}` || "./";

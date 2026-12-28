const NAME_LIMIT = 80;
const TOOLS =
  "make|refgap|refgap-api|uv|pnpm|git|ollama|brew|curl|xcode-select";
const COMMAND = new RegExp(`^(${TOOLS})(\\s|$)`);
const WITH_ARGUMENT = new RegExp(`^(${TOOLS})\\s+\\S`);
const LANGUAGES: Record<string, string> = {
  bash: "shell",
  json: "JSON",
  python: "Python",
};

const KEYS = /^(Ctrl|Cmd|Alt|Shift) \+ \S+$/;

export const isKeys = (code: string): boolean => KEYS.test(code);

export const isCommand = (code: string): boolean => COMMAND.test(code);

export const isInlineCommand = (code: string): boolean =>
  WITH_ARGUMENT.test(code);

export function languageLabel(
  name: string | true | undefined,
): string | undefined {
  return LANGUAGES[String(name ?? "").replace(/^language-/, "")];
}

export function codeName(code: string): string {
  const lines = code.split("\n").filter((line) => !/^\s*(#|$)/.test(line));
  const name = (lines.length > 0 ? lines.join(" ") : code)
    .replace(/\s+/g, " ")
    .trim();
  return name.length > NAME_LIMIT ? `${name.slice(0, NAME_LIMIT - 1)}…` : name;
}

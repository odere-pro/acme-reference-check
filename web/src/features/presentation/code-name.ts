const NAME_LIMIT = 80;

export function codeName(code: string): string {
  const lines = code.split("\n").filter((line) => !/^\s*(#|$)/.test(line));
  const name = (lines.length > 0 ? lines.join(" ") : code)
    .replace(/\s+/g, " ")
    .trim();
  return name.length > NAME_LIMIT ? `${name.slice(0, NAME_LIMIT - 1)}…` : name;
}

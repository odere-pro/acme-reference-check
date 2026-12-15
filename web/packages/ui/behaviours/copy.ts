export const keyboard = [
  { key: "Enter, Space", does: "Copies the text of the code block" },
];

export type Clipboard = { writeText: (text: string) => Promise<void> };

export function bindCopy(
  button: HTMLElement,
  source: HTMLElement,
  clipboard: Clipboard | undefined,
  resetMs = 1500,
): void {
  const data = button.dataset;
  const say = (text: string | undefined): void => {
    button.textContent = text ?? "";
  };
  button.addEventListener("click", () => {
    let write: Promise<void>;
    try {
      write = clipboard
        ? clipboard.writeText((source.textContent ?? "").trim())
        : Promise.reject(new Error("no clipboard"));
    } catch (error) {
      write = Promise.reject(error);
    }
    write
      .then(() => say(data.done))
      .catch(() => say(data.failed))
      .finally(() => setTimeout(() => say(data.label), resetMs));
  });
}

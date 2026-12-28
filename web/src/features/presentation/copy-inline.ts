const DONE_MS = 2000;

type Clip = Pick<Clipboard, "writeText">;

export function bindInlineCopy(
  page: Document,
  clipboard: Clip | undefined,
  live: HTMLElement | null,
): void {
  page.addEventListener("click", (event) => {
    const button =
      event.target instanceof Element
        ? event.target.closest<HTMLElement>("[data-copy-inline]")
        : null;
    if (button === null || clipboard === undefined) return;
    const text = (button.textContent ?? "").trim();
    void clipboard.writeText(text).then(
      () => {
        button.dataset["state"] = "done";
        if (live) live.textContent = `${live.dataset["done"] ?? ""} ${text}`;
        setTimeout(() => {
          delete button.dataset["state"];
          if (live) live.textContent = "";
        }, DONE_MS);
      },
      () => undefined,
    );
  });
}

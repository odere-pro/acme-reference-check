const root = document.documentElement;
root.classList.add("js");

const isMode = (value) => value === "dark" || value === "light";
const isWidth = (value) => /^(\d{1,2}|100)$/.test(value);
const isState = (value) => value === "true" || value === "false";

const attempt = (action) => {
  try {
    return action();
  } catch {
    return null;
  }
};
const read = (key) => attempt(() => localStorage.getItem(key));

const moved = (from, to, isValid) => {
  const old = read(from);
  const saved = read(to);
  if (old !== null)
    attempt(() => {
      if (saved === null && isValid(old)) localStorage.setItem(to, old);
      localStorage.removeItem(from);
    });
  const value = saved ?? old;
  return value !== null && isValid(value) ? value : null;
};

const mode = moved("theme", "odere-pro-mode", isMode);
if (mode !== null) root.dataset.mode = mode;

for (const side of ["left", "right"]) {
  const kit = `odere-pro-${side}`;
  const width = moved(`site-${side}-share`, `${kit}-width`, isWidth);
  if (width !== null)
    root.style.setProperty(`--ui-side-now-${side}`, String(width / 100));
  if (moved(`site-${side}-closed`, `${kit}-collapsed`, isState) === "true")
    root.dataset[`${side}Collapsed`] = "";
}

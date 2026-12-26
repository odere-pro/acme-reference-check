const root = document.documentElement;
root.classList.add("js");

const MODE_KEY = "odere-pro-mode";
const OLD_KEY = "theme";
const isMode = (value) => value === "dark" || value === "light";

const attempt = (action) => {
  try {
    return action();
  } catch {
    return null;
  }
};
const read = (key) => attempt(() => localStorage.getItem(key));

const old = read(OLD_KEY);
const saved = read(MODE_KEY);
const mode = saved ?? old;
if (isMode(mode)) root.dataset.mode = mode;
if (old !== null)
  attempt(() => {
    if (saved === null && isMode(old)) localStorage.setItem(MODE_KEY, old);
    localStorage.removeItem(OLD_KEY);
  });

for (const side of ["left", "right"]) {
  const share = read(`site-${side}-share`);
  if (share !== null && /^(\d{1,2}|100)$/.test(share))
    root.style.setProperty(`--site-${side}-share`, String(share / 100));
  if (read(`site-${side}-closed`) === "true")
    root.dataset[`${side}Closed`] = "";
}

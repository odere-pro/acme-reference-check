const root = document.documentElement;
root.classList.add("js");

const MODE_KEY = "odere-pro-mode";
const OLD_KEY = "theme";
const isMode = (value) => value === "dark" || value === "light";

try {
  const old = localStorage.getItem(OLD_KEY);
  if (old !== null) {
    if (isMode(old) && localStorage.getItem(MODE_KEY) === null)
      localStorage.setItem(MODE_KEY, old);
    localStorage.removeItem(OLD_KEY);
  }
  const saved = localStorage.getItem(MODE_KEY);
  if (isMode(saved)) root.dataset.mode = saved;
} catch {
  delete root.dataset.mode;
}

try {
  for (const side of ["left", "right"]) {
    const share = localStorage.getItem(`site-${side}-share`);
    if (share !== null && /^(\d{1,2}|100)$/.test(share))
      root.style.setProperty(`--site-${side}-share`, String(share / 100));
    if (localStorage.getItem(`site-${side}-closed`) === "true")
      root.dataset[`${side}Closed`] = "";
  }
} catch {
  delete root.dataset.leftClosed;
}

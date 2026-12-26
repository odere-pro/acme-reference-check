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

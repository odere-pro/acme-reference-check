const root = document.documentElement;
root.classList.add("js");

const saved = (() => {
  try {
    return localStorage.getItem("theme");
  } catch {
    return null;
  }
})();

if (saved === "dark" || saved === "light") {
  root.dataset.theme = saved;
}

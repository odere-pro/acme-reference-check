const saved = (() => {
  try {
    return localStorage.getItem("theme");
  } catch {
    return null;
  }
})();

if (saved === "dark" || saved === "light") {
  document.documentElement.dataset.theme = saved;
}

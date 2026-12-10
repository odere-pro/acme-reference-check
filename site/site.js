function parseCsv(text) {
  const rows = [];
  for (const line of text.trim().split("\n")) {
    const cells = [];
    let cell = "", quoted = false;
    for (const ch of line) {
      if (ch === '"') quoted = !quoted;
      else if (ch === "," && !quoted) { cells.push(cell); cell = ""; }
      else cell += ch;
    }
    cells.push(cell);
    rows.push(cells);
  }
  return rows;
}

function el(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

const RESULTS = ["PASS", "FAIL", "REPORT", "SKIP", "REVIEW"];

function cell(tag, value) {
  const node = el(tag);
  if (tag === "td" && RESULTS.includes(value)) node.appendChild(el("span", value, "badge " + value));
  else node.textContent = value;
  return node;
}

function renderTable(rows) {
  const table = el("table");
  rows.forEach((cells, i) => {
    const tr = el("tr");
    cells.forEach((c) => tr.appendChild(cell(i === 0 ? "th" : "td", c)));
    table.appendChild(tr);
  });
  return table;
}

function renderReview(rows) {
  const head = rows[0], data = rows.slice(1);
  const at = (name) => head.indexOf(name);
  const wrap = el("div", undefined, "review");
  const bar = el("div", undefined, "filters");
  const tags = [...new Set(data.flatMap((r) => r[at("tags")].split(" ")))];
  const filters = ["All", "PASS", "FAIL", ...tags];
  const table = el("table");
  const tr = el("tr");
  head.forEach((h) => tr.appendChild(el("th", h.replace(/_/g, " "))));
  table.appendChild(tr);
  const pairs = data.map((r) => {
    const row = el("tr", undefined, "case " + r[at("result")]);
    row.tabIndex = 0;
    r.forEach((c, k) => {
      const td = cell("td", c);
      if (k >= at("clinical_question") && k <= at("recent_labs")) td.firstChild.replaceWith(el("span", c, "status " + c));
      row.appendChild(td);
    });
    const detail = el("tr", undefined, "detail");
    const td = el("td");
    td.colSpan = head.length;
    const note = document.getElementById("note-" + r[at("id")]);
    if (note) td.appendChild(note.content.cloneNode(true));
    detail.appendChild(td);
    detail.hidden = true;
    const toggle = () => { detail.hidden = !detail.hidden; row.classList.toggle("open", !detail.hidden); };
    row.onclick = toggle;
    row.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(); } };
    table.append(row, detail);
    return { r, row, detail };
  });
  const count = el("span", "", "count");
  const apply = (f, button) => {
    bar.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b === button)));
    let shown = 0;
    for (const { r, row, detail } of pairs) {
      const show = f === "All" || r[at("result")] === f || r[at("tags")].split(" ").includes(f);
      row.hidden = !show;
      if (!show) detail.hidden = true;
      shown += show ? 1 : 0;
    }
    count.textContent = shown + " of " + pairs.length + " cases";
  };
  filters.forEach((f) => {
    const b = el("button", f === "PASS" ? "Pass" : f === "FAIL" ? "Fail" : f.replace(/_/g, " "));
    b.type = "button";
    b.onclick = () => apply(f, b);
    bar.appendChild(b);
  });
  bar.appendChild(count);
  wrap.append(bar, table);
  apply("All", bar.querySelector("button"));
  return wrap;
}

for (const block of document.querySelectorAll("div.csv")) {
  const rows = parseCsv(document.getElementById("csv-" + block.dataset.csv).textContent);
  if (block.dataset.chart === "review") block.appendChild(renderReview(rows));
  else block.appendChild(renderTable(rows));
}

for (const pre of document.querySelectorAll("main pre:not(.csv):not(.terminal)")) {
  const button = el("button", "Copy", "copy");
  button.type = "button";
  button.onclick = async () => {
    try {
      await navigator.clipboard.writeText(pre.textContent.replace(/Copy(ied)?$/, "").trim());
      button.textContent = "Copied";
    } catch {
      button.textContent = "Select the text";
    }
    setTimeout(() => { button.textContent = "Copy"; }, 1500);
  };
  pre.appendChild(button);
}

const root = document.documentElement;
const lightQuery = matchMedia("(prefers-color-scheme: light)");
const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)");

function currentMode() {
  return root.dataset.theme || (lightQuery.matches ? "light" : "dark");
}

function paintMode() {
  const button = document.getElementById("mode");
  if (!button) return;
  const mode = currentMode();
  button.textContent = mode === "dark" ? "◐ Dark" : "◑ Light";
  button.setAttribute("aria-label", mode === "dark" ? "Switch to light mode" : "Switch to dark mode");
}

function switchMode() {
  const next = currentMode() === "dark" ? "light" : "dark";
  root.dataset.theme = next;
  try { localStorage.setItem("theme", next); } catch { }
  paintMode();
}

function outlineOf(slide, list) {
  list.replaceChildren();
  const heads = [...slide.querySelectorAll("h3[id], h4[id]")].filter((h) => !h.closest(".review"));
  if (heads.length < 2) return [];
  return heads.map((head) => {
    const item = el("li", undefined, head.tagName === "H4" ? "sub" : "");
    const link = el("a", head.textContent);
    link.href = "#" + head.id;
    link.onclick = (e) => {
      e.preventDefault();
      head.scrollIntoView({ behavior: reduceMotion.matches ? "auto" : "smooth" });
      history.replaceState(null, "", "#" + head.id);
    };
    item.appendChild(link);
    list.appendChild(item);
    return { head, link };
  });
}

function spyOn(pairs) {
  const line = window.innerHeight * 0.3;
  let active = pairs[0];
  for (const pair of pairs) if (pair.head.getBoundingClientRect().top <= line) active = pair;
  pairs.forEach((p) => p.link.toggleAttribute("aria-current", p === active));
}

function startDeck(main) {
  const slides = [...main.querySelectorAll(".slide")];
  if (!slides.length) return;
  const total = Number(main.dataset.total);
  const links = [...document.querySelectorAll(".tree a[data-n]")];
  const outline = document.getElementById("outline");
  const prev = document.getElementById("prev"), next = document.getElementById("next");
  let index = 0, pairs = [];
  const show = (i, target) => {
    index = Math.max(0, Math.min(slides.length - 1, i));
    const slide = slides[index], n = Number(slide.dataset.n);
    const percent = Math.round((100 * n) / total);
    slides.forEach((s) => s.classList.toggle("current", s === slide));
    links.forEach((a) => a.toggleAttribute("aria-current", a.getAttribute("href") === "#" + slide.id));
    document.querySelector("#progress span").style.clipPath = "inset(0 " + (100 - percent) + "% 0 0)";
    document.getElementById("progress").setAttribute("aria-valuenow", String(n));
    document.getElementById("percent").textContent = percent + "%";
    document.getElementById("counter").textContent = "Section " + n + " / " + total;
    prev.disabled = index === 0 && !main.dataset.prev;
    next.disabled = index === slides.length - 1 && !main.dataset.next;
    history.replaceState(null, "", "#" + (target ? target.id : slide.id));
    pairs = outlineOf(slide, outline);
    if (target && target !== slide) target.scrollIntoView();
    else window.scrollTo(0, 0);
    if (pairs.length) spyOn(pairs);
  };
  const go = (step) => {
    const i = index + step;
    if (i < 0 && main.dataset.prev) location.href = main.dataset.prev;
    else if (i >= slides.length && main.dataset.next) location.href = main.dataset.next;
    else show(i);
  };
  const open = () => {
    const found = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
    const slide = found && found.closest(".slide");
    if (slide) show(slides.indexOf(slide), found);
    else show(0);
  };
  prev.onclick = () => go(-1);
  next.onclick = () => go(1);
  addEventListener("hashchange", open);
  addEventListener("scroll", () => { if (pairs.length) requestAnimationFrame(() => spyOn(pairs)); }, { passive: true });
  document.addEventListener("keydown", (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey || e.target.closest("input, textarea, select, [contenteditable]")) return;
    if (e.key === "ArrowRight") go(1);
    else if (e.key === "ArrowLeft") go(-1);
    else if (e.key === "t" || e.key === "T") switchMode();
  });
  open();
}

const fold = document.querySelector(".fold");
if (fold && matchMedia("(max-width: 767px)").matches) fold.open = false;
const modeButton = document.getElementById("mode");
if (modeButton) modeButton.onclick = switchMode;
lightQuery.addEventListener("change", paintMode);
paintMode();
const deck = document.getElementById("main");
if (deck) startDeck(deck);

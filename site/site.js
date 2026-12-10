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

function minutesBetween(a, b) {
  return (new Date(b) - new Date(a)) / 60000;
}

function renderTimeline(rows) {
  const head = rows[0], data = rows.slice(1);
  const at = (name) => head.indexOf(name);
  const max = Math.max(...data.map((r) => Math.max(+r[at("planned_min")], +r[at("measured_min")])), 1);
  const box = el("div", undefined, "timeline");
  data.forEach((r, i) => {
    if (i > 0) {
      const pause = minutesBetween(data[i - 1][at("end")], r[at("start")]);
      if (pause > 30) box.appendChild(el("div", "Pause of " + Math.round(pause) + " min between the stages", "pause"));
    }
    const line = el("div", undefined, "step");
    const time = r[at("start")].slice(11, 16) + " to " + r[at("end")].slice(11, 16);
    const track = el("div", undefined, "track");
    const planned = el("span", undefined, "planned");
    const measured = el("span", undefined, "measured");
    planned.style.width = (100 * r[at("planned_min")] / max) + "%";
    measured.style.width = (100 * r[at("measured_min")] / max) + "%";
    track.append(planned, measured);
    line.append(el("span", time, "when"), el("span", r[at("stage")] + " " + r[at("name")], "what"), track,
      el("span", r[at("measured_min")] + " of " + r[at("planned_min")] + " min", "mins"));
    box.appendChild(line);
  });
  return box;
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
  else if (block.dataset.chart === "timeline") {
    const more = el("details");
    more.append(el("summary", "The times as a table"), renderTable(rows));
    block.append(renderTimeline(rows), more);
  }
  else block.appendChild(renderTable(rows));
}

document.querySelectorAll(".talk").forEach((card, n) => {
  const slides = [...card.querySelectorAll(".slide")];
  if (!slides.length) return;
  let index = 0;
  const show = (i) => {
    index = Math.max(0, Math.min(slides.length - 1, i));
    slides.forEach((s, k) => s.classList.toggle("current", k === index));
    card.querySelector(".counter").textContent = slides[index].dataset.part;
    card.querySelector(".prev").disabled = index === 0;
    card.querySelector(".next").disabled = index === slides.length - 1;
  };
  card.querySelector(".prev").onclick = () => show(index - 1);
  card.querySelector(".next").onclick = () => show(index + 1);
  if (n === 0) {
    document.addEventListener("keydown", (e) => {
      if (e.target.closest && e.target.closest("input, textarea, tr")) return;
      if (e.key === "ArrowRight") show(index + 1);
      if (e.key === "ArrowLeft") show(index - 1);
    });
  }
  show(0);
});

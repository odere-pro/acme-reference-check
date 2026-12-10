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

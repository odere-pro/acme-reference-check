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

function el(tag, text) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  return node;
}

function renderTable(rows) {
  const table = el("table");
  rows.forEach((cells, i) => {
    const tr = el("tr");
    cells.forEach((c) => tr.appendChild(el(i === 0 ? "th" : "td", c)));
    table.appendChild(tr);
  });
  return table;
}

function renderBars(rows, column) {
  const at = rows[0].indexOf(column), name = rows[0].indexOf("name");
  const data = rows.slice(1).filter((r) => !isNaN(parseFloat(r[at])) && r[0] === "stage");
  const max = Math.max(...data.map((r) => parseFloat(r[at])), 1);
  const box = el("div");
  box.className = "bars";
  for (const r of data) {
    const line = el("div"), bar = el("span");
    line.className = "bar";
    bar.style.width = (100 * parseFloat(r[at]) / max) + "%";
    line.append(el("span", r[name]), bar, el("span", r[at] + " min"));
    box.appendChild(line);
  }
  return box;
}

for (const block of document.querySelectorAll(".csv")) {
  const rows = parseCsv(document.getElementById("csv-" + block.dataset.csv).textContent);
  if (block.dataset.chart) block.appendChild(renderBars(rows, block.dataset.chart));
  block.appendChild(renderTable(rows));
}

const slides = [...document.querySelectorAll(".slide")];
if (slides.length) {
  let index = 0;
  const show = (i) => {
    index = Math.max(0, Math.min(slides.length - 1, i));
    slides.forEach((s, k) => s.classList.toggle("current", k === index));
    document.getElementById("counter").textContent = slides[index].dataset.part;
  };
  document.getElementById("prev").onclick = () => show(index - 1);
  document.getElementById("next").onclick = () => show(index + 1);
  document.addEventListener("keydown", (e) => {
    if (e.key === "ArrowRight") show(index + 1);
    if (e.key === "ArrowLeft") show(index - 1);
  });
  show(0);
}

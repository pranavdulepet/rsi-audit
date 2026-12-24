"""Build a self-contained offline interactive HTML figure explorer from data/*.json."""
from pathlib import Path
import json
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import metrics

OUT_DIR = Path(__file__).resolve().parents[1] / "interactive"

TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>rsi-audit — Interactive Figures</title>
<style>
  :root {
    --bg: #ffffff;
    --surface: #f8fafc;
    --border: #e2e8f0;
    --ink: #0f172a;
    --muted: #475569;
    --blue: #2563eb;
    --green: #10b981;
    --coral: #ef4444;
    --amber: #f59e0b;
    --slate: #94a3b8;
    --light: #e2e8f0;
    --font: Geist, Inter, "Avenir Next", "Helvetica Neue", system-ui, sans-serif;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    padding: 40px 24px 72px;
    background: var(--bg);
    color: var(--ink);
    font-family: var(--font);
    -webkit-font-smoothing: antialiased;
  }
  .wrap { max-width: 960px; margin: 0 auto; }
  h1 { font-size: 24px; font-weight: 700; margin: 0 0 6px; letter-spacing: -0.02em; }
  .lead { margin: 0 0 36px; font-size: 14px; color: var(--muted); }
  section {
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 24px;
    background: #fff;
  }
  .head {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    margin-bottom: 18px;
  }
  h2 { font-size: 16px; font-weight: 600; margin: 0; letter-spacing: -0.01em; }
  .controls { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
  button.pill {
    font-family: var(--font);
    font-size: 12px;
    font-weight: 500;
    padding: 6px 11px;
    border-radius: 999px;
    border: 1px solid var(--border);
    background: #fff;
    color: var(--muted);
    cursor: pointer;
    transition: all 120ms ease;
  }
  button.pill:hover { border-color: #cbd5e1; color: var(--ink); }
  button.pill.active { background: var(--ink); border-color: var(--ink); color: #fff; }
  select {
    max-width: 100%;
    min-width: 0;
    font-family: var(--font);
    font-size: 12px;
    font-weight: 500;
    padding: 6px 10px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: #fff;
    color: var(--ink);
    cursor: pointer;
  }
  .grid2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; align-items: start; }
  .panel-title { font-size: 12.5px; font-weight: 600; color: var(--ink); margin: 0 0 10px; }
  .legend { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 12px; font-size: 11.5px; color: var(--muted); }
  .leg { display: inline-flex; align-items: center; gap: 6px; }
  .sw { width: 10px; height: 10px; border-radius: 2px; display: inline-block; }
  .stat-row { display: flex; flex-wrap: wrap; gap: 16px; margin-top: 12px; }
  .stat {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 12px;
    color: var(--muted);
  }
  .stat strong { color: var(--ink); font-size: 14px; display: block; margin-top: 2px; }
  input[type="range"] { width: 180px; accent-color: var(--blue); cursor: pointer; }
  .svg-box { width: 100%; height: auto; display: block; }
  @media (max-width: 720px) {
    body { padding: 20px 10px 40px; }
    section { padding: 12px; }
    .grid2 { grid-template-columns: minmax(0, 1fr); }
    input { max-width: 100%; }
  }
</style>
</head>
<body>
<div class="wrap">
  <h1>rsi-audit</h1>
  <p class="lead">Interactive figures built offline from the checksummed JSONs in <code>data/</code>.</p>

  <section id="sec-godel">
    <div class="head">
      <h2>1. Evolved editor wins vs. leaving alone (Waiting for G&ouml;del, Fig. 4)</h2>
      <div class="controls" id="tol-pills">
        <span style="font-size:12px;color:var(--muted);margin-right:2px;">Tie tolerance:</span>
        <button class="pill active" data-tol="0.01">0.01 pt</button>
        <button class="pill" data-tol="0.5">0.50 pt</button>
        <button class="pill" data-tol="1">1.00 pt</button>
        <button class="pill" data-tol="2">2.00 pt</button>
      </div>
    </div>
    <p>Wins compare the evolved and original editors. Colors compare winning scores with no edit. The tolerance applies to both comparisons.</p>
    <div class="grid2">
      <div>
        <p class="panel-title">45 comparisons by starting rank. Plot order breaks ties.</p>
        <svg id="godel-stack" class="svg-box" viewBox="0 0 420 175"></svg>
        <div class="legend">
          <span class="leg"><span class="sw" style="background:var(--green)"></span>Beat no edit</span>
          <span class="leg"><span class="sw" style="background:var(--amber)"></span>Tied no edit</span>
          <span class="leg"><span class="sw" style="background:var(--coral)"></span>Below no edit</span>
          <span class="leg"><span class="sw" style="background:var(--light)"></span>Did not win</span>
        </div>
      </div>
      <div>
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;">
          <p class="panel-title" style="margin:0;">Single model &times; benchmark</p>
          <select id="godel-select" aria-label="Select model and benchmark"></select>
        </div>
        <svg id="godel-detail" class="svg-box" viewBox="0 0 420 175"></svg>
        <div class="legend">
          <span class="leg"><span class="sw" style="background:var(--slate)"></span>Original editor</span>
          <span class="leg"><span class="sw" style="background:var(--coral)"></span>Evolved editor</span>
          <span class="leg"><span class="sw" style="background:var(--blue)"></span>No edit</span>
        </div>
      </div>
    </div>
  </section>

  <section id="sec-bitext">
    <div class="head">
      <h2>2. Translation retrieval negative-sampling sweep (12 unseen languages)</h2>
      <div class="controls" id="bitext-pills"></div>
    </div>
    <div class="grid2">
      <div>
        <p class="panel-title">(a) Tatoeba &mdash; updated &minus; interrupted (pp)</p>
        <svg id="bitext-tatoeba" class="svg-box" viewBox="0 0 430 330"></svg>
      </div>
      <div>
        <p class="panel-title">(b) FLORES-200 &mdash; updated &minus; interrupted (pp)</p>
        <svg id="bitext-flores" class="svg-box" viewBox="0 0 430 330"></svg>
      </div>
    </div>
    <div class="stat-row" id="bitext-stats"></div>
  </section>

  <section id="sec-comp-maze">
    <div class="grid2">
      <div>
        <div class="head" style="margin-bottom:10px;">
          <h2>3. Compression exploration</h2>
          <div class="controls">
            <label for="comp-slider" style="font-size:12px;color:var(--muted);">Random / block: <strong id="comp-r" style="color:var(--ink);">1</strong></label>
            <input id="comp-slider" type="range" min="0" max="12" step="1" value="1">
          </div>
        </div>
        <p>Extra ideal bits per 1,000 bytes above direct simple-first. The dashed line uses simple-first lessons with the Gemini settings.</p>
        <svg id="comp-svg" class="svg-box" viewBox="0 0 430 230"></svg>
        <div class="legend">
          <span class="leg"><span class="sw" style="background:var(--blue)"></span>Gemini 4 Neon</span>
          <span class="leg"><span class="sw" style="background:var(--coral)"></span>Qwen4-35B-A3B</span>
          <span class="leg"><span class="sw" style="background:var(--slate)"></span>Simple-first lessons</span>
        </div>
        <div class="stat-row" id="comp-stats"></div>
      </div>
      <div>
        <div class="head" style="margin-bottom:10px;">
          <h2>4. Maze parity &amp; lift repair</h2>
          <div class="controls" id="maze-pills">
            <button class="pill active" data-mode="parity">Loop parity</button>
            <button class="pill" data-mode="cover">Frozen-weight lift</button>
          </div>
        </div>
        <p>Labels count successes. The lift test uses separate panels of 256, 128 and 128 mazes, with two calls per method.</p>
        <svg id="maze-svg" class="svg-box" viewBox="0 0 430 230"></svg>
        <div class="legend" id="maze-legend"></div>
        <div class="stat-row" id="maze-stats"></div>
      </div>
    </div>
  </section>
</div>

<script id="rsi-data" type="application/json">__PAYLOAD__</script>
<script>
const DATA = JSON.parse(document.getElementById("rsi-data").textContent);
const NS = "http://www.w3.org/2000/svg";
function el(tag, attrs = {}, text = null) {
  const n = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  if (text !== null) n.textContent = text;
  return n;
}
function clear(node) { while (node.firstChild) node.removeChild(node.firstChild); }

// --- 1. Godel Fig 4 Explorer ---
let currentTol = 0.01;
const godelSel = document.getElementById("godel-select");
DATA.godel.rows.forEach((r, i) => {
  const opt = document.createElement("option");
  opt.value = i;
  opt.textContent = `${r.model} \u2014 ${r.task}`;
  godelSel.appendChild(opt);
});

function renderGodelStack() {
  const svg = document.getElementById("godel-stack");
  clear(svg);
  const tol = currentTol;
  const ranks = ["Lowest", "Middle", "Highest"].map((label, rIdx) => {
    let beat = 0, tie = 0, worse = 0, wins = 0;
    for (const row of DATA.godel.rows) {
      const t = row.targets[rIdx];
      if (t.evolved - t.original > tol + 1e-9) {
        wins++;
        const d = t.evolved - t.no_edit;
        if (d > tol + 1e-9) beat++;
        else if (d < -tol - 1e-9) worse++;
        else tie++;
      }
    }
    return { label, beat, tie, worse, no_win: 15 - wins };
  }).reverse();

  const x0 = 66, wMax = 336;
  for (let tick = 0; tick <= 15; tick += 5) {
    const x = x0 + (tick / 15) * wMax;
    svg.appendChild(el("line", { x1: x, x2: x, y1: 12, y2: 146, stroke: "#e2e8f0", "stroke-dasharray": "3,3" }));
    svg.appendChild(el("text", { x, y: 162, "text-anchor": "middle", "font-size": 10.5, fill: "#475569" }, tick));
  }
  const segs = [
    ["beat", "#10b981", "#ffffff"],
    ["tie", "#f59e0b", "#0f172a"],
    ["worse", "#ef4444", "#ffffff"],
    ["no_win", "#e2e8f0", "#0f172a"],
  ];
  ranks.forEach((r, i) => {
    const y = 20 + i * 44;
    svg.appendChild(el("text", { x: x0 - 8, y: y + 18, "text-anchor": "end", "font-size": 11.5, fill: "#0f172a", "font-weight": 500 }, r.label));
    let left = 0;
    for (const [k, fill, tc] of segs) {
      const v = r[k];
      if (!v) continue;
      const x = x0 + (left / 15) * wMax;
      const w = (v / 15) * wMax;
      svg.appendChild(el("rect", { x, y, width: Math.max(0, w - 1), height: 28, rx: 3, fill }));
      svg.appendChild(el("text", { x: x + w / 2, y: y + 18, "text-anchor": "middle", "font-size": 11, "font-weight": 600, fill: tc }, v));
      left += v;
    }
  });
}

function renderGodelDetail() {
  const svg = document.getElementById("godel-detail");
  clear(svg);
  const row = DATA.godel.rows[Number(godelSel.value)];
  const allVals = row.targets.flatMap(t => [t.original, t.evolved, t.no_edit]);
  const lo = Math.max(0, Math.floor((Math.min(...allVals) - 4) / 5) * 5);
  const hi = Math.min(100, Math.ceil((Math.max(...allVals) + 4) / 5) * 5);
  const yTop = 18, yBot = 144, xL = 38, xR = 408;
  const yPos = v => yBot - ((v - lo) / (hi - lo || 1)) * (yBot - yTop);
  for (let s = 0; s <= 4; s++) {
    const val = lo + (s / 4) * (hi - lo);
    const y = yPos(val);
    svg.appendChild(el("line", { x1: xL, x2: xR, y1: y, y2: y, stroke: "#e2e8f0", "stroke-dasharray": "3,3" }));
    svg.appendChild(el("text", { x: xL - 6, y: y + 3.5, "text-anchor": "end", "font-size": 10, fill: "#475569" }, String(val)));
  }
  const cols = [["original", "#94a3b8"], ["evolved", "#ef4444"], ["no_edit", "#2563eb"]];
  row.targets.forEach((t, g) => {
    const cx = xL + ((g + 0.5) / 3) * (xR - xL);
    cols.forEach(([k, fill], j) => {
      const x = cx + (j - 1) * 28 - 12;
      const y = yPos(t[k]);
      svg.appendChild(el("circle", { cx: x + 12, cy: y, r: 3.5, fill }));
      svg.appendChild(el("text", { x: x + 12, y: y - 6, "text-anchor": "middle", "font-size": 8.8, "font-weight": 600, fill: "#0f172a" }, t[k].toFixed(1)));
    });
    svg.appendChild(el("text", { x: cx, y: 162, "text-anchor": "middle", "font-size": 11, fill: "#0f172a", "font-weight": 500 }, t.rank));
  });
}

document.getElementById("tol-pills").addEventListener("click", e => {
  const btn = e.target.closest("button.pill");
  if (!btn) return;
  document.querySelectorAll("#tol-pills .pill").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  currentTol = Number(btn.dataset.tol);
  renderGodelStack();
});
godelSel.addEventListener("change", renderGodelDetail);
renderGodelStack();
renderGodelDetail();

// --- 2. Bitext Sweep ---
let currentRegime = "policy";
const bitextPills = document.getElementById("bitext-pills");
DATA.bitext.regimes.forEach(([key, label]) => {
  const btn = document.createElement("button");
  btn.className = "pill" + (key === currentRegime ? " active" : "");
  btn.dataset.regime = key;
  btn.textContent = label;
  bitextPills.appendChild(btn);
});

function renderBitextPanel(svgId, task) {
  const svg = document.getElementById(svgId);
  clear(svg);
  const d = DATA.bitext[task].sweep[currentRegime];
  const rows = [["Mean", d.mean], ...DATA.bitext.langs.map(([c, name]) => [name, d.by_lang[c]])];
  const xL = 78, xR = 408, lo = -4.5, hi = 20.0;
  const xPos = v => xL + ((v - lo) / (hi - lo)) * (xR - xL);
  const x0 = xPos(0);
  for (const t of [-4, 0, 5, 10, 15]) {
    const x = xPos(t);
    svg.appendChild(el("line", {
      x1: x, x2: x, y1: 6, y2: 306,
      stroke: t === 0 ? "#0f172a" : "#e2e8f0",
      "stroke-width": t === 0 ? 1.1 : 0.9,
      "stroke-dasharray": t === 0 ? "" : "3,3"
    }));
    svg.appendChild(el("text", { x, y: 322, "text-anchor": "middle", "font-size": 10, fill: "#475569" }, t));
  }
  rows.forEach(([name, val], i) => {
    const y = 10 + i * 22.8;
    if (i === 0) svg.appendChild(el("rect", { x: xL, y: y - 3, width: xR - xL, height: 22, fill: "#f1f5f9" }));
    svg.appendChild(el("text", {
      x: xL - 8, y: y + 12.5, "text-anchor": "end", "font-size": 10.6,
      fill: "#0f172a", "font-weight": i === 0 ? 700 : 400
    }, name));
    const bx = val >= 0 ? x0 : xPos(val);
    const bw = Math.max(1, Math.abs(xPos(val) - x0));
    svg.appendChild(el("rect", { x: bx, y: y + 2, width: bw, height: 13.5, rx: 2, fill: val >= 0 ? "#10b981" : "#ef4444" }));
    const tx = val >= 0 ? bx + bw + 4 : bx - 4;
    svg.appendChild(el("text", {
      x: tx, y: y + 12.5, "text-anchor": val >= 0 ? "start" : "end",
      "font-size": 9.6, "font-weight": i === 0 ? 700 : 500, fill: "#0f172a"
    }, (val >= 0 ? "+" : "") + val.toFixed(1)));
  });
}

function renderBitext() {
  renderBitextPanel("bitext-tatoeba", "tatoeba");
  renderBitextPanel("bitext-flores", "flores");
  const t = DATA.bitext.tatoeba.sweep[currentRegime].mean;
  const f = DATA.bitext.flores.sweep[currentRegime].mean;
  const label = DATA.bitext.regimes.find(([k]) => k === currentRegime)[1];
  document.getElementById("bitext-stats").innerHTML =
    `<div class="stat">Regime<strong>${label}</strong></div>` +
    `<div class="stat">Tatoeba mean<strong>${t >= 0 ? "+" : ""}${t.toFixed(2)} pp</strong></div>` +
    `<div class="stat">FLORES-200 mean<strong>${f >= 0 ? "+" : ""}${f.toFixed(2)} pp</strong></div>`;
}

bitextPills.addEventListener("click", e => {
  const btn = e.target.closest("button.pill");
  if (!btn) return;
  document.querySelectorAll("#bitext-pills .pill").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  currentRegime = btn.dataset.regime;
  renderBitext();
});
renderBitext();

// --- 3. Compression Slider ---
const compSlider = document.getElementById("comp-slider");
function renderComp() {
  const r = Number(compSlider.value);
  document.getElementById("comp-r").textContent = r;
  const svg = document.getElementById("comp-svg");
  clear(svg);
  const xL = 42, xR = 412, yT = 14, yB = 196;
  const lo = -4, hi = 60;
  const xPos = i => xL + (i / 12) * (xR - xL);
  const yPos = v => yB - ((v - lo) / (hi - lo)) * (yB - yT);
  for (const t of [0, 15, 30, 45, 60]) {
    const y = yPos(t);
    svg.appendChild(el("line", {
      x1: xL, x2: xR, y1: y, y2: y,
      stroke: t === 0 ? "#0f172a" : "#e2e8f0",
      "stroke-width": t === 0 ? 1.0 : 0.85,
      "stroke-dasharray": t === 0 ? "" : "3,3"
    }));
    svg.appendChild(el("text", { x: xL - 7, y: y + 3.5, "text-anchor": "end", "font-size": 10, fill: "#475569" }, t));
  }
  for (const t of [0, 1, 3, 6, 9, 12]) {
    svg.appendChild(el("text", { x: xPos(t), y: 214, "text-anchor": "middle", "font-size": 10, fill: "#475569" }, t));
  }
  const simple = DATA.compression.neon.simple_excess;
  const neon = DATA.compression.neon.teacher_excess;
  const qwen = DATA.compression.qwen.teacher_excess;
  const pathOf = arr => arr.map((v, i) => `${i === 0 ? "M" : "L"}${xPos(i).toFixed(1)},${yPos(v).toFixed(1)}`).join(" ");
  svg.appendChild(el("path", { d: pathOf(simple), fill: "none", stroke: "#94a3b8", "stroke-width": 1.6, "stroke-dasharray": "4,3" }));
  svg.appendChild(el("path", { d: pathOf(neon), fill: "none", stroke: "#2563eb", "stroke-width": 2.2 }));
  svg.appendChild(el("path", { d: pathOf(qwen), fill: "none", stroke: "#ef4444", "stroke-width": 2.2 }));
  svg.appendChild(el("line", { x1: xPos(r), x2: xPos(r), y1: yT, y2: yB, stroke: "#cbd5e1", "stroke-dasharray": "2,2" }));
  svg.appendChild(el("circle", { cx: xPos(r), cy: yPos(neon[r]), r: 5, fill: "#2563eb", stroke: "#fff", "stroke-width": 1.5 }));
  svg.appendChild(el("circle", { cx: xPos(r), cy: yPos(qwen[r]), r: 5, fill: "#ef4444", stroke: "#fff", "stroke-width": 1.5 }));
  document.getElementById("comp-stats").innerHTML =
    `<div class="stat">Gemini 4 Neon<strong>${neon[r].toFixed(1)} bits / 1kB</strong></div>` +
    `<div class="stat">Qwen4-35B-A3B<strong>${qwen[r].toFixed(1)} bits / 1kB</strong></div>`;
}
compSlider.addEventListener("input", renderComp);
renderComp();

// --- 4. Maze Parity / Lift Toggle ---
let mazeMode = "parity";
function renderMaze() {
  const svg = document.getElementById("maze-svg");
  clear(svg);
  const xL = 40, xR = 412, yT = 18, yB = 190;
  const yPos = v => yB - (v / 108) * (yB - yT);
  for (const t of [0, 25, 50, 75, 100]) {
    const y = yPos(t);
    svg.appendChild(el("line", { x1: xL, x2: xR, y1: y, y2: y, stroke: "#e2e8f0", "stroke-dasharray": "3,3" }));
    svg.appendChild(el("text", { x: xL - 7, y: y + 3.5, "text-anchor": "end", "font-size": 10, fill: "#475569" }, t + "%"));
  }
  const m = DATA.maze;
  const leg = document.getElementById("maze-legend");
  const st = document.getElementById("maze-stats");
  if (mazeMode === "parity") {
    const groups = [
      ["Off-route", m.parity.off_even, m.parity.off_odd, m.parity.n],
      ["Shortcut", m.parity.short_even, m.parity.short_odd, m.parity.n],
      ["Six edges", m.parity.six_even, m.parity.six_odd, m.parity.n],
    ];
    groups.forEach(([label, ev, od, n], i) => {
      const cx = xL + ((i + 0.5) / 3) * (xR - xL);
      [[ev, "#10b981", -24], [od, "#ef4444", 24]].forEach(([cnt, fill, off]) => {
        const y = yPos((cnt / n) * 100);
        svg.appendChild(el("rect", { x: cx + off - 18, y, width: 36, height: Math.max(1, yB - y), rx: 3, fill }));
        svg.appendChild(el("text", { x: cx + off, y: y - 5, "text-anchor": "middle", "font-size": 10, "font-weight": 600, fill: "#0f172a" }, cnt));
      });
      svg.appendChild(el("text", { x: cx, y: 210, "text-anchor": "middle", "font-size": 11, fill: "#0f172a", "font-weight": 500 }, label));
    });
    leg.innerHTML =
      `<span class="leg"><span class="sw" style="background:var(--green)"></span>All loops even</span>` +
      `<span class="leg"><span class="sw" style="background:var(--coral)"></span>Odd loop present</span>`;
    st.innerHTML =
      `<div class="stat">Even loops total<strong>${m.parity.off_even + m.parity.short_even + m.parity.six_even} / ${3 * m.parity.n}</strong></div>` +
      `<div class="stat">Odd loops (6 edges)<strong>${m.parity.six_odd} / ${m.parity.n}</strong></div>`;
  } else {
    const total = key => Object.values(m.cover).reduce((s, row) => s + row[key], 0);
    const groups = [
      ["30n tree+6", m.cover.tree30_plus6],
      ["30n ring+5", m.cover.ring30_plus5],
      ["60n tree+6", m.cover.tree60_plus6],
    ];
    groups.forEach(([label, obj], i) => {
      const cx = xL + ((i + 0.5) / 3) * (xR - xL);
      [[obj.original, "#94a3b8", -28], [obj.random, "#2563eb", 0], [obj.parity, "#10b981", 28]].forEach(([cnt, fill, off]) => {
        const y = yPos((cnt / obj.n) * 100);
        svg.appendChild(el("rect", { x: cx + off - 12, y, width: 24, height: Math.max(1, yB - y), rx: 3, fill }));
        svg.appendChild(el("text", { x: cx + off, y: y - 5, "text-anchor": "middle", "font-size": 9.8, "font-weight": 600, fill: "#0f172a" }, cnt));
      });
      svg.appendChild(el("text", { x: cx, y: 210, "text-anchor": "middle", "font-size": 11, fill: "#0f172a", "font-weight": 500 }, label));
    });
    leg.innerHTML =
      `<span class="leg"><span class="sw" style="background:var(--slate)"></span>Original</span>` +
      `<span class="leg"><span class="sw" style="background:var(--blue)"></span>Random lift</span>` +
      `<span class="leg"><span class="sw" style="background:var(--green)"></span>Parity lift</span>`;
    st.innerHTML =
      `<div class="stat">Original / Random lift<strong>${total("original")} / ${total("n")} &middot; ${total("random")} / ${total("n")}</strong></div>` +
      `<div class="stat">Parity lift (frozen)<strong>${total("parity")} / ${total("n")}</strong></div>`;
  }
}
document.getElementById("maze-pills").addEventListener("click", e => {
  const btn = e.target.closest("button.pill");
  if (!btn) return;
  document.querySelectorAll("#maze-pills .pill").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  mazeMode = btn.dataset.mode;
  renderMaze();
});
renderMaze();
</script>
</body>
</html>
"""


def build_html() -> str:
    g = metrics.godel_metrics()
    b = metrics.bitext_metrics()
    c = metrics.compression_metrics()
    m = metrics.maze_metrics()
    codes = sorted(b["tatoeba"]["hard_by_lang"].keys(), key=lambda k: metrics.LANG_NAMES[k])
    payload = {
        "godel": {"rows": g["rows"]},
        "bitext": {
            "regimes": [[k, label] for k, label in metrics.SWEEP_KEYS],
            "langs": [[code, metrics.LANG_NAMES[code]] for code in codes],
            "tatoeba": {"sweep": b["tatoeba"]["sweep"]},
            "flores": {"sweep": b["flores"]["sweep"]},
        },
        "compression": c["explore"],
        "maze": {"parity": m["parity"], "cover": m["cover"]},
    }
    blob = json.dumps(payload, separators=(",", ":"), sort_keys=True)
    return TEMPLATE.replace("__PAYLOAD__", blob)


def write_interactive(out_dir: Path | None = None) -> Path:
    target = Path(out_dir) if out_dir is not None else OUT_DIR
    target.mkdir(parents=True, exist_ok=True)
    path = target / "index.html"
    path.write_text(build_html(), encoding="utf-8")
    return path


if __name__ == "__main__":
    out = write_interactive()
    print(f"wrote {out.name}")

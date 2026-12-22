/* Tempo charts: Gantt and dependency graph, drawn as plain SVG (no libraries). */
const NS = "http://www.w3.org/2000/svg";
const svgEl = (name, attrs = {}, text) => {
  const n = document.createElementNS(NS, name);
  for (const k in attrs) n.setAttribute(k, attrs[k]);
  if (text !== undefined) n.textContent = text;
  return n;
};
const kindOf = (t) => (t.critical ? "critical" : t.near ? "near" : "normal");
const clip = (s, n) => (s.length > n ? s.slice(0, n - 1) + "…" : s);
// The labels come from the page (Python), so the chart speaks the language of the page.
const fill = (s, kv) => s.replace(/\{(\w+)\}/g, (m, k) => (kv[k] ?? m));
const L = (data) => Object.assign({ deadline: "Deadline", gantt: "Gantt chart", dag: "Dependency graph",
  bar: "{title}", sub: "Day {from} to {to} · slack {slack}d" }, data.labels || {});

function renderGantt(host, data) {
  const tasks = data.tasks;
  if (!tasks.length) return;
  const total = data.calendar.length;
  const labelW = 200, rowH = 36, top = 34;
  const dayW = Math.max(22, Math.min(46, 820 / total));
  const W = labelW + total * dayW + 24, H = top + tasks.length * rowH + 16;
  const L10 = L(data);
  const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: "img",
                             "aria-label": L10.gantt });
  const step = Math.ceil(46 / dayW);
  for (let d = 0; d <= total; d++) {
    const x = labelW + d * dayW;
    svg.append(svgEl("line", { x1: x, y1: top - 8, x2: x, y2: H - 10, class: "g-grid" }));
    if (d < total && d % step === 0) svg.append(svgEl("text", { x: x + 3, y: 16, class: "g-tick" }, data.calendar[d]));
  }
  tasks.forEach((t, i) => {
    const y = top + i * rowH;
    const x = labelW + t.es * dayW, w = (t.ef - t.es) * dayW - 3;
    if (i % 2 === 0) svg.append(svgEl("rect", { x: 0, y: y - 4, width: W, height: rowH, class: "g-band" }));
    const label = svgEl("text", { x: 6, y: y + 18, class: "g-label" }, clip(t.title, 26));
    label.append(svgEl("title", {}, `${t.title} (${t.assignee})`));
    svg.append(label);
    if (t.slack > 0) {   // the float: how far this task may slide without moving the finish
      svg.append(svgEl("rect", { x: x + w + 3, y: y + 8, width: t.slack * dayW - 3, height: 12, rx: 3, class: "g-slack" }));
    }
    const bar = svgEl("rect", { x, y: y + 4, width: Math.max(w, 6), height: 20, rx: 4, class: `g-bar g-${kindOf(t)}` });
    bar.append(svgEl("title", {}, fill(L10.bar, { title: t.title, from: t.es + 1, to: t.ef,
                                                  slack: t.slack, progress: t.progress })));
    svg.append(bar);
    if (t.progress > 0) {
      svg.append(svgEl("rect", { x, y: y + 20, width: Math.max(w, 6) * t.progress / 100, height: 4, rx: 2, class: "g-progress" }));
    }
  });
  if (data.deadline_day != null) {
    const x = labelW + data.deadline_day * dayW;
    svg.append(svgEl("line", { x1: x, y1: top - 8, x2: x, y2: H - 10, class: "g-deadline" }));
    svg.append(svgEl("text", { x: x - 5, y: H - 2, class: "g-deadline-label", "text-anchor": "end" }, L10.deadline));
  }
  host.replaceChildren(svg);
}

function renderDag(host, data) {
  const tasks = data.tasks;
  if (!tasks.length) return;
  const cols = {};
  tasks.forEach((t) => (cols[t.level] ||= []).push(t));
  const nCols = Math.max(...Object.keys(cols).map(Number)) + 1;
  const maxRows = Math.max(...Object.values(cols).map((c) => c.length));
  const nodeW = 188, nodeH = 54, gapX = 64, gapY = 22, pad = 18;
  const W = pad * 2 + nCols * nodeW + (nCols - 1) * gapX;
  const H = pad * 2 + maxRows * nodeH + (maxRows - 1) * gapY;
  const L10 = L(data);
  const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, width: "100%", role: "img",
                             "aria-label": L10.dag, style: "min-width:720px;height:auto" });
  const defs = svgEl("defs");
  for (const [id, cls] of [["arrow", "d-arrow"], ["arrow-crit", "d-arrow-crit"]]) {
    const m = svgEl("marker", { id, viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto" });
    m.append(svgEl("path", { d: "M0 0 L10 5 L0 10 z", class: cls }));
    defs.append(m);
  }
  svg.append(defs);
  const pos = new Map();
  Object.entries(cols).forEach(([c, list]) => {
    const colH = list.length * nodeH + (list.length - 1) * gapY;
    const offset = (H - 2 * pad - colH) / 2;
    list.forEach((t, r) => pos.set(t.id, { x: pad + c * (nodeW + gapX), y: pad + offset + r * (nodeH + gapY) }));
  });
  const byId = new Map(tasks.map((t) => [t.id, t]));
  data.edges.forEach(([a, b]) => {
    const A = pos.get(a), B = pos.get(b), ta = byId.get(a), tb = byId.get(b);
    if (!A || !B) return;
    const tight = ta.critical && tb.critical && ta.ef === tb.es;
    const x1 = A.x + nodeW, y1 = A.y + nodeH / 2, x2 = B.x, y2 = B.y + nodeH / 2, mx = (x1 + x2) / 2;
    svg.append(svgEl("path", { d: `M${x1} ${y1} C${mx} ${y1} ${mx} ${y2} ${x2 - 2} ${y2}`,
      class: tight ? "d-edge d-edge-crit" : "d-edge", "marker-end": `url(#${tight ? "arrow-crit" : "arrow"})` }));
  });
  tasks.forEach((t) => {
    const p = pos.get(t.id);
    const g = svgEl("g", { transform: `translate(${p.x} ${p.y})` });
    g.append(svgEl("rect", { width: nodeW, height: nodeH, rx: 8, class: `d-node d-${kindOf(t)}` }));
    g.append(svgEl("text", { x: 12, y: 22, class: "d-title" }, clip(t.title, 24)));
    g.append(svgEl("text", { x: 12, y: 40, class: "d-sub" },
                   fill(L10.sub, { from: t.es + 1, to: t.ef, slack: t.slack })));
    g.append(svgEl("title", {}, `${t.title} (${t.assignee})`));
    svg.append(g);
  });
  host.replaceChildren(svg);
}

document.addEventListener("DOMContentLoaded", () => {
  const raw = document.getElementById("chart-data");
  if (!raw) return;
  const data = JSON.parse(raw.textContent);
  const g = document.getElementById("gantt"), d = document.getElementById("dag");
  if (g) renderGantt(g, data);
  if (d) renderDag(d, data);
});

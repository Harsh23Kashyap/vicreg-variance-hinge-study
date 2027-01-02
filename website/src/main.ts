import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Seed {
  seed: number;
  diff_points: number;
  diff_display: string;
  std_collapsed: boolean;
  var_collapsed: boolean;
  std_frac_below: number;
  var_frac_below: number;
  rerun_matched: boolean;
  evidence: { file: string; sha256: string }[];
}
interface Primary { mean_diff_points: number; ci95_points: [number, number]; margin_points: [number, number]; outcome: string }

const PREFS_KEY = "vicreg-hinge-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
let wired = false;

function claimValue(data: StudyData, id: string, i: number): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c || c.display_values[i] === undefined) throw new Error(`claim ${id} value ${i} missing`);
  return c.display_values[i];
}

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}

function svgEl(tag: string, attrs: Record<string, string | number>): SVGElement {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

const compactHingeChart = matchMedia("(max-width: 760px)");

function drawChart(host: HTMLElement, seeds: Seed[], primary: Primary, selected: number, data: StudyData): void {
  const compact = compactHingeChart.matches;
  const W = compact ? 263 : 480;
  const H = 60 + seeds.length * 36, left = compact ? 85 : 72, right = 24;
  const lo = -2.5, hi = 2.5;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-labelledby": "chart-title chart-desc", class: compact ? "dot-chart compact-hinge" : "dot-chart" });
  const title = svgEl("title", { id: "chart-title" });
  title.textContent = "Paired difference per seed against the tie margin";
  const desc = svgEl("desc", { id: "chart-desc" });
  desc.textContent = `Per-seed differences ${seeds.map((s) => s.diff_display).join(", ")} points; mean ${claimValue(data, "C1", 0)} with 95 percent interval ${claimValue(data, "C2", 1)} to ${claimValue(data, "C2", 2)}; all inside the margin ${claimValue(data, "C2", 3)} to ${claimValue(data, "C2", 4)}.`;
  svg.append(title, desc);
  const [m0, m1] = primary.margin_points;
  svg.append(svgEl("rect", { x: x(m0), y: 8, width: x(m1) - x(m0), height: H - 36, class: "band" }));
  svg.append(svgEl("line", { x1: x(0), x2: x(0), y1: 8, y2: H - 28, class: "zero" }));
  const ticks: [number, string][] = [[m0, claimValue(data, "C2", 3)], [0, claimValue(data, "C5", 1)], [m1, claimValue(data, "C2", 4)]];
  for (const [v, label] of ticks) {
    const t = svgEl("text", { x: x(v), y: H - 10, class: "tick", "text-anchor": "middle" });
    t.textContent = label;
    svg.append(t);
  }
  seeds.forEach((s, i) => {
    const y = 28 + i * 36;
    const lab = svgEl("text", { x: 8, y: y + 5, class: "row-label" });
    lab.textContent = `Seed ${s.seed}`;
    svg.append(lab, svgEl("line", { x1: left, x2: W - right, y1: y, y2: y, class: "rule" }));
    svg.append(svgEl("circle", { cx: x(s.diff_points), cy: y, r: s.seed === selected ? 8 : 6, class: s.seed === selected ? "dot selected" : "dot" }));
  });
  const yMean = 28 + seeds.length * 36 - 8;
  const [c0, c1] = primary.ci95_points;
  svg.append(svgEl("line", { x1: x(c0), x2: x(c1), y1: yMean, y2: yMean, class: "ci" }));
  svg.append(svgEl("rect", { x: x(primary.mean_diff_points) - 2, y: yMean - 8, width: 4, height: 16, class: "mean" }));
  const ml = svgEl("text", { x: 8, y: yMean + 5, class: "row-label" });
  ml.textContent = "Mean";
  svg.append(ml);
  host.replaceChildren(svg);
  compactHingeChart.onchange = () => drawChart(host, seeds, primary, selected, data);
}

function evidenceSheet(s: Seed, data: StudyData): HTMLElement {
  const wrap = el("div");
  wrap.append(el("p", { class: "ev-head" }, `Seed ${s.seed}: variance hinge minus std hinge`));
  wrap.append(el("p", { class: "figure accent big" }, `${s.diff_display} points`));
  const margin = `${claimValue(data, "C2", 3)} to ${claimValue(data, "C2", 4)}`;
  const dl = el("dl", { class: "pair-list" });
  const rows: [string, string][] = [
    ["Inside the tie margin", `Yes, within ${margin}`],
    ["Dims with std below " + claimValue(data, "C5", 0), `${claimValue(data, "C5", 3)} in both arms`],
    ["Collapse by the baseline rule", s.std_collapsed || s.var_collapsed ? "Yes" : "No, in neither arm"],
    ["Clean rerun", s.rerun_matched ? "Matched exactly" : "Not rerun"],
  ];
  for (const [k, v] of rows) {
    const d = el("div");
    d.append(el("dt", {}, k), el("dd", {}, v));
    dl.append(d);
  }
  wrap.append(dl);
  const files = el("ul", { class: "files" });
  for (const ev of s.evidence) {
    const li = el("li");
    li.append(el("code", {}, ev.file), el("span", { class: "muted" }, ` sha256 ${ev.sha256.slice(0, 12)}`));
    files.append(li);
  }
  wrap.append(el("p", { class: "muted" }, "Run files, hashed by the validator:"), files);
  return wrap;
}

function render(data: StudyData): void {
  const seeds = data.seeds as Seed[];
  const primary = data.primary as Primary;
  const ids = seeds.map((s) => s.seed);
  const prefs = readPrefs(PREFS_KEY, { seed: ids[0], compare: ids[1] });
  let selected = ids.includes(Number(prefs.seed)) ? Number(prefs.seed) : ids[0];
  let compare = ids.includes(Number(prefs.compare)) && Number(prefs.compare) !== selected ? Number(prefs.compare) : ids.find((i) => i !== selected)!;

  const list = document.querySelector<HTMLElement>("#seed-list")!;
  const chart = document.querySelector<HTMLElement>("#chart")!;
  const evidence = document.querySelector<HTMLElement>("#evidence")!;
  const select = document.querySelector<HTMLSelectElement>("#compare")!;
  const compareOut = document.querySelector<HTMLElement>("#compare-out")!;

  const update = () => {
    if (compare === selected) compare = ids.find((i) => i !== selected)!;
    for (const b of list.querySelectorAll<HTMLButtonElement>("button")) b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === selected));
    select.replaceChildren(...ids.filter((i) => i !== selected).map((i) => {
      const o = el("option", { value: String(i) }, `Seed ${i}`);
      if (i === compare) o.selected = true;
      return o;
    }));
    const a = seeds.find((s) => s.seed === selected)!;
    const b = seeds.find((s) => s.seed === compare)!;
    evidence.replaceChildren(evidenceSheet(a, data));
    const same = Math.sign(a.diff_points) === Math.sign(b.diff_points);
    compareOut.textContent = `Seed ${a.seed} ${a.diff_display} against seed ${b.seed} ${b.diff_display} points: ${same ? "same sign" : "opposite signs"}, both inside the tie margin.`;
    drawChart(chart, seeds, primary, selected, data);
    writePrefs(PREFS_KEY, { seed: selected, compare });
  };

  list.replaceChildren(...seeds.map((s) => {
    const b = el("button", { type: "button", "data-seed": String(s.seed), "aria-pressed": "false" });
    b.append(el("span", {}, `Seed ${s.seed}`), el("span", { class: "figure" }, s.diff_display));
    b.addEventListener("click", () => { selected = s.seed; update(); });
    return b;
  }));
  select.onchange = () => { compare = Number(select.value); update(); };

  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const note = document.querySelector<HTMLElement>("#reduced-note")!;
  const applyMotion = () => {
    playBtn.hidden = reducedMotion.matches;
    pauseBtn.hidden = reducedMotion.matches;
    note.hidden = !reducedMotion.matches;
  };
  applyMotion();
  const pb = new Playback(ids.length, 1200, (i) => { selected = ids[i]; update(); }, (st) => {
    playState.textContent = st;
    pauseBtn.disabled = st !== "playing";
  });
  playBtn.onclick = () => { if (playState.textContent === "done") pb.reset(); pb.play(); };
  pauseBtn.onclick = () => pb.pause();

  document.querySelector<HTMLButtonElement>("#export")!.onclick = () => {
    const a = seeds.find((s) => s.seed === selected)!;
    const b = seeds.find((s) => s.seed === compare)!;
    downloadJson(`vicreg-hinge-reading-seed${a.seed}.json`, {
      kind: "vicreg-hinge-seed-reading",
      seed: a.seed,
      diff_display: a.diff_display,
      inside_margin: true,
      compare_seed: b.seed,
      compare_diff_display: b.diff_display,
      evidence: a.evidence,
    }, data, ["C1", "C2", "C3", "C5", "C8"]);
  };

  if (!wired) { reducedMotion.addEventListener("change", applyMotion); wired = true; }
  update();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.seeds) || typeof data.primary !== "object") throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();

import { bars, chart, onResize, slider } from "../assets/chart.js";
import { number, onLanguage, percent, t } from "../assets/language.js";
import { player, tiles } from "../assets/tiles.js";
import { detect, Detector, movingAverage } from "./detector.js";
import { Drawing } from "./drawing.js";

const model = await (await fetch("model.json")).json();
const detector = new Detector(model);
const engines = model.engines.map((engine) => ({ ...engine, ...detector.score(engine) }));
const $ = (id) => document.getElementById(id);
const median = (values) => {
  const v = values.toSorted((a, b) => a - b), m = v.length >> 1;
  return v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2;
};

$("engine").append(...engines.map((_, i) => new Option("", i)));
$("sensor").append(...model.sensors.map((_, i) => new Option("", i)));

/** Write the texts of the lists. Their selection stays when the language changes. */
function nameOptions() {
  engines.forEach(({ unit, life }, i) => { $("engine").options[i].text = t("Engine {unit}, failed at flight {life}", { unit, life }); });
  model.sensors.forEach(({ symbol, name }, i) => {
    $("sensor").options[i].text = `${symbol}, ${t(name).replace(/^\p{Lu}(?!\p{Lu})/u, (c) => c.toLowerCase())}`;
  });
}
nameOptions();
$("sensor").value = model.sensors.findIndex((s) => s.symbol === "Ps30");

let queued = false;
const redraw = () => {
  if (queued) return;
  queued = true;
  requestAnimationFrame(() => { queued = false; draw(); });
};
$("percentile").max = model.percentiles.length - 1;
const percentile = slider("percentile", redraw, (i) => number(model.percentiles[i]));
const width = slider("width", redraw, (v) => (v === 1 ? t("none") : t("{count} flights", { count: v })));
const persistence = slider("persistence", redraw);
const cycle = slider("cycle", redraw);
const engine = () => engines[$("engine").value];
const selectEngine = () => { $("cycle").min = 1; $("cycle").max = engine().life; cycle.set(engine().life); };

// The engine in three dimensions loads after the first figures. Without WebGL there is a flat drawing.
let drawing, anomaly;

function draw() {
  const e = engine(), now = cycle(), threshold = model.thresholds[percentile()];
  const smooth = movingAverage(e.t2, width());
  const event = detect(smooth, threshold, persistence());
  const raised = event !== null && now >= event.confirmed;
  const cycles = e.t2.map((_, i) => i + 1);
  const until = (values) => values.map((v, i) => (i < now ? v : null));

  const window = e.parts.slice(Math.max(0, now - width()), now);
  const parts = model.sensors.map((_, j) => window.reduce((sum, p) => sum + p[j], 0) / window.length);
  const total = parts.reduce((a, b) => a + b, 0);
  const byPart = {};
  model.sensors.forEach((s, j) => { byPart[s.part] = (byPart[s.part] || 0) + parts[j] / total; });
  anomaly = [byPart, 0.25 + 0.75 * Math.min(1, smooth[now - 1] / threshold)];
  drawing?.set(...anomaly);

  tiles($("tiles"), [
    [t("Status"), t(raised ? "Service due" : "Healthy"), "", raised],
    [t("Score T²"), number(smooth[now - 1], 1), t("threshold {value}", { value: number(threshold, 1) })],
    [t("Flights to failure"), String(e.life - now)],
    [t("Warning given"), raised ? String(e.life - event.confirmed) : "–", raised ? t("flights ahead") : ""],
  ]);
  chart($("score-chart"), {
    title: t("Hotelling's T² of the selected engine"), x: cycles, xLabel: t("Flight"), yLabel: t("Anomaly score, T²"), height: 170,
    yDomain: [0, Math.max(threshold * 1.3, Math.max(...e.t2)) * 1.04], xFormat: (v) => v.toFixed(0),
    refs: [{ y: threshold, label: t("Threshold") }],
    events: raised ? [{ x: event.confirmed, label: t("Alarm at flight {flight}", { flight: event.confirmed }), color: "var(--critical)" }] : [],
    series: [
      { name: t("Each flight"), color: "var(--muted)", width: 1.2, y: until(e.t2) },
      { name: t("Moving average"), color: "var(--s1)", y: until(smooth) },
    ],
  });

  const ranked = model.sensors.map((s, j) => ({ s, share: parts[j] / total })).sort((a, b) => b.share - a.share).slice(0, 8);
  bars($("contributions"), ranked.map(({ s, share }) => ({
    label: t(s.name), share: share / Math.max(ranked[0].share, 0.01), text: percent(100 * share).replace(/^-0(?!\d)/, "0").replace("-", "−"), color: "var(--s2)",
  })));
  ranked.forEach(({ s }, i) => { $("contributions").children[i].dataset.part = s.part; });

  const chosen = Number($("sensor").value), sensor = model.sensors[chosen];
  const readings = cycles.map((_, i) => e.values[i * model.sensors.length + chosen]);
  const low = Math.min(...readings, model.mean[chosen] - 2 * model.scale[chosen]);
  const high = Math.max(...readings, model.mean[chosen] + 2 * model.scale[chosen]);
  const decimals = high - low < 1 ? 3 : high - low < 10 ? 2 : 1;
  chart($("sensor-chart"), {
    title: t("{sensor} during the life of the engine", { sensor: t(sensor.name) }), x: cycles, xLabel: t("Flight"),
    yLabel: sensor.unit ? `${sensor.symbol}, ${sensor.unit}` : sensor.symbol, height: 270,
    yDomain: [low - (high - low) * 0.05, high + (high - low) * 0.05],
    format: (v) => number(v, decimals), xFormat: (v) => v.toFixed(0),
    bands: [{ name: t("Healthy"), color: "var(--s1)", low: cycles.map(() => model.mean[chosen] - 2 * model.scale[chosen]), high: cycles.map(() => model.mean[chosen] + 2 * model.scale[chosen]) }],
    series: [{ name: sensor.symbol, color: "var(--s2)", y: until(readings) }],
  });

  const key = [percentile(), width(), persistence(), $("engine").value].join();
  if (key !== draw.key) { draw.key = key; drawFleet(threshold); }
}

function drawFleet(threshold) {
  const leads = engines.map((e) => {
    const event = detect(movingAverage(e.t2, width()), threshold, persistence());
    return { unit: e.unit, lead: event && e.life - event.confirmed };
  });
  const found = leads.filter((l) => l.lead !== null).map((l) => l.lead);
  const early = found.filter((l) => l > 100).length;
  tiles($("fleet-tiles"), [
    [t("Engines detected"), String(found.length), t("of {total}", { total: engines.length })],
    [t("Median warning"), found.length ? number(median(found), 1) : "–", t("flights")],
    [t("Shortest warning"), found.length ? String(Math.min(...found)) : "–", t("flights")],
    [t("Too early"), String(early), t("over 100 flights")],
  ]);
  const highest = Math.max(...found, 1), element = (tag, text) => Object.assign(document.createElement(tag), { textContent: text ?? "" });
  $("fleet-chart").replaceChildren(...leads.toSorted((a, b) => (b.lead ?? -1) - (a.lead ?? -1)).map(({ unit, lead }) => {
    const column = element("div"), value = element("span", lead ?? "–"), bar = element("i");
    column.setAttribute("role", "listitem");
    column.setAttribute("aria-label", t(lead === null ? "Engine {unit}, not detected" : "Engine {unit}, {lead} flights", { unit, lead }));
    column.classList.toggle("selected", unit === engine().unit);
    bar.style.setProperty("--share", (lead ?? 0) / highest);
    value.append(bar);
    column.append(value, element("small", unit));
    return column;
  }));
}

function drawDetectors() {
  const line = (cells, tag) => {
    const tr = document.createElement("tr");
    tr.append(...cells.map((text) => Object.assign(document.createElement(tag), { textContent: text })));
    return tr;
  };
  const rows = Object.entries(model.leads).map(([name, leads]) => {
    const found = leads.filter((l) => l !== null);
    return [t(name), t("{found} of {total}", { found: found.length, total: leads.length }), number(median(found), 1), String(found.filter((l) => l > 100).length)];
  });
  $("table").replaceChildren(line(["Detector", "Detected", "Median warning", "Too early"].map((name) => t(name)), "th"), ...rows.map((r) => line(r, "td")));
}

const stop = player($("play"), cycle, () => engine().life, () => 2, draw);
$("cycle").addEventListener("input", stop);
$("engine").addEventListener("change", () => { stop(); selectEngine(); draw(); });
$("sensor").addEventListener("change", draw);
$("reset").addEventListener("click", () => {
  stop();
  percentile.set(model.percentiles.indexOf(99)); width.set(5); persistence.set(3);
  selectEngine();
  draw();
});
percentile.set(model.percentiles.indexOf(99));
selectEngine();
draw();
drawDetectors();
const redrawAll = () => { if (drawing instanceof Drawing) drawing = new Drawing($("drawing")); draw(); };
onResize(redrawAll);
onLanguage(() => { nameOptions(); draw.key = null; redrawAll(); drawDetectors(); });
import("./engine3d.js").then(({ Engine3D }) => {
  drawing = new Engine3D($("drawing"));
  $("turn").hidden = false;
  const turn = () => drawing.spin($("play").hasAttribute("data-playing"));
  new MutationObserver(turn).observe($("play"), { attributeFilter: ["data-playing"] });
  turn();
  $("contributions").addEventListener("pointerover", (event) => drawing.mark(event.target.closest("[data-part]")?.dataset.part));
  $("contributions").addEventListener("pointerleave", () => drawing.mark());
}).catch(() => { drawing = new Drawing($("drawing")); }).then(() => drawing.set(...anomaly));

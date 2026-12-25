import { bars, chart, onResize, slider } from "../assets/chart.js";
import { player, tiles } from "../assets/tiles.js";
import { Intake } from "./intake.js";
import { AirFlowTwin, clogging, gaussianNoise } from "./twin.js";

const model = await (await fetch("model.json")).json();
const twin = new AirFlowTwin(model);
const { trip } = model;
const count = trip.t.length, end = trip.t[count - 1], cleanEnd = model.cleanEnd * end;
const point = (i) => ({ rpm: trip.rpm[i], load: trip.load[i], map: trip.map[i], iat: trip.iat[i], speed: trip.speed[i] });
const predictions = trip.t.map((_, i) => twin.predict(point(i)));
const expected = predictions.map((p) => p.mean);
const minutes = trip.t.map((t) => t / 60);
const noise = gaussianNoise(count);
const $ = (id) => document.getElementById(id);
const colours = ["var(--s1)", "var(--s2)", "var(--s3)"];
const clock = (s) => `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, "0")}`;

// Trip replay
const intake = new Intake($("intake"));
const percent = (v) => `${v} %`;
$("time").max = count - 1;
$("time").value = count - 1;
let queued = false;
const replay = () => {
  if (queued) return;
  queued = true;
  requestAnimationFrame(() => { queued = false; drawReplay(); });
};
const final = slider("final", replay, percent);
const start = slider("start", replay, (v) => `${clock(v)} min`);
const sensorNoise = slider("noise", replay, percent);
const windowS = slider("window", replay, (v) => `${clock(v)} min`);
const level = slider("level", replay, percent);
const time = slider("time", replay, (i) => `${clock(trip.t[i])} min`);

function drawReplay() {
  const now = time();
  const imposed = trip.t.map((t) => (final() / 100) * Math.max(0, Math.min(1, (t - start()) / (end - start()))));
  const measured = trip.maf.map((v, i) => v * (1 - imposed[i]) + (trip.t[i] > cleanEnd ? noise[i] * v * sensorNoise() / 100 : 0));
  const { index, alarm } = clogging({ t: trip.t, measured, expected, windowS: windowS(), level: level() / 100, start: cleanEnd });
  const until = (values) => values.map((v, i) => (i <= now ? v : null));
  const raised = alarm !== null && trip.t[now] >= alarm;

  intake.set({ measured: measured[now], expected: expected[now], clogging: imposed[now], throttle: Math.min(1, trip.map[now] / 100) });
  tiles($("tiles"), [
    ["Measured flow", measured[now].toFixed(1), "g/s"],
    ["Expected, clean filter", expected[now].toFixed(1), "g/s"],
    ["Clogging index", index[now] === null ? "–" : (100 * index[now]).toFixed(1), "%"],
    ["Filter", raised ? "Replace" : "In service", "", raised],
  ]);
  const shade = [{ from: 0, to: (model.trainEnd * end) / 60, label: "Training" }];
  const events = [{ x: start() / 60, label: "Clogging starts", color: "var(--ink-2)" }];
  chart($("flow-chart"), {
    title: "Measured and expected air flow during the trip", x: minutes, xLabel: "Minute", yLabel: "Air flow, g/s",
    yDomain: [0, 60], shade, events,
    bands: [{ name: "±2σ", color: "var(--s1)", low: until(predictions.map((p) => Math.max(0, p.mean - 2 * p.sigma))), high: until(predictions.map((p) => p.mean + 2 * p.sigma)) }],
    series: [
      { name: "Expected, clean filter", color: "var(--s1)", y: until(expected) },
      { name: "Measured", color: "var(--s2)", y: until(measured) },
    ],
  });
  if (raised) events.push({ x: alarm / 60, label: `Alarm at ${clock(alarm)}`, color: "var(--critical)", row: 1 });
  chart($("index-chart"), {
    title: "Clogging index estimated by the model", x: minutes, xLabel: "Minute", yLabel: "Clogging, %",
    yDomain: [-10, 60], shade, events, refs: [{ y: level(), label: `Alarm level, ${level()} %` }],
    series: [
      { name: "Estimated by the model", color: "var(--s1)", y: until(index.map((v) => (v === null ? null : 100 * v))) },
      { name: "Imposed clogging", color: "var(--s2)", y: until(imposed.map((v) => 100 * v)) },
    ],
  });
}

const stop = player($("play"), time, () => count - 1, () => 2, drawReplay);
$("time").addEventListener("input", stop);
$("reset").addEventListener("click", () => {
  stop();
  final.set(25); start.set(1080); sensorNoise.set(2); windowS.set(300); level.set(20); time.set(count - 1);
  drawReplay();
});

// Operating point
const names = ["rpm", "load", "map", "iat", "speed"];
const units = { rpm: "rpm", load: "%", map: "kPa", iat: "°C", speed: "km/h" };
const inputs = {};
for (const name of names) {
  $(name).min = Math.floor(Math.min(...trip[name]));
  $(name).max = Math.ceil(Math.max(...trip[name]));
  inputs[name] = slider(name, () => { $("preset").value = ""; drawPoint(); }, (v) => `${v} ${units[name]}`);
}
// One typical sample of the trip per regime: the one its expert dominates with a median flow.
const presets = model.experts.map((expert, k) => {
  const own = predictions.map((p, i) => [i, p]).filter(([, p]) => p.weights[k] > 0.8).sort((a, b) => a[1].mean - b[1].mean);
  return { name: expert.name, ...point(own[Math.floor(own.length / 2)][0]) };
});
$("preset").append(new Option("Custom", ""), ...presets.map((p, k) => new Option(p.name, k)));
const choose = (k) => { for (const name of names) inputs[name].set(presets[k][name]); drawPoint(); };
$("preset").addEventListener("change", (event) => event.target.value !== "" && choose(event.target.value));

function drawPoint() {
  const at = Object.fromEntries(names.map((name) => [name, inputs[name]()]));
  const p = twin.predict(at);
  tiles($("point"), [
    ["Expected flow", p.mean.toFixed(2), "g/s"],
    ["Uncertainty", `±${(2 * p.sigma).toFixed(2)}`, "g/s, two deviations"],
    ["A 20 % clogged filter would give", (0.8 * p.mean).toFixed(2), "g/s"],
  ]);
  const highest = Math.max(...p.means, 1);
  bars($("weights"), model.experts.map((e, k) => ({ label: e.name, share: p.weights[k], text: `${(100 * p.weights[k]).toFixed(0)} %`, color: colours[k] })));
  bars($("outputs"), model.experts.map((e, k) => ({ label: e.name, share: p.means[k] / highest, text: p.means[k].toFixed(1), color: colours[k] })));
  const low = Number($("map").min), high = Number($("map").max);
  const x = Array.from({ length: 80 }, (_, i) => low + ((high - low) * i) / 79);
  const sweep = x.map((map) => twin.predict({ ...at, map }));
  chart($("sweep"), {
    title: "Expected flow when only the manifold pressure changes", x, xLabel: "Manifold pressure, kPa", yLabel: "Expected flow, g/s",
    height: 230, xFormat: (v) => v.toFixed(0),
    bands: [{ name: "±2σ", color: "var(--s1)", low: sweep.map((s) => s.mean - 2 * s.sigma), high: sweep.map((s) => s.mean + 2 * s.sigma) }],
    series: [{ name: "Expected flow", color: "var(--s1)", y: sweep.map((s) => s.mean) }],
    events: [{ x: at.map, label: "Selected point" }],
  });
}

$("preset").value = "1";
choose(1);
drawReplay();
onResize(() => { drawReplay(); drawPoint(); });

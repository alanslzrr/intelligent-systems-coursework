import { bars, chart, onResize, slider } from "../assets/chart.js";
import { number, onLanguage, percent, t, translate } from "../assets/language.js";
import { player, tiles } from "../assets/tiles.js";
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
const clock = (s) => `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, "0")}`;

// Trip replay
const whole = (v) => percent(v);
$("time").max = count - 1;
$("time").value = count - 1;
let queued = false, intake, air;
const replay = () => {
  if (queued) return;
  queued = true;
  requestAnimationFrame(() => { queued = false; drawReplay(); });
};
const final = slider("final", replay, whole);
const start = slider("start", replay, (v) => `${clock(v)} min`);
const sensorNoise = slider("noise", replay, (v) => percent(v, v % 1 ? 1 : 0));
const windowS = slider("window", replay, (v) => `${clock(v)} min`);
const level = slider("level", replay, whole);
const time = slider("time", replay, (i) => `${clock(trip.t[i])} min`);

function drawReplay() {
  const now = time();
  const imposed = trip.t.map((t) => (final() / 100) * Math.max(0, Math.min(1, (t - start()) / (end - start()))));
  const measured = trip.maf.map((v, i) => v * (1 - imposed[i]) + (trip.t[i] > cleanEnd ? noise[i] * v * sensorNoise() / 100 : 0));
  const { index, alarm } = clogging({ t: trip.t, measured, expected, windowS: windowS(), level: level() / 100, start: cleanEnd });
  const until = (values) => values.map((v, i) => (i <= now ? v : null));
  const raised = alarm !== null && trip.t[now] >= alarm;

  air = { measured: measured[now], expected: expected[now], clogging: imposed[now], throttle: Math.min(1, trip.map[now] / 100) };
  intake?.set(air);
  tiles($("tiles"), [
    [t("Clogging index"), index[now] === null ? "–" : percent(100 * index[now], 1).replace("-", "−")],
    [t("Filter"), t(raised ? "Replace" : "In service"), "", raised],
    [t("Measured now"), number(measured[now], 1), "g/s"],
    [t("Expected now"), number(expected[now], 1), "g/s"],
  ]);
  const shade = [{ from: 0, to: (model.trainEnd * end) / 60, label: t("Training") }];
  const events = [{ x: start() / 60, label: t("Clogging starts"), color: "var(--ink-2)", row: 2 }];
  chart($("flow-chart"), {
    title: t("Measured and expected air flow during the trip"), x: minutes, xLabel: t("Minute"), yLabel: t("Air flow, g/s"),
    yDomain: [0, 60], shade, events, xFormat: (v) => clock(60 * v),
    bands: [{ color: "var(--s1)", low: until(predictions.map((p) => Math.max(0, p.mean - 2 * p.sigma))), high: until(predictions.map((p) => p.mean + 2 * p.sigma)) }],
    series: [
      { name: t("Expected"), color: "var(--s1)", width: 1.5, y: until(expected) },
      { name: t("Measured"), color: "var(--s2)", width: 1.5, y: until(measured) },
    ],
  });
  if (raised) {
    const warning = { x: alarm / 60, label: t("Alarm at {time}", { time: clock(alarm) }), color: "var(--critical)" };
    (alarm < start() ? warning : events[0]).side = "left";
    events.push(warning);
  }
  chart($("index-chart"), {
    title: t("Clogging index estimated by the model"), x: minutes, xLabel: t("Minute"), yLabel: t("Clogging index, %"), height: 210,
    yDomain: [-10, 60], shade, events, xFormat: (v) => clock(60 * v), refs: [{ y: level(), label: t("Alarm level") }],
    series: [
      { name: t("Estimated"), color: "var(--s1)", y: until(index.map((v) => (v === null ? null : 100 * v))) },
      { name: t("Simulated"), color: "var(--s2)", y: until(imposed.map((v) => 100 * v)) },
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
  inputs[name] = slider(name, () => { $("preset").value = ""; drawPoint(); }, (v) => (units[name] === "%" ? percent(v) : `${v} ${units[name]}`));
}
// One typical sample of the trip per regime: the one its expert dominates with a median flow.
const presets = model.experts.map((expert, k) => {
  const own = predictions.map((p, i) => [i, p]).filter(([, p]) => p.weights[k] > 0.8).sort((a, b) => a[1].mean - b[1].mean);
  return { name: expert.name, ...point(own[Math.floor(own.length / 2)][0]) };
});
$("preset").append(new Option("Custom", ""), ...presets.map((p, k) => new Option(p.name, k)));
translate($("preset"));
const choose = (k) => { for (const name of names) inputs[name].set(presets[k][name]); drawPoint(); };
$("preset").addEventListener("change", (event) => event.target.value !== "" && choose(event.target.value));

function drawPoint() {
  const at = Object.fromEntries(names.map((name) => [name, inputs[name]()]));
  const p = twin.predict(at);
  tiles($("point"), [
    [t("Expected flow"), number(p.mean, 2), "g/s"],
    [t("Uncertainty"), `±${number(2 * p.sigma, 2)}`, "g/s, 2σ"],
    [t("With a 20% clogged filter"), number(0.8 * p.mean, 2), "g/s"],
  ]);
  const highest = Math.max(...p.means, 1);
  bars($("weights"), model.experts.map((e, k) => ({ label: t(e.name), share: p.weights[k], text: percent(100 * p.weights[k]) })));
  bars($("outputs"), model.experts.map((e, k) => ({ label: t(e.name), share: p.means[k] / highest, text: number(p.means[k], 1) })));
  const low = Number($("map").min), high = Number($("map").max);
  const x = Array.from({ length: 80 }, (_, i) => low + ((high - low) * i) / 79);
  const sweep = x.map((map) => twin.predict({ ...at, map }));
  chart($("sweep"), {
    title: t("Expected flow when only the manifold pressure changes"), x, xLabel: t("Manifold pressure, kPa"), yLabel: t("Expected flow, g/s"),
    height: 230, xFormat: (v) => v.toFixed(0),
    bands: [{ color: "var(--s1)", low: sweep.map((s) => s.mean - 2 * s.sigma), high: sweep.map((s) => s.mean + 2 * s.sigma) }],
    series: [{ name: t("Expected flow"), color: "var(--s1)", y: sweep.map((s) => s.mean) }],
    events: [{ x: at.map, label: t("Selected point") }],
  });
}

$("preset").value = "1";
choose(1);
drawReplay();
// The drawing in three dimensions loads after the first figures. Without WebGL there is a flat one.
import("./intake3d.js").then(({ Intake3D }) => new Intake3D($("intake")))
  .catch(async () => { $("turn").hidden = true; return new (await import("./intake.js")).Intake($("intake")); })
  .then((drawing) => { intake = drawing; intake.set(air); });
const redrawAll = () => { drawReplay(); drawPoint(); };
onResize(redrawAll);
onLanguage(redrawAll);

import { chart, onResize, slider } from "../assets/chart.js";
import { current, number, onLanguage, percent, t, translate } from "../assets/language.js";
import { player, segmented, tiles } from "../assets/tiles.js";
import { integrate } from "./ode.js";

const data = await (await fetch("model.json")).json();
const EVERY = 0.25;
const $ = (id) => document.getElementById(id);
const NS = "http://www.w3.org/2000/svg";

// Shaft with two cabs, the measured one and the one that follows the equations, at the scale of the height chart.
const TOP = 26, BOTTOM = 220, CAB = 34;
const shaft = (() => {
  const add = (parent, name, attributes, text) => {
    const element = document.createElementNS(NS, name);
    for (const key in attributes) element.setAttribute(key, attributes[key]);
    if (text) element.textContent = text;
    parent.append(element);
    return element;
  };
  const svg = add($("shaft"), "svg", { viewBox: "0 0 196 260", role: "img", "aria-label": "Elevator shafts with the measured cab next to the cab simulated with the equations" });
  const cabs = [["Measured", 0, "var(--s1)"], ["Equations", 104, "var(--s2)"]].map(([label, x, colour]) => {
    add(svg, "rect", { x: x + 0.5, y: TOP, width: 91, height: BOTTOM - TOP, fill: "var(--sunken)", stroke: "var(--line)" });
    add(svg, "text", { x: x + 46, y: 238, "text-anchor": "middle", fill: "var(--ink-2)", "font-size": 13 }, label);
    const cable = add(svg, "line", { x1: x + 46, x2: x + 46, y1: TOP, y2: TOP, stroke: "var(--ink-2)", "stroke-width": 1.5 });
    const cab = add(svg, "g", {});
    add(cab, "rect", { x: x + 21, y: 0, width: 50, height: CAB, fill: colour });
    add(cab, "rect", { x: x + 45, y: 5, width: 2, height: CAB - 5, fill: "var(--surface)" });
    return { cab, cable };
  });
  translate($("shaft"));
  return (heights, low, high) => heights.forEach((h, i) => {
    const floor = BOTTOM - ((h - low) / (high - low)) * (BOTTOM - TOP);
    const at = Math.max(TOP, Math.min(BOTTOM - CAB, floor - CAB));
    cabs[i].cab.setAttribute("transform", `translate(0 ${at})`);
    cabs[i].cable.setAttribute("y2", at);
  });
})();

const update = () => { rebuild(); draw(); };
const chosen = segmented("trip", [["ascent", "Ascent, 7.7 m"], ["descent", "Descent, 8.8 m"]], () => { stop(); showKept(); update(); });
const from = segmented("from", [["moving", "Motion"], ["recording", "Rest"]], () => { stop(); update(); });
let position = 0;
const push = slider("push", update, (v) => `${v > 0 ? "+" : v < 0 ? "−" : ""}${percent(Math.abs(v))}`);
const time = slider("time", () => draw(), (i) => `${number(i * EVERY, 2)} s`);
let state;

function rebuild() {
  const trip = data[chosen()];
  const model = trip.candidates[position];
  const first = from() === "moving" ? trip.first : 0;
  const start = trip.time[first], end = trip.time.at(-1);
  const path = integrate(model, [trip.h[first], trip.v[first] * (1 + push() / 100)], start, end, EVERY);
  const steps = Math.round((end - start) / EVERY) + 1;
  const measured = trip.time.slice(first).map((_, i) => [trip.h[first + i], trip.v[first + i]]);
  const complete = path.length === steps;
  const rmse = [0, 1].map((k) => (complete
    ? Math.sqrt(measured.reduce((sum, m, i) => sum + (path[i / EVERY][k] - m[k]) ** 2, 0) / measured.length) : null));
  const ranges = [trip.h, trip.v].map((s) => { const own = s.slice(trip.first); return Math.max(...own) - Math.min(...own); });
  state = { trip, model, start, end, path, steps, measured, rmse, accepted: complete && rmse[0] / ranges[0] <= 0.1 && rmse[1] / ranges[1] <= 0.15 };
  $("time").max = steps - 1;
  time.set(steps - 1);

  drawEquations();
}

function drawEquations() {
  const { model } = state;
  const pretty = (text) => text.replaceAll("^2", "²").replaceAll("^3", "³").replaceAll("-", "−").replaceAll(".", current() === "es" ? "," : ".");
  $("equations").replaceChildren(`dh/dt = ${pretty(model.dh_dt)}`, document.createElement("br"), `dv/dt = ${pretty(model.dv_dt)}`);
  drawCandidates();
}

function draw() {
  const { trip, model, start, end, path, steps, measured, rmse, accepted } = state;
  const now = time(), x = Array.from({ length: steps }, (_, i) => i * EVERY);
  tiles($("tiles"), [
    [t("Height error"), rmse[0] === null ? t("Diverges") : number(rmse[0], 2), rmse[0] === null ? "" : "m"],
    [t("Velocity error"), rmse[1] === null ? t("Diverges") : number(rmse[1], 3), rmse[1] === null ? "" : "m/s"],
    [t("Error limits"), t(accepted ? "Passed" : "Not passed"), "", !accepted],
    [t("Terms"), String(model.terms), position === trip.selected ? t("selected option") : ""],
  ]);
  const at = now * EVERY, before = Math.min(measured.length - 1, Math.floor(at)), after = Math.min(measured.length - 1, before + 1);
  const height = measured[before][0] + (measured[after][0] - measured[before][0]) * (at - before);
  const low = Math.min(...trip.h) - 0.5, high = low + (Math.max(...trip.h) - low) * 1.27;
  shaft([height, path[Math.min(now, path.length - 1)][0]], low, high);
  [["height-chart", t("Height, m"), 0, 2], ["velocity-chart", t("Velocity, m/s"), 1, 3]].forEach(([id, label, k, digits]) => {
    const values = measured.map((m) => m[k]), span = Math.max(...values) - Math.min(...values);
    chart($(id), {
      title: t("{quantity}: measured and integrated", { quantity: label }), x, xLabel: t("Second of the trip"), yLabel: label,
      yDomain: k ? [Math.min(...values) - span * 0.35, Math.max(...values) + span * 0.35] : [low, high], format: (v) => number(v, digits), xFormat: (v) => number(v, 2), legend: k === 1,
      series: [
        { name: t("Measured"), color: "var(--s1)", dots: true, y: x.map((s, i) => (i <= now && Number.isInteger(s) ? values[s] : null)) },
        { name: t("Equations"), color: "var(--s2)", y: x.map((_, i) => (i <= now && path[i] ? path[i][k] : null)) },
      ],
    });
  });
}

function drawCandidates() {
  const { trip } = state, { candidates, selected } = trip, shown = candidates[position];
  const result = (c, i) => t(i === selected ? "kept" : c.eligible ? "passes" : "does not pass");
  $("choice").textContent = t("Degree {degree}, threshold {threshold}. Shaded options pass the limits when the trip starts in motion, with no speed change.", { degree: shown.degree, threshold: number(shown.threshold) });
  if (drawCandidates.trip !== trip || drawCandidates.language !== current()) {
    Object.assign(drawCandidates, { trip, language: current() });
    $("candidates").replaceChildren(...[2, 3].map((degree) => {
      const row = document.createElement("div");
      row.append(t("Degree {degree}", { degree }), ...candidates.flatMap((c, i) => {
        if (c.degree !== degree) return [];
        const label = document.createElement("label"), input = document.createElement("input");
        Object.assign(input, { type: "radio", name: "candidate", value: i });
        input.setAttribute("aria-label", t(c.terms === 1 ? "Degree {degree}, threshold {threshold}: 1 term, {result}" : "Degree {degree}, threshold {threshold}: {terms} terms, {result}", { degree, threshold: number(c.threshold), terms: c.terms, result: result(c, i) }));
        input.addEventListener("change", () => { stop(); position = i; update(); });
        label.classList.toggle("pass", c.eligible);
        label.append(input, String(c.terms));
        return [label];
      }));
      return row;
    }));
  }
  document.querySelector(`[name=candidate][value="${position}"]`).checked = true;

  const line = (cells, tag) => {
    const tr = document.createElement("tr");
    tr.append(...cells.map((text) => Object.assign(document.createElement(tag), { textContent: text })));
    return tr;
  };
  $("table").replaceChildren(
    line(["Degree, threshold", "Terms", "Height", "Velocity", "Result"].map((name) => t(name)), "th"),
    ...trip.candidates.map((c, i) => {
      const row = line([
        `${c.degree}${current() === "es" ? ";" : ","} ${number(c.threshold)}`, String(c.terms),
        ...(c.nrmse ? c.nrmse.map((v) => percent(100 * v, 1)) : [t("diverges"), t("diverges")]),
        result(c, i).replace(/^./, (letter) => letter.toUpperCase()),
      ], "td");
      if (i === position) { row.style.fontWeight = 600; row.setAttribute("aria-current", "true"); }
      return row;
    }),
  );
}

const showKept = () => {
  position = data[chosen()].selected;
  push.set(0);
  from.set("moving");
};
const stop = player($("play"), time, () => state.steps - 1, () => 1, draw);
$("time").addEventListener("input", stop);
$("reset").addEventListener("click", () => { stop(); showKept(); update(); });
chosen.set("ascent");
showKept();
update();
onResize(draw);
onLanguage(() => { drawEquations(); draw(); });

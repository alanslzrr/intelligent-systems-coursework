import { chart, onResize, slider } from "../assets/chart.js";
import { player, tiles } from "../assets/tiles.js";
import { integrate } from "./ode.js";

const data = await (await fetch("model.json")).json();
const thresholds = [...new Set(data.ascent.candidates.map((c) => c.threshold))];
const EVERY = 0.25;
const $ = (id) => document.getElementById(id);
const NS = "http://www.w3.org/2000/svg";

// Shaft with two cabs: the measured one and the one that follows the equations.
const shaft = (() => {
  const svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", "0 0 640 250");
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", "Elevator shaft with the measured cab next to the cab simulated with the equations");
  svg.style.cssText = "display:block;width:100%;height:auto";
  const add = (name, attributes, text) => {
    const element = document.createElementNS(NS, name);
    for (const key in attributes) element.setAttribute(key, attributes[key]);
    if (text) element.textContent = text;
    svg.append(element);
    return element;
  };
  const scale = add("g", {});
  const cabs = [["Measured", 210, "var(--s1)"], ["Equations", 390, "var(--s2)"]].map(([label, x, colour]) => {
    add("rect", { x, y: 14, width: 110, height: 200, fill: "var(--page)", stroke: "var(--muted)" });
    add("text", { x: x + 55, y: 236, "text-anchor": "middle", fill: "var(--ink-2)", "font-size": 13 }, label);
    const cable = add("line", { x1: x + 55, x2: x + 55, y1: 14, y2: 14, stroke: "var(--ink-2)", "stroke-width": 1.5 });
    const cab = add("g", {});
    const part = (attributes) => {
      const element = document.createElementNS(NS, "rect");
      for (const key in attributes) element.setAttribute(key, attributes[key]);
      cab.append(element);
    };
    part({ x: x + 25, y: 0, width: 60, height: 42, rx: 3, fill: colour });
    part({ x: x + 54, y: 5, width: 2, height: 37, fill: "var(--surface)" });
    return { cab, cable };
  });
  $("shaft").append(svg);
  return (heights, low, high) => {
    const y = (h) => 214 - 42 - ((h - low) / (high - low)) * 158;
    scale.replaceChildren();
    for (let h = Math.ceil(low / 2) * 2; h <= high; h += 2) {
      const text = document.createElementNS(NS, "text");
      text.setAttribute("x", 196); text.setAttribute("y", y(h) + 46); text.setAttribute("text-anchor", "end");
      text.setAttribute("fill", "var(--ink-2)"); text.setAttribute("font-size", 12);
      text.textContent = `${h} m`;
      scale.append(text);
    }
    heights.forEach((h, i) => {
      const at = Math.max(14, Math.min(172, y(h)));
      cabs[i].cab.setAttribute("transform", `translate(0 ${at})`);
      cabs[i].cable.setAttribute("y2", at);
    });
  };
})();

const threshold = slider("threshold", () => { rebuild(); draw(); }, (i) => thresholds[i]);
const push = slider("push", () => { rebuild(); draw(); }, (v) => `${v > 0 ? "+" : ""}${v} %`);
const time = slider("time", () => draw(), (i) => `${(i * EVERY).toFixed(1)} s`);
let state;

function rebuild() {
  const trip = data[$("trip").value];
  const position = trip.candidates.findIndex((c) => c.degree === Number($("degree").value) && c.threshold === thresholds[threshold()]);
  const model = trip.candidates[position];
  const first = $("from").value === "moving" ? trip.first : 0;
  const start = trip.time[first], end = trip.time.at(-1);
  const path = integrate(model, [trip.h[first], trip.v[first] * (1 + push() / 100)], start, end, EVERY);
  const steps = Math.round((end - start) / EVERY) + 1;
  const measured = trip.time.slice(first).map((_, i) => [trip.h[first + i], trip.v[first + i]]);
  const complete = path.length === steps;
  const rmse = [0, 1].map((k) => (complete
    ? Math.sqrt(measured.reduce((sum, m, i) => sum + (path[i / EVERY][k] - m[k]) ** 2, 0) / measured.length) : null));
  const ranges = [trip.h, trip.v].map((s) => { const own = s.slice(trip.first); return Math.max(...own) - Math.min(...own); });
  state = { trip, model, position, start, end, path, steps, measured, rmse, accepted: complete && rmse[0] / ranges[0] <= 0.1 && rmse[1] / ranges[1] <= 0.15 };
  $("time").max = steps - 1;
  time.set(steps - 1);

  const pretty = (text) => text.replaceAll("^2", "²").replaceAll("^3", "³").replaceAll("-", "−");
  $("equations").replaceChildren(`dh/dt = ${pretty(model.dh_dt)}`, document.createElement("br"), `dv/dt = ${pretty(model.dv_dt)}`);
  drawTable();
}

function draw() {
  const { trip, model, position, start, end, path, steps, measured, rmse, accepted } = state;
  const now = time(), x = Array.from({ length: steps }, (_, i) => i * EVERY);
  tiles($("tiles"), [
    ["Terms", String(model.terms), position === trip.selected ? "the model that was kept" : ""],
    ["Height error, RMSE", rmse[0] === null ? "diverges" : rmse[0].toFixed(2), rmse[0] === null ? "" : "m"],
    ["Velocity error, RMSE", rmse[1] === null ? "diverges" : rmse[1].toFixed(3), rmse[1] === null ? "" : "m/s"],
    ["Fits the trip", accepted ? "Yes" : "No", "", !accepted],
  ]);
  const at = now * EVERY, before = Math.min(measured.length - 1, Math.floor(at)), after = Math.min(measured.length - 1, before + 1);
  const height = measured[before][0] + (measured[after][0] - measured[before][0]) * (at - before);
  const low = Math.min(...trip.h) - 0.3, high = Math.max(...trip.h) + 0.3;
  shaft([height, path[Math.min(now, path.length - 1)][0]], low, high);
  [["height-chart", "Height, m", 0, 2], ["velocity-chart", "Velocity, m/s", 1, 3]].forEach(([id, label, k, digits]) => {
    const values = measured.map((m) => m[k]), span = Math.max(...values) - Math.min(...values);
    chart($(id), {
      title: `${label}: measured and integrated`, x, xLabel: "Second of the trip", yLabel: label,
      yDomain: [Math.min(...values) - span * 0.35, Math.max(...values) + span * 0.35], format: (v) => v.toFixed(digits),
      series: [
        { name: "Measured", color: "var(--s1)", dots: true, y: x.map((s, i) => (i <= now && Number.isInteger(s) ? values[s] : null)) },
        { name: "Equations", color: "var(--s2)", y: x.map((_, i) => (i <= now && path[i] ? path[i][k] : null)) },
      ],
    });
  });
}

function drawTable() {
  const { trip, position } = state;
  const line = (cells, tag) => {
    const tr = document.createElement("tr");
    tr.append(...cells.map((text) => Object.assign(document.createElement(tag), { textContent: text })));
    return tr;
  };
  $("table").replaceChildren(
    line(["Degree and threshold", "Terms", "Height error", "Velocity error", "Result"], "th"),
    ...trip.candidates.map((c, i) => {
      const row = line([
        `${c.degree}, ${c.threshold}`, String(c.terms),
        ...(c.nrmse ? c.nrmse.map((v) => `${(100 * v).toFixed(1)} %`) : ["diverges", "diverges"]),
        i === trip.selected ? "Kept" : c.eligible ? "Accepted" : "Rejected",
      ], "td");
      if (i === position) { row.style.fontWeight = 600; row.setAttribute("aria-current", "true"); }
      return row;
    }),
  );
}

const showKept = () => {
  const { candidates, selected } = data[$("trip").value];
  $("degree").value = candidates[selected].degree;
  threshold.set(thresholds.indexOf(candidates[selected].threshold));
  push.set(0);
  $("from").value = "moving";
};
const stop = player($("play"), time, () => state.steps - 1, () => 1, draw);
$("time").addEventListener("input", stop);
$("trip").addEventListener("change", () => { stop(); showKept(); rebuild(); draw(); });
for (const id of ["degree", "from"]) $(id).addEventListener("change", () => { stop(); rebuild(); draw(); });
$("reset").addEventListener("click", () => { stop(); showKept(); rebuild(); draw(); });
showKept();
rebuild();
draw();
onResize(draw);

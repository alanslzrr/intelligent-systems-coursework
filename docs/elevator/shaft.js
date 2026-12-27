// Flat drawing of the two shafts, for browsers without WebGL. Its heights are those of the height chart beside it.
import { translate } from "../assets/language.js";

/** Pixels from the top of the drawing to the plot area of the chart, height of that area and height of the drawing. */
export const TOP = 70, PLOT = 290, HEIGHT = 422;
/** Height of a cab, in metres. The recordings do not give it. */
export const CAB = 2.2;
const NS = "http://www.w3.org/2000/svg", BOTTOM = TOP + PLOT, CEILING = 6;

function add(parent, name, attributes, text) {
  const element = document.createElementNS(NS, name);
  for (const key in attributes) element.setAttribute(key, attributes[key]);
  if (text) element.textContent = text;
  parent.append(element);
  return element;
}

/** Returns a function that moves the measured cab and the one of the equations. */
export function flatShafts(host) {
  host.replaceChildren();
  const svg = add(host, "svg", { class: "flat", viewBox: `0 0 196 ${HEIGHT}`, role: "img", "aria-label": "Elevator shafts with the measured cab next to the cab simulated with the equations" });
  const cabs = [["Measured", 0, "var(--s1)"], ["Equations", 104, "var(--s2)"]].map(([label, x, colour]) => {
    add(svg, "rect", { x: x + 0.5, y: CEILING, width: 91, height: BOTTOM - CEILING, fill: "var(--sunken)", stroke: "var(--line)" });
    add(svg, "text", { x: x + 46, y: BOTTOM + 20, "text-anchor": "middle", fill: "var(--ink-2)", "font-size": 13 }, label);
    const cable = add(svg, "line", { x1: x + 46, x2: x + 46, y1: CEILING, y2: CEILING, stroke: "var(--ink-2)", "stroke-width": 1.5 });
    const cab = add(svg, "g", {}), box = add(cab, "rect", { x: x + 24, y: 0, width: 44, fill: colour });
    return { cab, cable, box, gap: add(cab, "rect", { x: x + 45, y: 6, width: 2, fill: "var(--surface)" }) };
  });
  translate(host);
  return ({ heights, low, high }) => heights.forEach((h, i) => {
    const size = (CAB / (high - low)) * PLOT, floor = BOTTOM - ((h - low) / (high - low)) * PLOT;
    const at = Math.max(CEILING, Math.min(BOTTOM - size, floor - size));
    cabs[i].box.setAttribute("height", size);
    cabs[i].gap.setAttribute("height", size - 6);
    cabs[i].cab.setAttribute("transform", `translate(0 ${at})`);
    cabs[i].cable.setAttribute("y2", at);
  });
}

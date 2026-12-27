// Cross-section of a two-shaft turbofan. Each part can be tinted with its share of the anomaly.
import { percent, t } from "../assets/language.js";

const NS = "http://www.w3.org/2000/svg";
const make = (name, attributes, parent, text) => {
  const element = document.createElementNS(NS, name);
  for (const key in attributes) element.setAttribute(key, attributes[key]);
  if (text) element.textContent = text;
  parent?.append(element);
  return element;
};

// Outlines above the axis (y = 0 is the axis, positive is outwards). The lower half is mirrored.
const PARTS = {
  "Fan": [[92, 12], [92, 104], [118, 104], [118, 22]],
  "Low-pressure compressor": [[150, 22], [150, 54], [216, 48], [216, 26]],
  "High-pressure compressor": [[228, 26], [228, 48], [330, 38], [330, 28]],
  "Combustor": [[342, 24], [342, 42], [358, 52], [402, 52], [414, 42], [414, 24]],
  "High-pressure turbine": [[426, 24], [426, 42], [456, 46], [456, 24]],
  "Low-pressure turbine": [[468, 22], [468, 47], [540, 62], [540, 22]],
  "Core shaft": [[216, 8], [216, 14], [456, 14], [456, 8]],
};
const LABELS = {
  "Fan": [105, "Fan"], "Low-pressure compressor": [180, "LPC"], "High-pressure compressor": [279, "HPC"],
  "Combustor": [378, "Combustor"], "High-pressure turbine": [444, "HPT"], "Low-pressure turbine": [508, "LPT"], "Core shaft": [590, "Core shaft"],
};

export class Drawing {
  constructor(host) {
    // A narrow drawing needs larger text in its own units.
    const wide = host.clientWidth, narrow = wide < 570, size = narrow ? Math.max(15, Math.min(23, 7150 / wide)) : 13, foot = narrow ? 296 + size : 301;
    const svg = make("svg", { viewBox: narrow ? "44 0 596 326" : "0 0 660 306", role: "img", "aria-label": t("Cross-section of a turbofan engine with its parts tinted by their share of the anomaly"), style: "display:block;width:100%;height:auto" });
    const top = 138;
    const path = (points, side) => `M${points.map(([x, y]) => `${x},${top - side * y}`).join("L")}Z`;
    this.parts = {};
    for (const side of [1, -1]) {
      // Nacelle and core cowl.
      make("path", { d: `M56,${top - side * 118}C90,${top - side * 130} 300,${top - side * 128} 420,${top - side * 104}C300,${top - side * 108} 130,${top - side * 112} 74,${top - side * 108}Z`, fill: "var(--grid)", stroke: "var(--muted)" }, svg);
      make("path", { d: `M136,${top - side * 60}C230,${top - side * 72} 420,${top - side * 74} 610,${top - side * 34}`, fill: "none", stroke: "var(--muted)", "stroke-width": 1.5 }, svg);
    }
    make("path", { d: `M50,${top}Q66,${top - 20} 92,${top - 22}L92,${top + 22}Q66,${top + 20} 50,${top}Z`, fill: "var(--grid)", stroke: "var(--muted)" }, svg);
    make("path", { d: `M552,${top - 20}L632,${top}L552,${top + 20}Z`, fill: "var(--grid)", stroke: "var(--muted)" }, svg);
    make("line", { x1: 92, x2: 552, y1: top, y2: top, stroke: "var(--ink-2)", "stroke-width": 5 }, svg);
    for (const [name, points] of Object.entries(PARTS)) {
      const group = make("g", {}, svg);
      for (const side of [1, -1]) {
        make("path", { d: path(points, side), fill: "var(--surface)", stroke: "var(--ink)", "stroke-width": 1.5, "stroke-linejoin": "round" }, group);
        const tint = make("path", { d: path(points, side), fill: "var(--s2)", "fill-opacity": 0 }, group);
        (this.parts[name] ||= { tints: [] }).tints.push(tint);
      }
      this.parts[name].title = make("title", {}, group);
      if (LABELS[name]) {
        const [x, label] = LABELS[name];
        make("text", { x, y: foot, "text-anchor": "middle", fill: "var(--ink-2)", "font-size": size }, svg, t(narrow ? { "Combustor": "Comb.", "Core shaft": "Core" }[label] ?? label : label));
        this.parts[name].value = make("text", { x, y: foot - 1.2 * size, "text-anchor": "middle", fill: "var(--ink)", "font-size": size, "font-weight": 600 }, svg);
      }
    }
    host.replaceChildren(svg);
  }

  /** shares: part name to share between 0 and 1; intensity fades everything while the engine is healthy. */
  set(shares, intensity) {
    for (const [name, part] of Object.entries(this.parts)) {
      const share = Math.max(0, shares[name] || 0);
      for (const tint of part.tints) tint.setAttribute("fill-opacity", Math.min(1, share * 2.2) * intensity);
      part.title.textContent = t("{part}: {share} of the anomaly", { part: t(name), share: percent(100 * share) });
      if (part.value) part.value.textContent = percent(100 * share);
    }
  }
}

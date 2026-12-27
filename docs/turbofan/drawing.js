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
export const PARTS = {
  "Fan": [[92, 12], [92, 104], [118, 104], [118, 22]],
  "Low-pressure compressor": [[150, 22], [150, 54], [216, 48], [216, 26]],
  "High-pressure compressor": [[228, 26], [228, 48], [330, 38], [330, 28]],
  "Combustor": [[342, 24], [342, 42], [358, 52], [402, 52], [414, 42], [414, 24]],
  "High-pressure turbine": [[426, 24], [426, 42], [456, 46], [456, 24]],
  "Low-pressure turbine": [[468, 22], [468, 47], [540, 62], [540, 22]],
  "Core shaft": [[216, 8], [216, 14], [456, 14], [456, 8]],
};
// Outlines without a colour of their own, as chains of cubic curves from the front to the back.
export const BODY = {
  nacelle: {
    outer: [[56, 113], [56, 122], [90, 130], [190, 130], [280, 130], [350, 121], [420, 104]],
    inner: [[56, 113], [56, 106], [66, 105], [84, 106], [130, 109], [300, 110], [420, 104]],
  },
  cowl: {
    outer: [[136, 58], [190, 70], [400, 82], [520, 74], [556, 71], [588, 56], [612, 40]],
    inner: [[136, 58], [190, 65], [400, 78], [520, 70], [552, 67], [584, 53], [612, 40]],
  },
  spinner: [[50, 0], [52, 10], [68, 21], [92, 22]],
  cone: [[546, 20], [574, 20], [600, 10], [632, 0]],
};
export const LABELS = {
  "Fan": [105, "Fan"], "Low-pressure compressor": [180, "LPC"], "High-pressure compressor": [279, "HPC"],
  "Combustor": [378, "Combustor"], "High-pressure turbine": [444, "HPT"], "Low-pressure turbine": [508, "LPT"], "Core shaft": [590, "Core shaft"],
};

export class Drawing {
  constructor(host) {
    // A narrow drawing needs larger text in its own units.
    const wide = host.clientWidth, narrow = wide < 570, size = narrow ? Math.max(15, Math.min(23, 7150 / wide)) : 13, foot = narrow ? 296 + size : 301;
    const svg = make("svg", { viewBox: narrow ? "44 0 596 326" : "0 0 660 306", role: "img", "aria-label": t("Cross-section of a turbofan engine with its parts tinted by their share of the anomaly"), style: "display:block;width:100%;height:100%" });
    const top = 138;
    const curve = ([first, ...rest]) => `${first}C${rest.join(" ")}`, at = (points, side) => points.map(([x, y]) => [x, top - side * y]);
    const path = (points, side) => `M${at(points, side).join("L")}Z`;
    this.parts = {};
    for (const side of [1, -1]) {
      for (const { outer, inner } of [BODY.nacelle, BODY.cowl]) {
        make("path", { d: `M${curve(at(outer, side))}L${curve(at(inner, side).reverse())}Z`, fill: "var(--grid)", stroke: "var(--muted)" }, svg);
      }
    }
    for (const points of [BODY.spinner, BODY.cone.toReversed()]) {
      make("path", { d: `M${curve(at(points, 1))}L${curve(at(points, -1).reverse())}Z`, fill: "var(--grid)", stroke: "var(--muted)" }, svg);
    }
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

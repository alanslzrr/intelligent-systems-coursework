// The two shafts in three dimensions, in metres and at the scale of the height chart. y: up, z: towards the reader.
// The front of each cab is on z = 0. Its sill stays at the height of the curve from any side.
import { BufferAttribute, BufferGeometry, Group, LineBasicMaterial, LineSegments, Mesh, MeshLambertMaterial, Vector3 } from "../assets/vendor/three.js";
import { ticks } from "../assets/chart.js";
import { number, t } from "../assets/language.js";
import { colour, Stage } from "../assets/stage3d.js";
import { ease } from "../assets/tiles.js";
import { CAB, HEIGHT, PLOT, TOP } from "./shaft.js";

const INNER = 1, OUTER = 1.2, BACK = -1.7, CUT = -0.45, MIDDLE = -0.7;
const PIT = 1.15, OVER = 1.2, SHEAVE = 0.34;
const SUN = [-0.52, 0.75, 1.2], SHADOW = 2.9;
const NAMES = ["Measured", "Equations"], COLOURS = ["--s1", "--s2"];

/** Faces and lines of several solids in one object. */
class Part {
  constructor() { Object.assign(this, { faces: [], shades: [], edges: [], details: [], hatch: [] }); }

  /** Flat convex face, counterclockwise from outside. shade darkens the colour of the part. */
  face(points, shade = 1, edges = true) {
    for (let i = 2; i < points.length; i++) {
      this.faces.push(...points[0], ...points[i - 1], ...points[i]);
      this.shades.push(...Array(9).fill(shade));
    }
    if (edges) points.forEach((p, i) => this.edges.push(...p, ...points[(i + 1) % points.length]));
  }

  box([x0, x1], [y0, y1], [z0, z1], shade) {
    this.face([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], shade);
    this.face([[x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0]], shade);
    this.face([[x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]], shade);
    this.face([[x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1]], shade);
    this.face([[x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]], shade);
    this.face([[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], shade);
  }

  /** Cylinder between two values of one axis. `at(u, v, w)` places it, with w along the axis. */
  drum(at, radius, [w0, w1], shade) {
    const ring = Array.from({ length: 28 }, (_, i) => [Math.cos((i * Math.PI) / 14) * radius, Math.sin((i * Math.PI) / 14) * radius]);
    ring.forEach(([u, v], i) => {
      const [p, q] = ring[(i + 1) % 28];
      this.face([at(u, v, w0), at(p, q, w0), at(p, q, w1), at(u, v, w1)], shade, false);
    });
    this.face(ring.map(([u, v]) => at(u, v, w1)), shade);
    this.face(ring.toReversed().map(([u, v]) => at(u, v, w0)), shade);
  }
}

/** Concrete walls and pit, cut open at the front. */
function walls(low, high) {
  const part = new Part(), bottom = low - PIT, floor = bottom + 0.2, top = high + OVER, far = BACK - 0.2;
  const plan = [[-OUTER, CUT], [-INNER, CUT], [-INNER, BACK], [INNER, BACK], [INNER, CUT], [OUTER, CUT], [OUTER, far], [-OUTER, far]];
  plan.forEach(([x, z], i) => {
    const [u, v] = plan[(i + 1) % 8], cut = z === CUT && v === CUT, base = Math.abs(x) === INNER ? floor : bottom;
    part.face([[x, bottom, z], [u, bottom, v], [u, top, v], [x, top, z]], cut ? 0.72 : x === u ? 1.14 : 1, false);
    part.edges.push(x, base, z, x, top, z, x, top, z, u, top, v);
    if (cut || i > 4) part.edges.push(x, bottom, z, u, bottom, v); else part.edges.push(x, floor, z, u, floor, v);
    if (!cut) for (let y = floor + 1.25; y < top - 0.3; y += 1.25) part.details.push(x, y, z, u, y, v);
  });
  part.face([[-INNER, bottom, CUT], [INNER, bottom, CUT], [INNER, floor, CUT], [-INNER, floor, CUT]], 0.7, false);
  part.edges.push(-INNER, bottom, CUT, INNER, bottom, CUT, -INNER, floor, CUT, INNER, floor, CUT);
  for (let y = bottom; y < top - 0.25; y += 0.3) for (const x of [-OUTER, INNER]) part.hatch.push(x, y, CUT, x + 0.2, y + 0.2, CUT);
  for (let x = -INNER + 0.1; x < INNER - 0.2; x += 0.3) part.hatch.push(x, bottom, CUT, x + 0.2, floor, CUT);
  part.face([[-INNER, floor, CUT], [INNER, floor, CUT], [INNER, floor, BACK], [-INNER, floor, BACK]], 1, false);
  for (const [a, b, z0, z1] of [[-OUTER, -INNER, CUT, far], [INNER, OUTER, CUT, far], [-INNER, INNER, BACK, far]]) {
    part.face([[a, top, z0], [b, top, z0], [b, top, z1], [a, top, z1]], 0.86, false);
  }
  return part;
}

/** Guide rails with their brackets, buffer in the pit, and machine with its sheave on two beams. */
function steel(low, high) {
  const part = new Part(), floor = low - PIT + 0.2, top = high + OVER, beams = top + 0.2, axis = beams + SHEAVE + 0.04;
  for (const side of [-1, 1]) {
    const x = (a, b) => [side * a, side * b].sort((p, q) => p - q);
    part.box(x(0.84, 0.92), [floor, top - 0.1], [MIDDLE - 0.03, MIDDLE + 0.03], 0.8);
    for (let y = floor + 0.6; y < top - 0.2; y += 1.25) part.box(x(0.9, INNER), [y, y + 0.09], [MIDDLE - 0.14, MIDDLE + 0.14], 0.7);
  }
  part.box([-0.22, 0.22], [floor, floor + 0.12], [MIDDLE - 0.22, MIDDLE + 0.22], 0.7);
  part.drum((u, v, w) => [v, w, MIDDLE + u], 0.12, [floor + 0.12, low - 0.36], 0.8);
  for (const z of [MIDDLE + 0.2, MIDDLE - 0.36]) part.box([-OUTER, OUTER], [top, beams], [z, z + 0.14], 0.7);
  part.box([0.08, 0.6], [beams, beams + 0.62], [MIDDLE - 0.5, MIDDLE - 0.12], 0.8);
  part.drum((u, v, w) => [w, beams + 0.3 + u, MIDDLE - 0.3 + v], 0.2, [-0.62, 0.08], 0.75);
  part.drum((u, v, w) => [SHEAVE + u, axis + v, w], SHEAVE, [MIDDLE - 0.08, MIDDLE + 0.08], 0.62);
  part.drum((u, v, w) => [SHEAVE + u, axis + v, w], SHEAVE * 0.72, [MIDDLE + 0.08, MIDDLE + 0.1], 0.95);
  part.drum((u, v, w) => [SHEAVE + u, axis + v, w], 0.07, [MIDDLE + 0.1, MIDDLE + 0.18], 0.6);
  return { part, axis };
}

/** Cab over its sill, with the doors a little open. */
function cabin() {
  const part = new Part(), half = 0.7, z = [-1.4, 0], top = 2.02, open = 0.09, wide = 0.48;
  part.face([[-half, 0, 0], [-wide, 0, 0], [-wide, top, 0], [-half, top, 0]], 1, false);
  part.face([[wide, 0, 0], [half, 0, 0], [half, top, 0], [wide, top, 0]], 1, false);
  part.face([[-half, top, 0], [half, top, 0], [half, CAB, 0], [-half, CAB, 0]], 1, false);
  part.edges.push(-half, 0, 0, half, 0, 0, half, 0, 0, half, CAB, 0, half, CAB, 0, -half, CAB, 0, -half, CAB, 0, -half, 0, 0);
  part.edges.push(-wide, 0, 0, -wide, top, 0, -wide, top, 0, wide, top, 0, wide, top, 0, wide, 0, 0);
  part.face([[-wide, 0, 0], [-wide, 0, -0.06], [-wide, top, -0.06], [-wide, top, 0]], 0.8, false);
  part.face([[wide, 0, -0.06], [wide, 0, 0], [wide, top, 0], [wide, top, -0.06]], 0.8, false);
  part.box([-wide, -open], [0, top], [-0.1, -0.06], 0.88);
  part.box([open, wide], [0, top], [-0.1, -0.06], 0.88);
  for (const x of [-0.29, 0.29]) part.edges.push(x, 0, -0.055, x, top, -0.055);
  part.face([[-half, 0, z[0]], [-half, 0, 0], [-half, CAB, 0], [-half, CAB, z[0]]]);
  part.face([[half, 0, 0], [half, 0, z[0]], [half, CAB, z[0]], [half, CAB, 0]]);
  part.face([[half, 0, z[0]], [-half, 0, z[0]], [-half, CAB, z[0]], [half, CAB, z[0]]]);
  part.face([[-half, CAB, 0], [half, CAB, 0], [half, CAB, z[0]], [-half, CAB, z[0]]]);
  for (const x of [-half - 0.005, half + 0.005]) for (const k of [0.33, 0.67]) part.details.push(x, 0, z[0] * k, x, CAB, z[0] * k);
  return part;
}

/** Frame that carries the cab, with its shoes on the rails, and the light inside the cab. */
function frame() {
  const part = new Part(), z = [MIDDLE - 0.08, MIDDLE + 0.08];
  part.box([-0.72, 0.72], [-0.12, 0], [-1.42, 0.02], 0.62);
  part.box([-0.8, 0.8], [-0.3, -0.12], z, 0.8);
  for (const side of [-1, 1]) {
    const x = (a, b) => [side * a, side * b].sort((p, q) => p - q);
    part.box(x(0.7, 0.79), [-0.3, 2.5], z, 0.8);
    for (const y of [-0.42, 2.5]) part.box(x(0.7, 0.86), [y, y + 0.12], [z[0] + 0.02, z[1] - 0.02], 0.55);
  }
  part.box([-0.79, 0.79], [2.32, 2.5], z, 0.8);
  part.box([-0.12, 0.12], [2.5, 2.6], z, 0.6);
  part.box([0.2, 0.55], [CAB, CAB + 0.12], [-0.42, -0.14], 0.8);
  part.face([[-0.48, 0, -0.3], [0.48, 0, -0.3], [0.48, 2.02, -0.3], [-0.48, 2.02, -0.3]], 2.4, false);
  part.edges.push(-0.48, 0.95, -0.28, 0.48, 0.95, -0.28);
  return part;
}

function ropes() {
  const part = new Part();
  for (const z of [-0.05, 0, 0.05]) part.box([-0.014, 0.014], [0, 1], [MIDDLE + z - 0.014, MIDDLE + z + 0.014], 0.3);
  part.edges = [];
  return part;
}

const positions = (list) => new BufferGeometry().setAttribute("position", new BufferAttribute(new Float32Array(list), 3));

function solid(part) {
  const geometry = positions(part.faces).setAttribute("color", new BufferAttribute(new Float32Array(part.shades), 3));
  geometry.computeVertexNormals();
  return geometry;
}

export class Shafts extends Stage {
  #materials; #shafts; #stop = () => {}; #turned; #side;

  /** `chart` is the drawing of the heights. Beside it, a line joins each sill with the end of its curve. */
  constructor(host, chart) {
    super(host, { azimuth: 0, reach: 0.85, elevation: 0.2, flat: true });
    this.chart = chart;
    this.sun.shadow.bias = -0.0002; this.sun.shadow.normalBias = 0.03;
    const paint = () => new MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
    const line = (opacity) => new LineBasicMaterial({ transparent: true, opacity });
    this.#materials = { concrete: paint(), steel: paint(), cabs: COLOURS.map(paint), edges: line(0.62), details: line(0.13), hatch: line(0.3) };
    const { concrete, steel: metal, cabs, edges, details, hatch } = this.#materials, body = cabin(), held = frame(), rope = solid(ropes());
    const shared = [solid(body), solid(held), positions([...body.edges, ...held.edges]), positions(body.details)];
    this.#shafts = cabs.map((material) => {
      const group = new Group(), shell = [concrete, metal, edges, details, hatch].map((own) => this.#object(group, undefined, own));
      const cab = new Group(), ropes = this.#object(group, rope, metal);
      [material, metal, edges, details].forEach((own, i) => this.#object(cab, shared[i], own));
      group.add(cab);
      this.model.add(group);
      return { group, shell, cab, ropes };
    });
    this.turn(-0.38);
  }

  #object(parent, geometry, material) {
    const object = material.isLineBasicMaterial ? new LineSegments(geometry, material) : new Mesh(geometry, material);
    object.castShadow = object.receiveShadow = Boolean(object.isMesh);
    parent.add(object);
    return object;
  }

  /** heights: metres of the measured cab and of the one of the equations. low, high: limits of the chart. shares: how much of its width each curve takes. */
  draw({ heights, low, high, shares }, soft) {
    this.host.setAttribute("aria-label", t("Elevator shafts, to scale, with the measured cab next to the cab simulated with the equations. The arrow keys turn them."));
    this.#stop();
    this.shares = shares;
    const from = this.heights, fresh = low !== this.low || high !== this.high;
    if (fresh) this.#build(low, high);
    if (from && soft) this.#stop = ease((k) => this.#move(heights.map((h, i) => (k < 1 ? from[i] + (h - from[i]) * k : h))));
    else this.#move(heights);
  }

  #build(low, high) {
    Object.assign(this, { low, high });
    const concrete = walls(low, high), { part, axis } = steel(low, high);
    const geometries = [solid(concrete), solid(part), positions([...concrete.edges, ...part.edges]), positions(concrete.details), positions(concrete.hatch)];
    for (const { shell } of this.#shafts) shell.forEach((object, i) => { object.geometry.dispose(); object.geometry = geometries[i]; });
    this.axis = axis;
    this.light(new Vector3(0, (low + high) / 2, -1), (high - low) / 2 + 2, SUN);
    this.paint();
  }

  #move(heights) {
    this.heights = heights;
    this.#shafts.forEach(({ cab, ropes }, i) => {
      // The cab stops at the ends of the shaft, below the beams, and then no line joins it with its curve.
      const y = Math.max(this.low, Math.min(this.high + OVER - 2.65, heights[i]));
      cab.position.y = y;
      ropes.position.y = y + 2.6;
      ropes.scale.y = this.axis - ropes.position.y;
    });
    this.refresh();
  }

  paint() {
    const { concrete, steel: metal, cabs, edges, details, hatch } = this.#materials;
    concrete.color.copy(colour("var(--solid)"));
    metal.color.copy(colour("color-mix(in oklab, var(--solid) 82%, var(--ink-2))"));
    cabs.forEach(({ color }, i) => color.copy(colour(`color-mix(in oklab, var(${COLOURS[i]}) 72%, var(--solid))`)));
    for (const { color } of [edges, details, hatch]) color.copy(colour("var(--ink)"));
  }

  height() { return HEIGHT; }

  aim(width, height) {
    if (!this.heights) return;
    const { camera, angle } = this, scale = PLOT / (this.high - this.low) / Math.cos(this.elevation);
    this.beside = this.chart.offsetLeft >= this.host.offsetLeft + width;
    this.apart = Math.min(136, (width - (this.beside ? 8 : 40)) / 2);
    const side = this.apart / 2 / scale;
    if (this.#turned !== angle || this.#side !== side) {
      // Each shaft turns in its place, so that both sills stay on the plane that is seen without change of height.
      this.#shafts.forEach(({ group }, i) => group.position.set(Math.cos(angle), 0, -Math.sin(angle)).multiplyScalar(i ? side : -side));
      // The second one also comes nearer when it would be in the shadow of the first. Without perspective that is not seen.
      const aside = angle + Math.atan2(-SUN[0], SUN[2]), lack = SHADOW - 2 * side * Math.cos(aside);
      if (lack > 0) this.#shafts[1].group.position.addScaledVector(this.back(), lack / Math.sin(aside) / Math.cos(this.elevation));
      this.renderer.shadowMap.needsUpdate = true;
      this.#turned = angle; this.#side = side;
    }
    const center = new Vector3(Math.cos(angle), 0, -Math.sin(angle)).multiplyScalar(1.15 * Math.sin(angle) - (this.beside ? 0 : 14 / scale));
    center.y = this.low + (TOP + PLOT - height / 2) / (scale * Math.cos(this.elevation));
    Object.assign(camera, { left: -width / 2 / scale, right: width / 2 / scale, top: height / 2 / scale, bottom: -height / 2 / scale });
    camera.position.copy(center).addScaledVector(this.back(), 100);
    camera.lookAt(center);
  }

  label(width, height) {
    if (!this.heights) return;
    const { overlay, heights, shares, low, high, beside } = this, middle = width / 2 + (beside ? 0 : 14), y = (h) => TOP + PLOT - ((h - low) / (high - low)) * PLOT;
    overlay.replaceChildren();
    const area = beside && this.chart.querySelector("clipPath rect"), left = this.chart.offsetLeft - this.host.offsetLeft;
    NAMES.forEach((name, i) => {
      this.add(overlay, "text", { x: middle + this.apart * (i - 0.5), y: height - 8, "text-anchor": "middle" }, t(name));
    });
    if (!beside) {
      const marks = ticks(low, high, 6);
      this.add(overlay, "text", { x: 0, y: 12 }, t("Height, m"));
      this.add(overlay, "path", { d: `M28,${y(low)}V${y(high)}${marks.map((v) => `M28,${y(v)}h-5`).join("")}` });
      for (const v of marks) this.add(overlay, "text", { x: 18, y: y(v) + 4, "text-anchor": "end" }, number(v).replace("-", "−"));
    }
    const inside = heights.map((h, i) => this.#shafts[i].cab.position.y === h), [first, second] = heights.map(y), edge = beside ? width : Math.min(width, middle + this.apart / 2 + 72), at = edge - (beside ? 0 : 4);
    if (inside[0] && inside[1] && shares[0] === shares[1] && Math.abs(first - second) > 6) this.add(overlay, "path", { class: "gap", d: `M${at},${first}V${second}` });
    heights.forEach((h, i) => {
      if (!inside[i]) return;
      const x = this.project([this.#shafts[i].group.position.x, h, this.#shafts[i].group.position.z]).x;
      const end = area ? left + +area.getAttribute("x") + area.getAttribute("width") * shares[i] : edge;
      this.add(overlay, "path", { class: `level s${i + 1}`, d: `M${x},${y(h)}H${end}` });
      this.add(overlay, "circle", { cx: x, cy: y(h), r: 2.5 });
    });
  }
}

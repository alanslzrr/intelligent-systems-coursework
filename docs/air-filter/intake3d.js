// Cutaway of the air intake in three dimensions. x: along the air, y: up, z: towards the viewer. The front half is cut away.
import {
  BufferAttribute, BufferGeometry, DynamicDrawUsage, Group, InstancedMesh, LineBasicMaterial, LineSegments, Matrix4, Mesh, MeshLambertMaterial, SphereGeometry, Vector3,
} from "../assets/vendor/three.js";
import { number, percent, t } from "../assets/language.js";
import { colour, Stage } from "../assets/stage3d.js";
import { calm } from "../assets/tiles.js";
import { mulberry } from "./twin.js";

const SIDES = 14, OUTLINE = 0.07;
const LINES = { edges: 0.62, details: 0.13 };
const NARROW = 480;

// Sections along a part: [position, centre, half height, half depth, exponent, rounding]. The exponent takes an ellipse (2) to a box.
const FILTER = { x: 21.6, y: 0.4, tilt: 0.24, half: 10.2, depth: 3.4, pleats: 14, back: 10.4 };
const PIPE = 3.7, BORE = 3.7, SENSOR = 40.4, PLATE = { x: 57.4, y: 0.8, turn: 1.35, reach: 5 };
const HOUSING = [
  [0, -4.6, 4.8, 6.2, 2.8], [1.6, -4.6, 3.3, 4.6, 2.8, 1.4], [11, -4.6, 3.3, 4.6, 2.8, 0.7], [11, 0.4, 10.4, 11, 7, 1.6],
  [32.4, 0.4, 10.4, 11, 7, 1.6], [33.4, 4, 5.4, 5.6, 2, 0.9], [36, 4, PIPE, PIPE, 2, 1.2], [45, 4, PIPE, PIPE, 2],
];
const PORTS = [64.8, 70.2, 75.6, 81], PORT = 1.95;
const PLENUM = [
  [62.5, 0.4, 5.4, 6.2, 3], ...PORTS.flatMap((x) => [[x - PORT, 0.4, 5.4, 6.2, 3], [x + PORT, 0.4, 5.4, 6.2, 3]]), [84.2, 0.4, 5.4, 6.2, 3, 1.8], [84.2, 0.4, 0.001, 0.001, 3],
];

const mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
const minus = (a, b) => a.map((v, i) => v - b[i]);
const cross = ([a, b, c], [d, e, f]) => [b * f - c * e, c * d - a * f, a * e - b * d];
const unit = (v) => { const length = Math.hypot(...v) || 1; return v.map((x) => x / length); };

/** Points through the keys, with rounded corners, and the index of the middle of each corner. `step` adds points in the long segments. */
function curve(keys, step = Infinity) {
  const far = (a, b) => Math.hypot(...minus(a.slice(0, 4), b.slice(0, 4))), points = [], corners = [];
  const reach = (point) => {
    const last = points.at(-1), count = last ? Math.ceil(far(last, point) / step) : 0;
    for (let i = 1; i < count; i++) points.push(mix(last, point, i / count));
    points.push(point);
  };
  keys.forEach((key, i) => {
    const point = key.slice(0, 5), round = key[5];
    if (!round) return reach(point);
    const [from, to] = [keys[i - 1], keys[i + 1]].map((other) => mix(point, other, round / far(key, other)));
    reach(from);
    for (let k = 1; k <= 6; k++) points.push(mix(mix(from, point, k / 6), mix(point, to, k / 6), k / 6));
    corners.push(points.length - 4);
  });
  return { points, corners };
}

/** Points and normals of the back half of a tube, from its top to its bottom. */
function surface(at, stations) {
  const point = ([s, centre, height, depth, n], angle) => {
    const c = Math.cos(angle), d = Math.sin(angle);
    return at(s, centre + height * Math.sign(c) * Math.abs(c) ** (2 / n), depth * Math.sign(d) * Math.abs(d) ** (2 / n));
  };
  const last = stations.length - 1;
  return stations.map((station, i) => Array.from({ length: SIDES + 1 }, (_, j) => {
    const angle = (j / SIDES) * Math.PI;
    const along = minus(point(stations[Math.min(last, i + 1)], angle), point(stations[Math.max(0, i - 1)], angle));
    return { at: point(station, angle), normal: unit(cross(along, minus(point(station, angle + 0.02), point(station, angle - 0.02)))) };
  }));
}

class Faces {
  constructor() { Object.assign(this, { position: [], normal: [], color: [] }); }

  /** Convex face, counterclockwise from outside. shade darkens the colour of the part. */
  add(points, shade = 1, normals = undefined) {
    const flat = normals ? undefined : unit(cross(minus(points[1], points[0]), minus(points[2], points[0])));
    for (let i = 2; i < points.length; i++) {
      for (const k of [0, i - 1, i]) { this.position.push(...points[k]); this.normal.push(...(flat ?? normals[k])); this.color.push(shade, shade, shade); }
    }
  }

  geometry() {
    const geometry = new BufferGeometry();
    for (const name of ["position", "normal", "color"]) geometry.setAttribute(name, new BufferAttribute(new Float32Array(this[name]), 3));
    return geometry;
  }
}

/** Faces and lines of one part: the solid, where it is cut, and the outline of its round surfaces, seen only around them. */
class Part {
  constructor() { Object.assign(this, { solid: new Faces(), cut: new Faces(), outline: new Faces(), edges: [], details: [] }); }

  face(...face) { this.solid.add(...face); }

  line(points, kind = "edges") { for (let i = 1; i < points.length; i++) this[kind].push(...points[i - 1], ...points[i]); }

  box([x0, x1], [y0, y1], [z0, z1], { at = (...p) => p, shade = 1, cut = false } = {}) {
    const p = (i, j, k) => at(i ? x1 : x0, j ? y1 : y0, k ? z1 : z0);
    for (const corners of [[[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], [[1, 0, 0], [0, 0, 0], [0, 1, 0], [1, 1, 0]]]) {
      const points = corners.map((c) => p(...c));
      if (cut && corners[0][2]) this.cut.add(points); else this.face(points, shade);
      this.line([...points, points[0]]);
    }
    for (const [a, b] of [[[0, 0], [0, 1]], [[1, 1], [1, 0]]]) this.face([p(a[0], 0, a[1]), p(b[0], 0, b[1]), p(b[0], 1, b[1]), p(a[0], 1, a[1])], shade);
    this.face([p(0, 1, 1), p(1, 1, 1), p(1, 1, 0), p(0, 1, 0)], shade); this.face([p(0, 0, 0), p(1, 0, 0), p(1, 0, 1), p(0, 0, 1)], shade);
    for (const [i, j] of [[0, 0], [0, 1], [1, 0], [1, 1]]) this.line([p(i, j, 0), p(i, j, 1)]);
  }

  /** Solid cylinder between two points. */
  rod(from, to, radius, { sides = 16, shade = 1, lines = "edges" } = {}) {
    const axis = unit(minus(to, from)), u = unit(cross(axis, Math.abs(axis[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), v = cross(axis, u);
    const out = Array.from({ length: sides + 1 }, (_, i) => u.map((a, k) => a * Math.cos((i / sides) * 2 * Math.PI) + v[k] * Math.sin((i / sides) * 2 * Math.PI)));
    const [start, end] = [from, to].map((centre) => out.map((n) => centre.map((a, k) => a + n[k] * radius)));
    for (let i = 0; i < sides; i++) this.face([start[i], start[i + 1], end[i + 1], end[i]], shade, [out[i], out[i + 1], out[i + 1], out[i]]);
    this.face(end.slice(1), shade); this.face(start.slice(1).reverse(), shade);
    this.line(start, lines); this.line(end, lines);
  }

  /** Half tube between two surfaces, with its cut faces towards the viewer. `open(x)` leaves holes at its bottom. */
  tube(inner, outer, { shade = 1, open = () => false, ends = true } = {}) {
    const last = inner.length - 1, back = ({ normal }) => normal.map((v) => -v);
    for (let i = 0; i < last; i++) {
      const hole = open((inner[i][SIDES].at[0] + inner[i + 1][SIDES].at[0]) / 2);
      for (let j = 0; j < SIDES; j++) {
        if (hole && j === SIDES - 1) continue;
        const a = [outer[i][j], outer[i + 1][j], outer[i + 1][j + 1], outer[i][j + 1]], b = [inner[i][j], inner[i][j + 1], inner[i + 1][j + 1], inner[i + 1][j]];
        this.face(a.map((p) => p.at), shade, a.map((p) => p.normal));
        this.outline.add(a.map((p) => p.at.map((v, k) => v + p.normal[k] * OUTLINE)).reverse());
        this.face(b.map((p) => p.at), shade, b.map(back));
      }
      for (const [j, low, high] of [[0, inner, outer], [SIDES, outer, inner]]) {
        if (hole && j) continue;
        this.cut.add([low[i][j].at, low[i + 1][j].at, high[i + 1][j].at, high[i][j].at]);
        this.line([low[i][j].at, low[i + 1][j].at]); this.line([high[i][j].at, high[i + 1][j].at]);
      }
    }
    if (!ends) return;
    for (const i of [0, last]) {
      for (let j = 0; j < SIDES; j++) {
        const ring = [outer[i][j].at, outer[i][j + 1].at, inner[i][j + 1].at, inner[i][j].at];
        this.face(i ? ring.reverse() : ring, shade);
      }
      for (const side of [inner, outer]) this.line(side[i].map((p) => p.at));
      for (const j of [0, SIDES]) this.line([inner[i][j].at, outer[i][j].at]);
    }
  }

  /** Wall of constant thickness along the keys. */
  shell(at, keys, thick, options) {
    const { points: stations, corners } = curve(keys), inner = surface(at, stations);
    this.tube(inner, inner.map((ring) => ring.map(({ at: p, normal }) => ({ at: p.map((v, k) => v + normal[k] * thick), normal }))), options);
    for (const i of corners) this.line(inner[i].map((p) => p.at), "details");
  }

  /** Ring between two sections [centre, half height, half depth, exponent], from s0 to s1. */
  collar(at, [s0, s1], inner, outer, options) { this.tube(...[inner, outer].map((section) => surface(at, [[s0, ...section], [s1, ...section]])), options); }
}

const straight = (s, u, v) => [s, u, -v], down = (s, u, v) => [u, -s, -v];
const { sin, cos } = { sin: Math.sin(FILTER.tilt), cos: Math.cos(FILTER.tilt) };
/** Point of the tilted filter: q through it, p along it. */
const panel = (q, p, v) => [FILTER.x + q * cos + p * sin, FILTER.y - q * sin + p * cos, -v];
const tilted = (q, p, z) => panel(q, p, -z);

function build() {
  const parts = Object.fromEntries(["housing", "rubber", "filter", "sensor", "throttle", "plate", "engine"].map((name) => [name, new Part()]));
  const { housing, rubber, filter, sensor, throttle, plate, engine } = parts;

  // Snorkel, air box and pipe of the sensor. The two halves of the box meet at a flange, along the filter.
  housing.shell(straight, HOUSING, 0.6);
  for (const [q0, q1] of [[-0.75, 0], [0, 0.75]]) housing.collar(panel, [q0, q1], [0, 11.2, 11.5, 7], [0, 12.3, 12.6, 7]);
  for (const z of [-2.2, -8.8]) {
    housing.box([-1.1, 1.1], [12.3, 12.7], [z - 0.8, z + 0.8], { at: tilted, shade: 0.7 }); housing.box([-1.5, -1.1], [11.7, 12.7], [z - 0.8, z + 0.8], { at: tilted, shade: 0.7 });
  }
  for (const x of [27.2, 29.2, 31.2]) housing.box([x - 0.22, x + 0.22], [11.4, 11.9], [-9.4, 0], { shade: 0.96 });

  // Pleated filter in its frame.
  const { half, depth, pleats, back } = FILTER, pitch = (2 * half - 1.6) / pleats, first = -half + 0.8, sheet = 0.34;
  for (let i = 0; i < pleats; i++) {
    for (const [p0, p1, q0, q1] of [[i, i + 0.5, 0, depth], [i + 0.5, i + 1, depth, 0]].map(([a, b, ...q]) => [first + a * pitch, first + b * pitch, ...q])) {
      const front = [panel(q0, p0, 0), panel(q1, p1, 0)], rear = [panel(q0, p0, back), panel(q1, p1, back)], thick = (p) => [p[0] + sheet * cos, p[1] - sheet * sin, p[2]];
      filter.face([front[0], front[1], rear[1], rear[0]]);
      filter.face([front[1], front[0], rear[0], rear[1]].map(thick));
      filter.cut.add([front[0], thick(front[0]), thick(front[1]), front[1]]);
      filter.line(front); filter.line(front.map(thick));
      filter.line([front[0], rear[0]]); filter.line([thick(front[1]), thick(rear[1])]);
    }
  }
  const frame = { at: tilted, shade: 0.7, cut: true };
  for (const [p0, p1] of [[half - 0.8, half + 0.2], [-half - 0.2, -half + 0.8]]) filter.box([-0.6, depth + 0.6], [p0, p1], [-back, 0], frame);
  filter.box([-0.6, depth + 0.6], [-half + 0.8, half - 0.8], [-back - 0.5, -back], frame);

  // Flow sensor: it hangs from the top of the pipe, with its hot wire across the air. It is not cut.
  const top = 4 + PIPE + 0.6, steel = { shade: 0.75, sides: 8 };
  housing.box([SENSOR - 2.5, SENSOR + 2.5], [top - 0.5, top + 0.5], [-2.2, 0], { cut: true });
  sensor.box([SENSOR - 2.3, SENSOR + 2.3], [top + 0.5, top + 1.1], [-1.9, 1.9]);
  for (const x of [-1.75, 1.75]) sensor.rod([SENSOR + x, top + 1.1, 1.1], [SENSOR + x, top + 1.5, 1.1], 0.42, steel);
  sensor.box([SENSOR - 1.1, SENSOR + 1.1], [top + 1.1, top + 3.4], [-1.3, 1.3]);
  sensor.box([SENSOR - 1.1, SENSOR + 2.6], [top + 3.4, top + 5.2], [-1.3, 1.3]); sensor.box([SENSOR + 2.6, SENSOR + 3.4], [top + 3.2, top + 5.4], [-1.5, 1.5]);
  sensor.box([SENSOR + 0.6, SENSOR + 2.6], [top + 5.2, top + 5.6], [-0.5, 0.5]);
  sensor.box([SENSOR - 0.8, SENSOR + 0.8], [4.6, top + 0.5], [-0.55, 0.55]);
  sensor.box([SENSOR - 0.8, SENSOR - 0.1], [1.8, 4.6], [-0.55, 0.55]);
  for (const y of [2.2, 5.2]) sensor.rod([SENSOR - 0.8, y, 0], [SENSOR - 2.4, y, 0], 0.16, steel);

  // Bellows between the pipe and the throttle, with a clamp at each end.
  const folds = Array.from({ length: 9 }, (_, i) => { const k = (i + 1) / 10; return [44.8 + 9.4 * k, 4 - 3.2 * k * k * (3 - 2 * k), 4.35 + (i % 2 ? -0.45 : 0.45), 4.35 + (i % 2 ? -0.45 : 0.45), 2, 0.62]; });
  rubber.shell(straight, [[43, 4, 4.3, 4.3, 2], [44.8, 4, 4.3, 4.3, 2], ...folds, [54.2, 0.8, 4.4, 4.4, 2], [55.6, 0.8, 4.4, 4.4, 2]], 0.45, { shade: 0.62 });
  for (const [x, y] of [[43.9, 4], [54.9, 0.8]]) {
    housing.collar(straight, [x - 0.45, x + 0.45], [y, 4.75, 4.75, 2], [y, 5.05, 5.05, 2]);
    housing.box([x - 0.7, x + 0.7], [y + 4.3, y + 5.8], [-2.6, -0.6]);
  }

  // Throttle body, with its plate on a shaft that crosses it.
  const { y } = PLATE;
  throttle.collar(straight, [54.2, 56], [y, BORE, BORE, 2], [y, BORE + 0.68, BORE + 0.68, 2]);
  throttle.collar(straight, [56, 60.2], [y, BORE, BORE, 2], [y, 5.1, 5.1, 2.4]);
  throttle.collar(straight, [60.2, 61.4], [y, BORE, BORE, 2], [0.4, 6.2, 7, 5]);
  for (const side of [1, -1]) throttle.rod([59.7, y + side * 4.9, -4.5], [60.2, y + side * 4.9, -4.5], 0.55, { sides: 6 });
  throttle.rod([PLATE.x, y, -8.6], [PLATE.x, y, 4.6], 0.42); throttle.rod([PLATE.x, y, -10.6], [PLATE.x, y, -5.2], 2.4, { sides: 24 });
  plate.rod([-0.14, 0, 0], [0.14, 0, 0], BORE - 0.08, { sides: 40 });
  plate.box([-0.32, 0.32], [-0.62, 0.62], [-3, 3], { shade: 0.85 });

  // Manifold: a chamber with a pipe to each cylinder.
  engine.collar(straight, [61.4, 62.5], [y, BORE, BORE, 2], [0.4, 6.2, 7, 5]);
  engine.shell(straight, PLENUM, 0.6, { ends: false, open: (x) => PORTS.some((port) => Math.abs(x - port) < PORT) });
  for (const x of PORTS) {
    engine.collar(down, [4.75, 5.15], [x, PORT, PORT, 2], [x, 2.5, 3, 6]);
    engine.shell(down, [[5.1, x, PORT, PORT, 2], [12.4, x, PORT, PORT, 2]], 0.45);
    engine.collar(down, [11.4, 12.6], [x, PORT, PORT, 2], [x, 2.7, 3.4, 9]);
  }
  for (const x of [66, 79]) { engine.rod([x, 5.6, -2.6], [x, 7.4, -2.6], 0.75); engine.rod([x, 7.4, -2.6], [x, 8.6, -2.6], 0.5); }
  return parts;
}

/** Path of the air to each cylinder, sampled at equal times: x, y, the direction, the half height and half depth of the stream, and its speed. */
function routes(count) {
  return PORTS.map((port) => {
    const { points } = curve([
      [0, -4.6, 2.7, 3.8, 0], [11, -4.6, 2.7, 3.8, 0, 3], [18, -1, 9, 9, 0, 5], [28, 1.4, 9, 9, 0, 5], [35, 4, 3, 3, 0, 3], [45, 4, 3, 3, 0, 3], [54.5, 0.8, 3, 3, 0, 3],
      [62, 0.8, 3, 3, 0, 1.5], [port, 0, 1.6, 1.6, 0, 2.6], [port, -12.6, 1.5, 1.5, 0],
    ], 0.4);
    const speeds = points.map((p) => (3.2 / Math.sqrt(p[2] * p[3])) ** 0.6), times = [0];
    for (let i = 1; i < points.length; i++) times.push(times[i - 1] + Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]) / speeds[i]);
    const table = new Float32Array(count * 7);
    for (let k = 0, i = 1; k < count; k++) {
      const time = (k / (count - 1)) * times.at(-1);
      while (times[i] < time && i < times.length - 1) i++;
      const p = mix(points[i - 1], points[i], Math.min(1, (time - times[i - 1]) / (times[i] - times[i - 1])));
      const [dx, dy] = unit(minus(points[i], points[i - 1]));
      table.set([p[0], p[1], dx, dy, p[2], p[3], speeds[i]], k * 7);
    }
    return table;
  });
}

const SAMPLES = 400, FLECKS = 400, GRAINS = 900;

export class Intake3D extends Stage {
  #meshes = []; #placed = {}; #shown = { throttle: 0.3, measured: 10 };

  constructor(host) {
    super(host, { ...(host.clientWidth < NARROW ? { azimuth: -0.72, reach: 0.3 } : { azimuth: -0.42, reach: 0.55 }), elevation: 0.36 });
    this.state = { measured: 10, clogging: 0, throttle: 0.3 };
    this.valve = new Group();
    this.valve.position.set(PLATE.x, PLATE.y, 0);
    this.model.add(this.valve);
    for (const [name, part] of Object.entries(build())) this.#mesh(name, part);
    this.#air(); this.#dust(); this.#fill();
    this.labels = ["filter", "sensor", "throttle", "engine"].map((name) => {
      const group = this.add(this.overlay, "g", { "data-part": name }), line = this.add(group, "path", {}), dot = this.add(group, "circle", { r: 2.5 });
      const text = this.add(group, "text", { "text-anchor": "middle" }), title = this.add(text, "tspan", {}), value = this.add(text, "tspan", { class: "value" });
      return { name, group, line, dot, text, title, value };
    });
    this.light(new Vector3(42, 0, -4), 48, [-0.5, 0.9, 1.2]);
    this.paint(); this.refresh();
    this.animate((seconds) => this.#step(seconds));
  }

  #mesh(name, part) {
    const parent = name === "plate" ? this.valve : this.model, own = { plate: "throttle", housing: "", rubber: "" }[name] ?? name;
    const add = (kind, object) => { parent.add(object); this.#meshes.push(Object.assign(object, { name: own, part: name, kind })); };
    for (const kind of ["solid", "cut", "outline"]) {
      if (!part[kind].position.length) continue;
      const mesh = new Mesh(part[kind].geometry(), new MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 }));
      mesh.castShadow = kind === "solid"; mesh.receiveShadow = kind !== "outline";
      add(kind, mesh);
    }
    for (const kind in LINES) {
      if (!part[kind].length) continue;
      add(kind, new LineSegments(new BufferGeometry().setAttribute("position", new BufferAttribute(new Float32Array(part[kind]), 3)), new LineBasicMaterial({ transparent: true })));
    }
  }

  /** The hot wire, and the flecks that show the air. */
  #air() {
    const random = mulberry(7), wire = new Part();
    wire.rod([SENSOR - 2.4, 2.2, 0], [SENSOR - 2.4, 5.2, 0], 0.2, { sides: 8, lines: "details" });
    this.#mesh("wire", wire);
    this.routes = routes(SAMPLES);
    this.flecks = Array.from({ length: FLECKS }, (_, i) => {
      const angle = random() * Math.PI, radius = Math.sqrt(random());
      return { at: random(), up: radius * Math.cos(angle), back: radius * Math.sin(angle), pace: 0.7 + random() * 0.6, share: (i % 100) / 100, route: this.routes[i % 4] };
    });
    this.air = new InstancedMesh(new SphereGeometry(1, 8, 6), new MeshLambertMaterial(), FLECKS);
    this.air.instanceMatrix.setUsage(DynamicDrawUsage);
    this.air.frustumCulled = false;
    this.model.add(this.air);
  }

  /** Dust in the folds, that fills them, and its grains on the paper. */
  #dust() {
    const { half, depth, pleats, back } = FILTER, pitch = (2 * half - 1.6) / pleats, random = mulberry(11);
    const wedge = new Part(), corners = [[0, 0], [-depth, pitch / 2], [-depth, -pitch / 2]];
    const [a, b, c] = corners.map(([q, p]) => [q * cos + p * sin, p * cos - q * sin, 0]), far = (p) => [p[0], p[1], -back + 0.05];
    wedge.face([a, b, c], 0.85); wedge.face([b, far(b), far(c), c]);
    this.folds = Array.from({ length: pleats }, (_, i) => panel(depth - 0.12, -half + 0.8 + (i + 0.5) * pitch, 0));
    this.cake = new InstancedMesh(wedge.solid.geometry(), new MeshLambertMaterial({ vertexColors: true }), pleats);
    this.grains = new InstancedMesh(new SphereGeometry(1, 5, 4), new MeshLambertMaterial(), GRAINS);
    const matrix = new Matrix4();
    for (let i = 0; i < GRAINS; i++) {
      const k = random(), side = random() < 0.5 ? -1 : 1, size = 0.06 + random() * 0.12;
      const [x, y, z] = panel(depth * (1 - k) - 0.1, -half + 0.8 + (Math.floor(random() * pleats) + 0.5 + side * k * 0.5) * pitch, random() * back);
      this.grains.setMatrixAt(i, matrix.makeScale(size, size, size).setPosition(x, y, z));
    }
    this.cake.receiveShadow = this.grains.receiveShadow = true;
    this.cake.frustumCulled = this.grains.frustumCulled = false;
    this.model.add(this.cake, this.grains);
  }

  set(state) {
    const dirty = state.clogging !== this.state.clogging;
    this.state = state;
    this.host.setAttribute("aria-label", t("Cutaway of the air intake: air crosses the filter, the flow sensor and the throttle before it reaches the engine. The arrow keys turn it."));
    // The space at the end is as wide as a digit: the label stays in place while the trip plays.
    this.texts = {
      filter: t("Filter"), clogged: percent(100 * state.clogging), sensor: t("Flow sensor"), measured: `${number(state.measured, 1)} g/s`.padEnd(8, "\u2007"), throttle: t("Throttle"), engine: t("To the engine"),
    };
    if (dirty) this.#fill();
    if (calm.matches) { Object.assign(this.#shown, state); this.#turnPlate(); this.#move(0); }
    this.render();
  }

  /** The folds fill in proportion to the clogging. */
  #fill() {
    const level = Math.min(1, this.state.clogging / 0.5), size = 0.92 * level, matrix = new Matrix4();
    this.folds.forEach((at, i) => this.cake.setMatrixAt(i, matrix.makeScale(size, size, 1).setPosition(...at)));
    this.cake.visible = level > 0;
    this.cake.instanceMatrix.needsUpdate = true;
    this.grains.count = Math.round(GRAINS * level);
  }

  #turnPlate() {
    this.valve.rotation.z = this.#shown.throttle * PLATE.turn;
    this.renderer.shadowMap.needsUpdate = true;
  }

  /** The plate and the air follow the state without jumps while the trip plays. */
  #step(seconds) {
    const shown = this.#shown, k = 1 - Math.exp(-seconds / 0.12), turn = this.state.throttle - shown.throttle;
    shown.measured += (this.state.measured - shown.measured) * k;
    if (Math.abs(turn) > 0.001) { shown.throttle += turn * k; this.#turnPlate(); }
    this.#move(seconds);
  }

  #move(seconds) {
    const { array } = this.air.instanceMatrix, speed = 0.04 + 0.009 * this.#shown.measured, stretch = 0.6 + 0.013 * this.#shown.measured, pass = 1 - this.state.clogging;
    const lean = this.#shown.throttle * PLATE.turn, tall = Math.cos(lean), edge = (BORE * Math.sin(lean)) / PLATE.reach;
    for (let i = 0; i < FLECKS; i++) {
      const fleck = this.flecks[i], { route } = fleck, o = i * 16;
      fleck.at = (fleck.at + seconds * speed * fleck.pace) % 1;
      const k = Math.floor(fleck.at * (SAMPLES - 1)) * 7, r = fleck.at * (SAMPLES - 1) % 1;
      const height = fleck.up * (route[k + 4] + (route[k + 11] - route[k + 4]) * r), pace = route[k + 6];
      let dx = route[k + 2], dy = route[k + 3];
      const x = route[k] + (route[k + 7] - route[k]) * r - dy * height;
      let y = route[k + 1] + (route[k + 8] - route[k + 1]) * r + dx * height;
      // The air goes around the plate, through the gaps over and under it.
      const side = fleck.up < 0 ? -1 : 1, from = (x - PLATE.x) / PLATE.reach + side * edge, away = Math.abs(from);
      if (away < 1) {
        const wall = Math.sqrt(BORE ** 2 - (0.3 + fleck.back * route[k + 5]) ** 2), gap = PLATE.y + side * wall * (tall + (1 - tall) * (0.3 + 0.4 * Math.abs(fleck.up)));
        const near = Math.min(1, 1.2 * dx * dx), climb = dy + ((y - gap) * near * dx * 6 * from * (1 - away)) / PLATE.reach, length = Math.hypot(dx, climb);
        y += (gap - y) * near * (1 - away * away * (3 - 2 * away));
        dx /= length; dy = climb / length;
      }
      // Behind the filter, only the share of the air that crosses it is drawn.
      const kept = fleck.share >= pass && (x - FILTER.x) * cos - (y - FILTER.y) * sin > FILTER.depth / 2;
      const long = kept ? 0 : stretch * pace, thin = kept ? 0 : 0.14;
      array[o] = dx * long; array[o + 1] = dy * long;
      array[o + 4] = -dy * thin; array[o + 5] = dx * thin;
      array[o + 10] = thin;
      array[o + 12] = x; array[o + 13] = y; array[o + 14] = -0.3 - fleck.back * route[k + 5]; array[o + 15] = 1;
    }
    this.air.instanceMatrix.needsUpdate = true;
  }

  paint() {
    const own = { sensor: "color-mix(in oklab, var(--s3) 42%, var(--solid))", wire: "var(--s3)" }, quiet = (name) => this.marked && name !== this.marked;
    for (const { name, part, kind, material } of this.#meshes) {
      const faint = quiet(name) ? 0.6 : 0;
      if (kind in LINES) {
        material.color.copy(colour("var(--ink)"));
        material.opacity = LINES[kind] * (quiet(name) ? 0.3 : 1);
      } else if (kind === "outline") {
        // The same tone from every side.
        material.color.set(0);
        material.emissive.copy(colour("color-mix(in srgb, var(--ink) 62%, var(--solid))")).lerp(colour("var(--surface)"), faint);
      } else if (kind === "cut") material.color.copy(colour("color-mix(in oklab, var(--ink) 38%, var(--solid))")).lerp(colour("var(--surface)"), faint);
      else material.color.copy(colour(own[part] ?? "var(--solid)")).lerp(colour("var(--surface)"), faint);
    }
    for (const dust of [this.cake, this.grains]) dust.material.color.copy(colour("var(--s2)")).lerp(colour("var(--surface)"), quiet("filter") ? 0.6 : 0);
    this.air.material.color.copy(colour("var(--s1)"));
    this.#placed.labels = undefined;
  }

  /** The height is set in the style sheet, which reserves it before the drawing loads. */
  height(width) {
    if (width !== this.#placed.width) this.#placed = { width, height: parseFloat(getComputedStyle(this.host).getPropertyValue("--height")) };
    return this.#placed.height;
  }

  /** The whole intake fits in the drawing, from the first angle or a wider one. */
  aim(width, height) {
    if (this.#placed.angle === this.angle) return;
    this.#placed.angle = this.angle; this.#placed.labels = undefined;
    const { camera } = this, narrow = width < NARROW, room = narrow ? { top: 30, bottom: 12 } : { top: 30, bottom: 4 };
    camera.fov = (Math.atan(Math.tan(0.24) / camera.aspect) * 360) / Math.PI;
    const place = (azimuth, distance, centre) => { camera.position.copy(centre).addScaledVector(this.back(azimuth), distance); camera.lookAt(centre); camera.updateProjectionMatrix(); camera.updateMatrixWorld(); };
    const centre = new Vector3(42, 0, -3), point = new Vector3();
    let distance = 180;
    const fit = (azimuth, closer) => {
      for (let i = 0; i < 4; i++) {
        place(azimuth, distance, centre);
        const low = [Infinity, Infinity], high = [-Infinity, -Infinity];
        for (const corner of HULL) {
          point.set(...corner).project(camera);
          [point.x, point.y].forEach((v, k) => { low[k] = Math.min(low[k], v); high[k] = Math.max(high[k], v); });
        }
        const tall = 1 - (room.top + room.bottom) / height, scale = Math.max((high[0] - low[0]) / 2 / (1 - 4 / width), (high[1] - low[1]) / 2 / tall);
        const half = distance * Math.tan((camera.fov * Math.PI) / 360);
        centre.addScaledVector(point.set(1, 0, 0).applyQuaternion(camera.quaternion), ((low[0] + high[0]) / 2) * half * camera.aspect);
        centre.addScaledVector(point.set(0, 1, 0).applyQuaternion(camera.quaternion), ((low[1] + high[1]) / 2 - (room.bottom - room.top) / height) * half);
        if (closer || scale > 1) distance *= scale;
      }
    };
    fit(this.azimuth, true);
    if (this.angle !== this.azimuth) fit(this.angle, false);
    place(this.angle, distance, centre);
  }

  /** The labels stay over or under the point they mark, in one row on each side, without touching each other. */
  label(width, height) {
    const { texts } = this, narrow = width < NARROW;
    if (!texts || this.#placed.labels === texts) return;
    this.#placed.labels = texts;
    const values = { filter: narrow ? texts.clogged : t("{value} clogged", { value: texts.clogged }), sensor: texts.measured };
    for (const label of this.labels) {
      const value = values[label.name];
      label.title.textContent = value ? `${texts[label.name]} ` : texts[label.name];
      label.value.textContent = value ?? "";
      label.group.setAttribute("class", label.name === this.marked ? "on" : "");
      Object.assign(label, { at: this.project(ANCHORS[label.name]), half: label.text.getComputedTextLength() / 2, low: label.name === "engine" || (narrow && label.name === "throttle") });
    }
    for (const low of [false, true]) {
      const row = this.labels.filter((label) => label.low === low), y = low ? height - 6 : 14;
      let edge = 0;
      for (const label of row) { label.x = Math.max(edge + label.half, label.at.x); edge = label.x + label.half + 14; }
      edge = width;
      for (const label of row.toReversed()) { label.x = Math.min(edge - label.half, label.x); edge = label.x - label.half - 14; }
      for (const { text, line, dot, at, x } of row) {
        text.setAttribute("x", x); text.setAttribute("y", y);
        dot.setAttribute("cx", at.x); dot.setAttribute("cy", at.y);
        line.setAttribute("d", `M${x},${low ? y - 15 : y + 6}L${at.x},${at.y}`);
      }
    }
  }
}

const ANCHORS = { filter: panel(0, 7.8, 4), sensor: [SENSOR + 0.6, 12.6, 1.5], throttle: [PLATE.x, PLATE.y, 4.6], engine: [81, -9, -PORT] };
// Points around the whole drawing, with room for the label under the manifold.
const BELOW = -16;
const HULL = [
  [0, 0.8, 0], [0, -10, 0], [0, -4.6, -6.8], [10, 12.4, 0], [24, 13, -12], [24, 13, 0], [9, -11.6, 0], [32, -10.8, 0], [SENSOR, 13.7, 1.5], [84.8, 5, 0], [82, 6, -6], [84, BELOW, 0], [62, BELOW, 0], [84, BELOW, -3.4],
];

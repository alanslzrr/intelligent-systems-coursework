// Turbofan in three dimensions, cut away. The outlines are those of the flat drawing, turned around the axis of the engine.
import {
  BufferAttribute, BufferGeometry, CylinderGeometry, DirectionalLight, DynamicDrawUsage, Group, InstancedMesh, LineBasicMaterial, LineSegments, Matrix4, Mesh, MeshLambertMaterial, Vector3,
} from "../assets/vendor/three.js";
import { current, percent, t } from "../assets/language.js";
import { colour, Stage } from "../assets/stage3d.js";
import { BODY, LABELS, PARTS } from "./drawing.js";

const SCALE = 0.2, MIDDLE = 341, TURN = 2 * Math.PI, STEPS = 96;
const CUT = { from: 1.9, to: TURN }; // what is left of the bodies: the rest is open, upwards and to the front
const LINES = { edges: 0.62, details: 0.2 };
const SPEED = { low: 0.5, high: 0.85 }; // radians per second, slow enough to follow a blade
const NARROW = 640, SHORT = { "Combustor": "Comb.", "Core shaft": "Core" };

/** Rows of blades of each part: [rows, blades in a row, length along the axis, angle to it, shaft]. */
const ROWS = {
  "Low-pressure compressor": [3, 30, 11, 0.6, "low"], "High-pressure compressor": [7, 36, 7, 0.7, "high"],
  "High-pressure turbine": [2, 38, 9, -0.6, "high"], "Low-pressure turbine": [4, 40, 10, -0.6, "low"],
};
// Point of each label: along the axis, away from it, and around it. No other part covers it from any side.
const ANCHORS = {
  "Fan": [108, 74, 0.3], "Low-pressure compressor": [180, 49, 0.9], "High-pressure compressor": [262, 44, 0.7], "Core shaft": [364, 14, 0.9],
  "Combustor": [392, 50, 0], "High-pressure turbine": [432, 34, 0.6], "Low-pressure turbine": [517, 54, 1.2],
};

const at = ([x, r], angle) => [(x - MIDDLE) * SCALE, r * SCALE * Math.cos(angle), r * SCALE * Math.sin(angle)];
const between = (a, b, k) => a + (b - a) * k;

/** Mix as the eye sees it, so that a light orange does not turn pink. */
const channel = (a, b, k) => between(Math.sqrt(a), Math.sqrt(b), k) ** 2;
const mix = (target, a, b, k) => target.setRGB(channel(a.r, b.r, k), channel(a.g, b.g, k), channel(a.b, b.b, k));

/** Places of `count` things around the axis, only outside the cut when they do not turn. */
const around = (count, place, still) => Array.from({ length: count }, (_, i) => [...place, (i * TURN) / count]).filter((v) => !still || v.at(-1) > CUT.from + 0.05);

/** Points along a chain of cubic curves. */
function curve(points, steps = 14) {
  const out = [points[0]];
  for (let i = 0; i + 3 < points.length; i += 3) {
    for (let j = 1; j <= steps; j++) {
      const k = j / steps, m = 1 - k, w = [m ** 3, 3 * m * m * k, 3 * m * k * k, k ** 3];
      out.push([0, 1].map((axis) => w.reduce((sum, v, n) => sum + v * points[i + n][axis], 0)));
    }
  }
  return out;
}

/** Surfaces and lines of one part. Outlines go clockwise with the axis to the right, so that their normals point out. */
class Solid {
  faces = []; normals = []; shades = []; edges = []; details = []; profiles = [];

  /** Flat or smooth face, counterclockwise from outside. `shade` darkens its colour. */
  quad(points, normals, shade = 1) {
    for (const i of [0, 1, 2, 0, 2, 3]) {
      this.faces.push(...points[i]); this.normals.push(...normals[i]); this.shades.push(shade, shade, shade);
    }
  }

  ring(point, { from = 0, to = TURN } = {}, kind = "edges") {
    if (point[1] < 1) return;
    const steps = Math.ceil((STEPS * (to - from)) / TURN);
    for (let i = 0; i < steps; i++) this[kind].push(...at(point, between(from, to, i / steps)), ...at(point, between(from, to, (i + 1) / steps)));
  }

  /** Turn an outline around the axis. Corners get a line, and gentle changes of direction are smooth. */
  turn(points, { from = 0, to = TURN, closed = false } = {}) {
    const count = points.length - (closed ? 0 : 1), end = (i) => points[(i + 1) % points.length];
    const across = Array.from({ length: count }, (_, i) => {
      const [a, b] = [points[i], end(i)], length = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      return [(a[1] - b[1]) / length, (b[0] - a[0]) / length];
    });
    const smooth = (i, j) => {
      const a = across[i], b = across[closed ? (j + count) % count : j];
      if (!b || a[0] * b[0] + a[1] * b[1] < 0.8) return;
      const length = Math.hypot(a[0] + b[0], a[1] + b[1]);
      return [(a[0] + b[0]) / length, (a[1] + b[1]) / length];
    };
    const steps = Math.ceil((STEPS * (to - from)) / TURN);
    for (let i = 0; i < count; i++) {
      const a = points[i], b = end(i), before = smooth(i, i - 1), after = smooth(i, i + 1), n = before ?? across[i], m = after ?? across[i];
      if (!before) this.ring(a, { from, to });
      if (!after && !closed && i === count - 1) this.ring(b, { from, to });
      for (let j = 0; j < steps; j++) {
        const u = between(from, to, j / steps), v = between(from, to, (j + 1) / steps), out = ([x, r], angle) => [x, r * Math.cos(angle), r * Math.sin(angle)];
        this.quad([at(a, u), at(a, v), at(b, v), at(b, u)], [out(n, u), out(n, v), out(m, v), out(m, u)]);
      }
      if (across[i][1] > 0) this.profiles.push([a, n, b, m, from, to]);
    }
  }

  /** Body between two lines with the same number of points, open at the cut. */
  shell(outer, inner) {
    this.turn([...outer, ...inner.toReversed()], { ...CUT, closed: true });
    for (const [angle, side] of [[CUT.from, -1], [CUT.to, 1]]) {
      const normal = [0, -side * Math.sin(angle), side * Math.cos(angle)];
      for (let i = 0; i + 1 < outer.length; i++) {
        const quad = [inner[i], inner[i + 1], outer[i + 1], outer[i]].map((p) => at(p, angle));
        this.quad(side > 0 ? quad : quad.reverse(), Array(4).fill(normal), 0.95);
        this.edges.push(...quad[0], ...quad[1], ...quad[2], ...quad[3]);
      }
      for (const i of [0, outer.length - 1]) this.edges.push(...at(outer[i], angle), ...at(inner[i], angle));
    }
  }

  geometry() {
    return attributes({ position: this.faces, normal: this.normals, color: this.shades });
  }
}

function attributes(arrays) {
  const geometry = new BufferGeometry();
  for (const name in arrays) geometry.setAttribute(name, new BufferAttribute(new Float32Array(arrays[name]), 3));
  return geometry;
}

/** Twisted blade of height 1. `chord` and `angle` go from the root to the tip. The root is darker, as it gets less light. */
function blade({ sections, chord, angle, camber, thick }) {
  const position = [], color = [], index = [], across = 6, rim = [];
  for (const side of [1, -1]) {
    for (let i = 0; i <= sections; i++) {
      const s = i / sections, c = between(...chord, s), turn = between(...angle, s ** 0.8), shade = between(0.72, 1, Math.min(1, s * 1.8));
      for (let j = 0; j <= across; j++) {
        const u = j / across, off = c * (4 * camber * u * (1 - u) + side * between(...thick, s) * Math.sin(Math.PI * u ** 0.7)), along = (u - 0.5) * c;
        position.push(along * Math.cos(turn) - off * Math.sin(turn), s, along * Math.sin(turn) + off * Math.cos(turn));
        color.push(shade, shade, shade);
      }
    }
  }
  const row = across + 1, half = row * (sections + 1);
  for (let i = 0; i < sections; i++) {
    for (let j = 0; j < across; j++) {
      const a = i * row + j, quad = [a, a + row, a + row + 1, a + 1];
      index.push(...[0, 2, 1, 0, 3, 2].map((k) => quad[k]), ...[0, 1, 2, 0, 2, 3].map((k) => quad[k] + half));
    }
  }
  const tip = sections * row;
  for (let j = 0; j < across; j++) index.push(tip + j, tip + j + 1 + half, tip + j + half, tip + j, tip + j + 1, tip + j + 1 + half);
  const geometry = attributes({ position, color }), point = (k) => position.slice(3 * k, 3 * k + 3);
  geometry.setIndex(index);
  geometry.computeVertexNormals();
  for (let i = 0; i < sections; i++) rim.push(point(i * row), point((i + 1) * row), point(i * row + across), point((i + 1) * row + across));
  for (let j = 0; j < across; j++) rim.push(point(tip + j), point(tip + j + 1), point(tip + half + j), point(tip + half + j + 1));
  return { geometry, rim };
}

export class Engine3D extends Stage {
  #materials = {}; #labels = {}; #profiles = []; #speed = 0; #target = 0; #view = {}; #layout = "";

  constructor(host) {
    super(host, { azimuth: -0.36, reach: 0.52, elevation: 0.3 });
    this.shafts = { low: new Group(), high: new Group(), still: new Group() };
    this.model.add(...Object.values(this.shafts));
    this.#build();
    this.hull = [...curve(BODY.nacelle.outer, 3), ...curve(BODY.cowl.outer, 3), BODY.spinner[0], BODY.cone.at(-1)]
      .flatMap((point) => Array.from({ length: 20 }, (_, i) => new Vector3(...at(point, (i * TURN) / 20))));
    this.light(new Vector3(0, 0, 0), 66, [-0.75, 1, 0.8]);
    this.sun.intensity = 1.8;
    // A second light, without shadows, keeps the inside readable.
    const fill = new DirectionalLight(0xffffff, 1);
    fill.position.set(0.5, 0.3, 1);
    this.scene.add(fill);
    this.refresh();
    for (const name of Object.keys(ANCHORS)) {
      const group = this.add(this.overlay, "g", { "data-part": name }), path = this.add(group, "path", {}), dot = this.add(group, "circle", { r: 2.5 });
      const text = this.add(group, "text", {});
      this.#labels[name] = { group, path, dot, text, title: this.add(text, "tspan", {}), value: this.add(text, "tspan", { class: "value" }), k: 0, share: "" };
    }
  }

  #build() {
    const body = new Solid(), low = new Solid(), { nacelle, cowl, spinner, cone } = BODY;
    body.shell(curve(nacelle.outer), curve(nacelle.inner));
    body.shell(curve(cowl.outer), curve(cowl.inner));
    // Casing around the blades of the core.
    const casing = [[144, 57], [216, 51], [330, 41], [342, 45], [357, 56], [403, 56], [418, 45.5], [456, 49], [540, 65]];
    body.shell(casing.map(([x, r]) => [x, r + 2.2]), casing);
    body.turn([[546, 0], ...curve(cone)]);
    low.turn(curve(spinner));
    // The mark that shows from the front that the fan turns.
    const mark = curve(spinner, 40).slice(8, 34).map(([x, r], i) => at([x, r + 0.2], 0.12 * i));
    mark.slice(1).forEach((p, i) => low.edges.push(...mark[i], ...p));
    low.turn([[118, 6], [548, 6]]);
    for (const [x, r] of [31, 38, 48].map((i) => curve(nacelle.outer, 28)[i])) body.ring([x, r + 0.2], CUT, "details");
    this.#solid(undefined, "still", body); this.#solid(undefined, "low", low);
    // Vanes behind the fan carry the core.
    const vane = blade({ sections: 1, chord: [20, 20], angle: [0.2, 0.05], camber: 0.05, thick: [0.05, 0.05] });
    this.#blades(undefined, "still", vane, around(26, [164, 60, 109, 1], true));

    const fan = new Solid(), wide = blade({ sections: 12, chord: [23, 44], angle: [0.35, 1.08], camber: 0.045, thick: [0.055, 0.018] });
    fan.turn([[92, 0], [92, 22], [118, 22], [118, 0]]);
    this.#solid("Fan", "low", fan);
    this.#blades("Fan", "low", wide, around(22, [105, 21, 104, 1]), "edges");

    for (const [name, [rows, count, length, angle, shaft]] of Object.entries(ROWS)) {
      const [[x0, hub0], [, tip0], [x1, tip1], [, hub1]] = PARTS[name], drum = new Solid(), places = [], pitch = (x1 - x0) / rows;
      drum.turn([[x0, 6], [x0, hub0], [x1, hub1], [x1, 6]]);
      for (let i = 0; i < rows; i++) {
        const x = x0 + pitch * (i + 0.5), k = (i + 0.5) / rows, hub = between(hub0, hub1, k);
        for (const side of [-0.5, 0.5]) drum.ring([x + side * length, hub + 0.1], {}, "details");
        for (let j = 0; j < count; j++) places.push([x, hub, between(tip0, tip1, k), length, ((j + (i % 2) / 2) * TURN) / count]);
      }
      this.#solid(name, shaft, drum);
      this.#blades(name, shaft, blade({ sections: 3, chord: [1, 1.1], angle: [angle * 0.7, angle * 1.2], camber: 0.08 * Math.sign(angle), thick: [0.07, 0.04] }), places, "details");
    }

    const shaft = new Solid(), [[a, bore], [, r], [b]] = PARTS["Core shaft"];
    shaft.turn([[a, bore], [a, r], [b, r], [b, bore]]);
    this.#solid("Core shaft", "high", shaft);

    // The combustor is open towards the turbine.
    const [front, top, rise, fall, back, base] = PARTS["Combustor"], combustor = new Solid();
    combustor.shell([base, front, top, rise, fall, back], [[414, 27], [345, 27], [345, 40.5], [359, 49], [401, 49], [411, 40]]);
    this.#solid("Combustor", "still", combustor);
    const nozzle = new CylinderGeometry(0.5, 0.5, 1, 12).rotateZ(Math.PI / 2).scale(1, 1, 0.4);
    nozzle.setAttribute("color", new BufferAttribute(new Float32Array(nozzle.attributes.position.count * 3).fill(1), 3));
    this.#blades(undefined, "still", { geometry: nozzle, rim: [] }, around(18, [343, 31.5, 36.5, 13], true));
  }

  #material(name = "body") {
    return this.#materials[name] ??= {
      faces: new MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 }),
      ...Object.fromEntries(Object.keys(LINES).map((kind) => [kind, new LineBasicMaterial({ transparent: true })])),
    };
  }

  #solid(name, shaft, solid) {
    const material = this.#material(name), mesh = new Mesh(solid.geometry(), material.faces), group = this.shafts[shaft];
    this.#place(mesh, name, group);
    for (const kind of ["edges", "details"]) if (solid[kind].length) group.add(new LineSegments(attributes({ position: solid[kind] }), material[kind]));
    // The outline of a round body changes with the point of view.
    const lines = new LineSegments(attributes({ position: new Float32Array(solid.profiles.length * 12) }), material.edges);
    lines.geometry.attributes.position.setUsage(DynamicDrawUsage);
    lines.frustumCulled = false;
    this.shafts.still.add(lines);
    this.#profiles.push({ lines, profiles: solid.profiles });
  }

  /** Blades in the places [along the axis, root, tip, size, angle], and the lines of their rims. */
  #blades(name, shaft, { geometry, rim }, places, kind = "details") {
    const material = this.#material(name), mesh = new InstancedMesh(geometry, material.faces, places.length), position = [], point = new Vector3();
    const matrix = new Matrix4(), rise = new Matrix4();
    places.forEach(([x, root, tip, size, angle], i) => {
      matrix.makeRotationX(angle).multiply(rise.makeTranslation((x - MIDDLE) * SCALE, root * SCALE, 0)).multiply(rise.makeScale(size * SCALE, (tip - root) * SCALE, size * SCALE));
      mesh.setMatrixAt(i, matrix);
      for (const p of rim) position.push(...point.set(...p).applyMatrix4(matrix).toArray());
    });
    this.#place(mesh, name, this.shafts[shaft]);
    this.shafts[shaft].add(new LineSegments(attributes({ position }), material[kind]));
  }

  #place(mesh, name, group) {
    mesh.name = name ?? "body";
    mesh.castShadow = mesh.receiveShadow = true;
    group.add(mesh);
  }

  /** shares: part name to share between 0 and 1; intensity fades everything while the engine is healthy. */
  set(shares, intensity) {
    let list = "";
    for (const [name, label] of Object.entries(this.#labels)) {
      const share = Math.max(0, shares[name] || 0), text = percent(100 * share);
      label.k = Math.min(1, share * 2.2) * intensity;
      if (text !== label.share) label.value.textContent = label.share = text;
      list += `${list && ", "}${t(name)} ${text}`;
    }
    this.host.setAttribute("aria-label", `${t("Cutaway of a turbofan engine with its parts tinted by their share of the anomaly. The arrow keys turn it.")} ${list}.`);
    this.paint(); this.render();
  }

  /** The shafts turn while the replay plays, and slow down when it stops. The high-pressure one is faster. */
  spin(active) {
    this.#target = active ? 1 : 0;
    this.animate((seconds) => {
      this.#speed += (this.#target - this.#speed) * Math.min(1, seconds * 5);
      if (!this.#target && this.#speed < 0.02) return this.animate();
      for (const name in SPEED) this.shafts[name].rotation.x += SPEED[name] * this.#speed * seconds;
      this.renderer.shadowMap.needsUpdate = true;
    });
  }

  mark(name) { super.mark(name in PARTS ? name : undefined); }

  paint() {
    const solid = colour("var(--solid)"), hot = colour("var(--s2)"), surface = colour("var(--surface)"), ink = colour("var(--ink)");
    for (const name in this.#materials) {
      const material = this.#materials[name], quiet = this.marked && name !== this.marked;
      mix(material.faces.color, solid, hot, this.#labels[name]?.k ?? 0);
      if (quiet) mix(material.faces.color, material.faces.color, surface, 0.6);
      // The parts are inside: their colour has to be read in the shade, without turning white in the light.
      if (name !== "body") { material.faces.emissive.copy(material.faces.color).multiplyScalar(0.28); material.faces.color.multiplyScalar(0.74); }
      for (const kind in LINES) {
        material[kind].color.copy(ink);
        material[kind].opacity = LINES[kind] * (quiet ? 0.3 : 1);
      }
    }
    for (const name in this.#labels) this.#labels[name].group.classList.toggle("on", name === this.marked);
  }

  height(width) { return Math.min(330, width * 0.66); }

  /** From any side, the engine is centred at the distance that fits it under the labels. */
  aim(width, height) {
    const { camera, angle, hull } = this, view = this.#view;
    if (view.width === width && view.height === height && view.angle === angle) return;
    Object.assign(view, { width, height, angle });
    const back = this.back(), right = new Vector3(Math.cos(angle), 0, -Math.sin(angle)), up = new Vector3().crossVectors(back, right), center = new Vector3();
    const head = width < NARROW ? 40 : 28, tan = Math.tan((camera.fov * Math.PI) / 360);
    const room = { x: tan * camera.aspect * (1 - 6 / width), y: tan * (1 - (head + 10) / height) };
    let distance = 400;
    for (let pass = 0; pass < 5; pass++) {
      let left = Infinity, low = Infinity, most = -Infinity, high = -Infinity;
      for (const point of hull) {
        const depth = distance - point.dot(back), x = (point.dot(right) - center.dot(right)) / depth, y = (point.dot(up) - center.dot(up)) / depth;
        left = Math.min(left, x); most = Math.max(most, x); low = Math.min(low, y); high = Math.max(high, y);
      }
      center.addScaledVector(right, ((left + most) / 2) * distance).addScaledVector(up, ((low + high) / 2) * distance);
      distance *= Math.max((most - left) / 2 / room.x, (high - low) / 2 / room.y);
    }
    center.addScaledVector(up, ((head - 2) / height) * tan * distance);
    camera.position.copy(center).addScaledVector(back, distance);
    camera.lookAt(center);
    this.#outline(camera.position);
  }

  /** Lines where the round bodies turn away from the camera. */
  #outline({ x, y, z }) {
    const across = Math.hypot(y, z), middle = Math.atan2(z, y);
    for (const { lines, profiles } of this.#profiles) {
      const position = lines.geometry.attributes.position, { array } = position;
      let n = 0;
      const put = ([along, r], angle) => { array[n++] = (along - MIDDLE) * SCALE; array[n++] = r * SCALE * Math.cos(angle); array[n++] = r * SCALE * Math.sin(angle); };
      for (const [a, na, b, nb, from, to] of profiles) {
        const ka = this.#facing(a, na, x, across), kb = this.#facing(b, nb, x, across);
        if (!(Math.abs(ka) <= 1 && Math.abs(kb) <= 1)) continue;
        for (const side of [-1, 1]) {
          const u = middle + side * Math.acos(ka), v = middle + side * Math.acos(kb), turn = Math.floor((u - from) / TURN) * TURN;
          if (u - turn > to || v - turn > to || v - turn < from) continue;
          put(a, u); put(b, v);
        }
      }
      lines.geometry.setDrawRange(0, n / 3);
      position.needsUpdate = true;
    }
  }

  /** Cosine of the angle around the axis, from the camera, where a normal is square to the line of sight. */
  #facing([along, r], [nx, nr], x, across) {
    return (nx * ((along - MIDDLE) * SCALE - x) + nr * r * SCALE) / (nr * across);
  }

  /** Each label as near as possible to its point without overlaps: the ones that collide move together. */
  #spread(items, width, gap) {
    const groups = [];
    let used = 0;
    for (const item of items) {
      item.used = used;
      groups.push({ items: [item], shift: item.x - item.length / 2 - used });
      used += item.length + gap;
      while (groups.length > 1 && groups.at(-2).shift > groups.at(-1).shift) {
        const last = groups.pop(), group = groups.at(-1), count = group.items.length;
        group.shift = (group.shift * count + last.shift * last.items.length) / (count + last.items.length);
        group.items.push(...last.items);
      }
    }
    for (const { items: together, shift } of groups) for (const item of together) item.left = item.used + Math.max(0, Math.min(width - used + gap, shift));
  }

  /** One row of labels above the engine, in the order in which the parts are seen. */
  label(width, height) {
    const layout = `${width} ${height} ${this.angle} ${current()}`;
    if (layout === this.#layout) return;
    this.#layout = layout;
    const narrow = width < NARROW, most = narrow ? 6 : 10;
    const items = Object.entries(this.#labels).map(([name, label]) => {
      const title = LABELS[name][1], point = this.project(at(ANCHORS[name], ANCHORS[name][2]));
      label.title.textContent = t(narrow ? SHORT[title] ?? title : title) + (narrow ? "" : "\u00a0");
      // Room for three digits: other parts can lower the total, and then a share goes over 100%.
      label.value.textContent = percent(188);
      const length = narrow ? Math.max(label.title.getComputedTextLength(), label.value.getComputedTextLength()) : label.text.getComputedTextLength();
      label.value.textContent = label.share;
      return { ...label, ...point, length };
    }).sort((a, b) => a.x - b.x);
    const free = width - items.reduce((sum, { length }) => sum + length, 0);
    this.#spread(items, width, Math.min(most, free / (items.length - 1)));
    for (const { left, length, x, y, path, dot, text, title, value } of items) {
      const middle = left + length / 2, top = narrow ? 34 : 20;
      if (narrow) {
        title.setAttribute("x", middle); title.setAttribute("y", 28); value.setAttribute("x", middle); value.setAttribute("y", 12);
      } else { title.setAttribute("x", left); title.setAttribute("y", 13); value.removeAttribute("x"); value.removeAttribute("y"); }
      text.setAttribute("text-anchor", narrow ? "middle" : "start");
      path.setAttribute("d", `M${middle},${top}V${top + 6}L${x},${y}`);
      dot.setAttribute("cx", x); dot.setAttribute("cy", y);
    }
  }
}

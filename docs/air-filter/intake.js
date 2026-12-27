// Flat drawing of the intake, for browsers without WebGL: particles cross the filter, the flow sensor and the throttle.
import { onLanguage, t } from "../assets/language.js";
import { mulberry } from "./twin.js";

export class Intake {
  constructor(host) {
    this.host = host;
    this.canvas = document.createElement("canvas");
    this.context = this.canvas.getContext("2d");
    host.replaceChildren(this.canvas);
    const random = mulberry(7);
    this.particles = Array.from({ length: 190 }, () => ({ at: random(), lane: random() * 2 - 1, pace: 0.7 + random() * 0.6 }));
    this.dust = Array.from({ length: 260 }, () => [random(), random(), random()]);
    this.state = { measured: 10, expected: 10, clogging: 0, throttle: 0.3 };
    this.still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    this.resize();
    addEventListener("resize", () => { this.resize(); this.draw(0); });
    this.visible = true;
    new IntersectionObserver(([entry]) => { this.visible = entry.isIntersecting; }).observe(host);
    let last = performance.now();
    const loop = (now) => {
      if (this.visible) this.draw(Math.min(0.05, (now - last) / 1000));
      last = now;
      requestAnimationFrame(loop);
    };
    if (!this.still) requestAnimationFrame(loop);
    addEventListener("theme", () => this.draw(0));
    onLanguage(() => this.draw(0));
  }

  resize() {
    const ratio = devicePixelRatio || 1;
    this.width = this.host.clientWidth;
    this.height = this.host.clientHeight;
    this.canvas.width = this.width * ratio;
    this.canvas.height = this.height * ratio;
    this.canvas.style.height = `${this.height}px`;
    this.context.setTransform(ratio, 0, 0, ratio, 0, 0);
  }

  set(state) {
    this.state = state;
    if (this.still) this.draw(0);
  }

  /** Half height of the duct along its length, with x between 0 and 1. */
  half(x) {
    const wide = this.height * 0.33, narrow = this.height * 0.15;
    const ease = (a, b) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
    return narrow + (wide - narrow) * (ease(0.06, 0.18) - ease(0.36, 0.5)) + (wide * 0.8 - narrow) * ease(0.82, 0.92);
  }

  draw(elapsed) {
    const { context: c, width: w, height: h, state } = this;
    const css = getComputedStyle(document.documentElement);
    const colour = (name) => css.getPropertyValue(name).trim();
    const middle = h * 0.46;
    c.clearRect(0, 0, w, h);

    c.beginPath();
    for (let i = 0; i <= 100; i++) c.lineTo((i / 100) * w, middle - this.half(i / 100));
    for (let i = 100; i >= 0; i--) c.lineTo((i / 100) * w, middle + this.half(i / 100));
    c.closePath();
    c.fillStyle = colour("--sunken");
    c.fill();

    const speed = 0.05 + 0.012 * state.measured;
    const pass = 1 - state.clogging;
    c.fillStyle = colour("--s1");
    this.particles.forEach((p, i) => {
      p.at += elapsed * speed * p.pace * (this.half(0) / this.half(p.at)) ** 0.6;
      if (p.at > 1) p.at -= 1;
      // Behind the filter, only the share of the air that crosses it is drawn.
      if (p.at > 0.3 && (i % 100) / 100 >= pass) return;
      c.globalAlpha = p.at > 0.3 ? 0.9 : 0.55;
      c.beginPath();
      c.arc(p.at * w, middle + p.lane * (this.half(p.at) - 7), 2.1, 0, 7);
      c.fill();
    });
    c.globalAlpha = 1;

    // Pleated filter with the dust it has collected.
    const left = 0.25 * w, right = 0.3 * w, size = this.half(0.27);
    c.strokeStyle = colour("--ink");
    c.lineWidth = 2;
    c.beginPath();
    for (let i = 0; i <= 14; i++) c.lineTo(i % 2 ? right : left, middle - size + (i / 14) * 2 * size);
    c.stroke();
    c.fillStyle = colour("--s2");
    const grains = Math.round(this.dust.length * Math.min(1, state.clogging / 0.5));
    for (let i = 0; i < grains; i++) {
      const [a, b, r] = this.dust[i];
      c.beginPath();
      c.arc(left - 8 + a * (right - left + 8), middle - size + b * 2 * size, 1 + r * 1.8, 0, 7);
      c.fill();
    }

    // Flow sensor: a hot wire in the duct.
    c.strokeStyle = colour("--s3");
    c.lineWidth = 4;
    const sensor = 0.58 * w, half = this.half(0.58);
    c.beginPath(); c.moveTo(sensor, middle - half - 12); c.lineTo(sensor, middle + half * 0.35); c.stroke();

    // Throttle plate, more open with a higher manifold pressure.
    const angle = Math.PI / 2 - state.throttle * 1.35, at = 0.74 * w, radius = this.half(0.74) - 2;
    c.strokeStyle = colour("--ink");
    c.lineWidth = 3;
    c.beginPath();
    c.moveTo(at - Math.cos(angle) * radius, middle - Math.sin(angle) * radius);
    c.lineTo(at + Math.cos(angle) * radius, middle + Math.sin(angle) * radius);
    c.stroke();

    c.strokeStyle = colour("--muted");
    c.lineWidth = 1.5;
    for (const side of [-1, 1]) {
      c.beginPath();
      for (let i = 0; i <= 100; i++) c.lineTo((i / 100) * w, middle + side * this.half(i / 100));
      c.stroke();
    }

    c.fillStyle = colour("--ink-2");
    c.font = "12.5px system-ui, sans-serif";
    c.textAlign = "center";
    const small = w < 520;
    (small ? [[0.275, "Filter"], [0.55, "Sensor"], [0.74, "Throttle"], [0.93, "Engine"]] : [[0.275, "Filter"], [0.58, "Flow sensor"], [0.74, "Throttle"], [0.92, "To the engine"]])
      .forEach(([x, label]) => c.fillText(t(label), x * w, h - 12));
  }
}

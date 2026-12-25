// Evaluates the fitted mixture of Gaussian processes in the browser.
export class AirFlowTwin {
  constructor(model) {
    this.model = model;
    this.size = model.inputs.length;
  }

  gate(speed, load) {
    const { coef, intercept } = this.model.gate;
    const scores = coef.map((c, k) => c[0] * speed + c[1] * load + intercept[k]);
    const top = Math.max(...scores);
    const powers = scores.map((s) => Math.exp(s - top));
    const total = powers.reduce((a, b) => a + b, 0);
    return powers.map((p) => p / total);
  }

  expert(k, z) {
    const { x, alpha, amplitude, noise, lengthScales, precision } = this.model.experts[k];
    const n = alpha.length, d = this.size, row = new Float64Array(n);
    let mean = 0;
    for (let i = 0; i < n; i++) {
      let distance = 0;
      for (let j = 0; j < d; j++) distance += ((z[j] - x[i * d + j]) / lengthScales[j]) ** 2;
      row[i] = amplitude * Math.exp(-0.5 * distance);
      mean += row[i] * alpha[i];
    }
    let explained = 0;
    for (let i = 0; i < n; i++) {
      let partial = 0;
      for (let j = 0; j < n; j++) partial += precision[i * n + j] * row[j];
      explained += row[i] * partial;
    }
    return { mean, variance: Math.max(amplitude + noise - explained, 1e-12) };
  }

  /** Expected clean-filter flow for { rpm, load, map, iat, speed }. */
  predict(point) {
    const m = this.model;
    const z = m.inputs.map((name, j) => (point[name] - m.xMean[j]) / m.xScale[j]);
    const weights = this.gate(point.speed, point.load);
    const experts = weights.map((_, k) => this.expert(k, z));
    const means = experts.map((e) => e.mean * m.yScale + m.yMean);
    const mean = means.reduce((sum, v, k) => sum + weights[k] * v, 0);
    const second = means.reduce((sum, v, k) => sum + weights[k] * (experts[k].variance * m.yScale ** 2 + v * v), 0);
    return { mean, sigma: Math.sqrt(Math.max(second - mean * mean, 0)), means, weights };
  }
}

export const mulberry = (seed) => () => {
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

export function gaussianNoise(count, seed = 42) {
  const random = mulberry(seed);
  return Array.from({ length: count }, () => Math.sqrt(-2 * Math.log(1 - random())) * Math.cos(2 * Math.PI * random()));
}

/** Clogging index over a causal window and the first alarm held for one minute. */
export function clogging({ t, measured, expected, windowS, level, start, holdS = 60 }) {
  const index = [];
  let from = 0, sumMeasured = 0, sumExpected = 0, since = null, alarm = null;
  for (let j = 0; j < t.length; j++) {
    sumMeasured += measured[j]; sumExpected += expected[j];
    while (t[from] <= t[j] - windowS) { sumMeasured -= measured[from]; sumExpected -= expected[from]; from++; }
    const value = j - from + 1 < 10 ? null : 1 - sumMeasured / sumExpected;
    index.push(value);
    if (t[j] < start || value === null || value <= level) { since = null; continue; }
    since ??= t[j];
    if (alarm === null && t[j] - since >= holdS) alarm = t[j];
  }
  return { index, alarm };
}

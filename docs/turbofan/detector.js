// PCA with Hotelling's T² on raw sensor readings, and the rule that turns scores into an alarm.
export class Detector {
  constructor(model) {
    this.model = model;
    this.count = model.sensors.length;
  }

  /** Contribution of each sensor to T². They add up to the score of the cycle. */
  contributions(readings) {
    const { mean, scale, centre, components, variance } = this.model;
    const x = readings.map((v, j) => (v - mean[j]) / scale[j] - centre[j]);
    const weights = components.map((axis, k) => axis.reduce((sum, a, j) => sum + a * x[j], 0) / variance[k]);
    return x.map((v, j) => v * weights.reduce((sum, w, k) => sum + w * components[k][j], 0));
  }

  score(engine) {
    const parts = [];
    for (let i = 0; i < engine.life; i++) {
      parts.push(this.contributions(engine.values.slice(i * this.count, (i + 1) * this.count)));
    }
    return { parts, t2: parts.map((p) => p.reduce((a, b) => a + b, 0)) };
  }
}

export function movingAverage(values, width) {
  let sum = 0;
  return values.map((v, i) => {
    sum += v - (i >= width ? values[i - width] : 0);
    return sum / Math.min(i + 1, width);
  });
}

/** Cycle in which the first long enough run above the threshold starts, and when it is confirmed. */
export function detect(smooth, threshold, persistence) {
  let run = 0;
  for (let i = 0; i < smooth.length; i++) {
    run = smooth[i] > threshold ? run + 1 : 0;
    if (run === persistence) return { onset: i - persistence + 2, confirmed: i + 1 };
  }
  return null;
}

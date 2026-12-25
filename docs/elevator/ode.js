// Integrates a discovered polynomial system dx/dt = C · Θ(x) with a fourth-order Runge-Kutta method.
export function derivative({ coefficients, powers }, [h, v]) {
  const terms = powers.map(([a, b]) => h ** a * v ** b);
  return coefficients.map((row) => row.reduce((sum, c, i) => sum + c * terms[i], 0));
}

/** States at every multiple of `every` seconds, or fewer if a value goes beyond `limit`. */
export function integrate(model, initial, start, end, every = 0.25, limit = 100) {
  const step = 0.01, inner = Math.round(every / step), path = [initial];
  let x = initial;
  const move = (k, s) => [x[0] + s * k[0], x[1] + s * k[1]];
  for (let i = 1; i <= Math.round((end - start) / every); i++) {
    for (let j = 0; j < inner; j++) {
      const a = derivative(model, x), b = derivative(model, move(a, step / 2));
      const c = derivative(model, move(b, step / 2)), d = derivative(model, move(c, step));
      x = x.map((value, k) => value + (step / 6) * (a[k] + 2 * b[k] + 2 * c[k] + d[k]));
    }
    if (!x.every((value) => Math.abs(value) <= limit)) break;
    path.push(x);
  }
  return path;
}

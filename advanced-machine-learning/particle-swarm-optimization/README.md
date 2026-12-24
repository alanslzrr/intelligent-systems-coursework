# Particle Swarm Optimization — Topology Comparison

Empirical comparison of three PSO topologies on two benchmark functions.

## Topologies

| Variant | Social influence |
| ------- | ---------------- |
| **GBest** | Global best — all particles share a single attractor |
| **Von Neumann** | Fixed 2D grid with toroidal wrap; each particle sees only its 4 axis-aligned neighbors |
| **Dynamic Ring** | Neighborhood size grows linearly from 2 → N over iterations, scheduling exploration → exploitation |

## Benchmarks

- **Rastrigin** — multimodal, tests resistance to premature convergence
- **Rosenbrock** — unimodal narrow valley, tests precision of convergence

## Results summary

On Rastrigin, GBest converges prematurely more often; Von Neumann and Dynamic Ring preserve diversity and improve mean fitness. On Rosenbrock, all three reach the global optimum — topology has negligible impact on unimodal landscapes.

## Run

```bash
pip install -r requirements.txt   # numpy, matplotlib
python pso_comparsion.py
```

20 independent runs · 30 particles · 200 iterations · w=0.7, c₁=c₂=1.5

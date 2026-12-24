# Particle Swarm Optimisation: Comparison of Topologies

Comparison of three neighbourhood topologies of particle swarm optimisation (PSO) on two benchmark functions, written in Python and NumPy. On Rastrigin the swarm with a global best reaches the minimum in 145 of 200 runs, compared with 193 for the Von Neumann grid and 187 for the dynamic ring. On Rosenbrock the three topologies reach the minimum in every run.

![Two logarithmic charts of the best value per iteration: on both functions the global-best swarm descends fastest, followed by the dynamic ring and the Von Neumann grid](../evaluation/figures/pso_topologies.png)

*Median of the best value found in 200 runs. Values below 1e-16 are drawn at 1e-16.*

## Results

| Topology | Rastrigin: runs at the minimum | Rastrigin: mean final value | Rosenbrock: runs at the minimum |
| --- | ---: | ---: | ---: |
| Global best | 145 of 200 (72.5%) | 0.304 | 200 of 200 |
| Von Neumann | **193 of 200 (96.5%)** | **0.035** | 200 of 200 |
| Dynamic ring | 187 of 200 (93.5%) | 0.060 | 200 of 200 |

The minimum of both functions is 0, and a run counts when its final value is below 1e-6. The global-best swarm descends faster but is trapped more often in the local minima of Rastrigin. Source: [`evaluation/results.json`](../evaluation/results.json).

## Method

| Topology | Social influence |
| --- | --- |
| Global best | Every particle follows the best position of the whole swarm |
| Von Neumann | Two-dimensional toroidal grid; each particle follows the best of its four neighbours |
| Dynamic ring | Ring whose neighbourhood grows linearly from two particles to the whole swarm |

All versions use 30 particles, 200 iterations, an inertia weight of 0.7 and acceleration coefficients of 1.5. Rastrigin has many local minima; Rosenbrock has a narrow curved valley. Both are evaluated in two dimensions.

## Getting started

```bash
cd advanced-machine-learning
pip install -r requirements.txt
python particle-swarm-optimization/pso_comparison.py                  # 20 runs per topology, no fixed seed
python evaluation/evaluate_optimisers.py particle-swarm-optimization  # 200 seeded runs per topology
```

## Limitations

- Two dimensions make both functions easy; the ranking may differ in higher dimensions.
- The parameters are the same for all topologies and were not tuned.

## Context and authorship

Practice of the Advanced Machine Learning course, Universidad Intercontinental de la Empresa (UIE), 2025-2026. Author: Alan Salazar.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository.

# 0/1 Knapsack with Binary Particle Swarm Optimisation

Binary particle swarm optimisation (PSO) for a knapsack problem of 15 items and a capacity of 30 kg, written in Python and NumPy. In 100 seeded runs the swarm finds the optimal value of 278 in 95 cases; the optimum was verified with dynamic programming.

![Line chart of the best value per iteration: the median of 100 runs reaches the optimum of 278 at iteration 42 and the 10th percentile at iteration 80](../evaluation/figures/knapsack_convergence.png)

*Best feasible value per iteration: median and 10th to 90th percentile of 100 runs.*

## Results

| Measure | Value |
| --- | ---: |
| Exact optimum, dynamic programming | **278** |
| Runs that reach the optimum | 95 of 100 |
| Mean and standard deviation | 277.6 ± 1.7 |
| Worst run | 270 |

Source: [`evaluation/results.json`](../evaluation/results.json).

## Method

- **Encoding.** Each particle is a vector of 15 bits that indicates which items are selected.
- **Update.** The velocity follows the standard PSO equation (inertia 0.7, coefficients 1.5). A sigmoid converts it into the probability of selecting each item.
- **Constraint.** A selection over the capacity receives a penalty of 1,000 per excess kilogram.
- **Diversity.** The script also reports the diversity of the swarm at the start and at the end.

The swarm has 30 particles and runs for 100 iterations.

## Getting started

```bash
cd advanced-machine-learning
pip install -r requirements.txt
python pso-combinatorial-optimization/individual_assignment/binary_knapsack_pso.py
python evaluation/evaluate_optimisers.py pso-combinatorial-optimization
```

The script fixes the seed of the items but not the seed of NumPy, so the swarm changes in each execution.

## Limitations

- A problem of 15 items has 32,768 selections and can be solved by enumeration. It serves to verify the algorithm, not to show an advantage over exact methods.

## Context and authorship

Individual assignment of the Advanced Machine Learning course, Universidad Intercontinental de la Empresa (UIE), 2025-2026.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository.

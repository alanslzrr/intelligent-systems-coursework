# Travelling Salesman Problem with a Genetic Algorithm

Genetic algorithm in Python for a travelling salesman problem of 20 cities in the plane, with permutation encoding and order crossover. In 30 seeded runs the mean tour length is 950.2, which is 9.1% above the exact optimum of 871.1, and three runs reach the optimum.

![Two maps of the 20 cities: the median tour of the genetic algorithm, 949.7 long with a detour in the centre, and the optimal tour, 871.1 long](../evaluation/figures/ga_tsp_tours.png)

*Tour of the median run and optimal tour.*

## Results

| Measure, 30 runs | Tour length |
| --- | ---: |
| Exact optimum, Held-Karp | **871.1** |
| Best run | 871.1 (3 of 30 runs) |
| Mean and standard deviation | 950.2 ± 56.7 |
| Worst run | 1,093.3 |

Source: [`evaluation/results.json`](../evaluation/results.json).

## Method

| Element | Choice |
| --- | --- |
| Encoding | Permutation of the 20 cities |
| Fitness | Length of the closed tour, minimised |
| Selection | Tournament of three individuals |
| Crossover | Order crossover, probability 0.9 |
| Mutation | Swap of two cities, probability 0.02 per route |
| Replacement | Generational, with one elite individual |
| Population and generations | 100 and 500 |

## Getting started

```bash
cd advanced-machine-learning
pip install -r requirements.txt
python ga-traveling-salesman/ga_tsp.py                          # one run, opens a plot of the tour
python evaluation/evaluate_optimisers.py ga-traveling-salesman  # 30 seeded runs
```

`ga_tsp.py` does not fix the random seed, so its result changes in each execution.

## Limitations

- The variation between runs is wide, which indicates premature convergence with this population and mutation rate.
- The parameters were not tuned, and the algorithm includes no local search.

## Context and authorship

Practice of the Advanced Machine Learning course, Universidad Intercontinental de la Empresa (UIE), 2025-2026. Author: Alan Salazar. The script completes a template supplied by the course: the operators marked as tasks in the code are the solution.

## Licence

The solution is distributed under the [MIT License](../../LICENSE) of the repository. The licence does not cover the template supplied by the course.

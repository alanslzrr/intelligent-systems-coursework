# Travelling Salesman Problem with Ant Colony Optimisation

Ant colony optimisation written in Python and NumPy and applied to two instances of the travelling salesman problem: SP11, with 11 cities, and SGB128, with 128 cities. The colony finds a tour of length 136 on SP11, 2.3% above the optimum of 133. On SGB128 it finds a tour of 21,752, which is 13.0% shorter than the best nearest neighbour tour and 3.0% longer than nearest neighbour with 2-opt.

![Line chart of the best SGB128 tour found by the ant colony, which reaches 21,752 at iteration 101, below nearest neighbour at 24,993 and above nearest neighbour with 2-opt at 21,111](../evaluation/figures/aco_sgb128_convergence.png)

*Best tour length per iteration on SGB128 with the seed of the script (42).*

## Results

| Method | SP11 | SGB128 |
| --- | ---: | ---: |
| Exact optimum, Held-Karp | **133** | Not computed |
| Nearest neighbour with 2-opt, best of 128 starts | | **21,111** |
| Ant colony, seed 42 | 136 | 21,752 |
| Ant colony, mean of other seeds | 136.55 (20 seeds) | 21,924 (5 seeds) |
| Nearest neighbour, best of 128 starts | | 24,993 |

With seed 42 the best tour appears at iteration 95 of 300 on SP11 and at iteration 101 of 500 on SGB128. None of the 20 additional runs on SP11 reaches the optimum. Source: [`evaluation/results.json`](../evaluation/results.json).

## Method

Each ant starts in a random city and chooses the next one with a probability proportional to `pheromone^alpha * (1 / distance)^beta`. After every iteration the pheromone evaporates at rate `rho`, and each ant deposits an amount inversely proportional to the length of its tour.

| Parameter | SP11 | SGB128 |
| --- | ---: | ---: |
| Ants | 20 | 50 |
| Iterations | 300 | 500 |
| Pheromone weight, alpha | 1 | 1 |
| Distance weight, beta | 2 | 3 |
| Evaporation rate, rho | 0.5 | 0.3 |
| Deposit constant, Q | 100 | 100 |

## Repository structure

| File | Content |
| --- | --- |
| `aco_tsp.py` | Algorithm and execution on both instances |
| `sp11_dist.txt`, `sgb128_dist.txt` | Symmetric distance matrices |

## Getting started

```bash
cd advanced-machine-learning
pip install -r requirements.txt
python evaluation/evaluate_optimisers.py tsp-ant-colony   # comparison with the references

cd tsp-ant-colony
python aco_tsp.py
```

`aco_tsp.py` reads the matrices from the current folder, fixes the seed and takes about 30 seconds.

## Limitations

- The colony has no local search and no elitist deposit. The comparison with 2-opt shows that the tours can still be shortened by simple edge exchanges.
- The exact optimum of SGB128 was not computed; 21,111 is the best tour found by a heuristic, not a lower bound.
- The parameters were set by hand and no search over them is stored.

## Context and authorship

Laboratory practice of the Advanced Machine Learning course, Universidad Intercontinental de la Empresa (UIE), 2025-2026. Author: Alan Salazar. The distance matrices come from [John Burkardt's collection](https://people.math.sc.edu/Burkardt/datasets/cities/cities.html): SP11 from Spaeth (1985), and SGB128, with road distances between 128 North American cities, from the Stanford GraphBase. The collection is distributed under the GNU LGPL.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository. The distance matrices keep their own terms.

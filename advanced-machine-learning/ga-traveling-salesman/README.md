# Genetic Algorithm — Traveling Salesman Problem

Genetic algorithm applied to the classic combinatorial optimization problem of finding the shortest Hamiltonian cycle over a set of cities.

## Implementation (`ga_tsp.py`)

- **Encoding:** permutation representation (each chromosome is a city ordering)
- **Selection:** tournament selection
- **Crossover:** order crossover (OX) to preserve valid permutations
- **Mutation:** swap mutation

## Run

```bash
python ga_tsp.py
```

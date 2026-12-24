# Evaluation of the Optimisation Practices

`evaluate_optimisers.py` imports the scripts of five practices without modification, repeats each search with fixed random seeds and compares the results with an exact or classical solution. The numerical results are in `results.json`.

| Practice | Repetitions | Result | Reference |
| --- | ---: | --- | --- |
| Ant colony, SP11 | 20 | Mean 136.55, best 136, optimum never reached | 133, Held-Karp |
| Ant colony, SGB128 | 5 | Mean 21,924, best 21,815; 21,752 with the seed of the script | 21,111, nearest neighbour with 2-opt from 128 starts |
| Genetic algorithm, 20 cities | 30 | Mean 950.2, optimum in 3 runs | 871.1, Held-Karp |
| PSO, Rastrigin | 200 per topology | Minimum reached in 145 (global best), 193 (Von Neumann) and 187 (dynamic ring) runs | 0, known minimum |
| PSO, Rosenbrock | 200 per topology | Minimum reached in all runs | 0, known minimum |
| Binary PSO, 15-item knapsack | 100 | Optimum in 95 runs, mean value 277.6 | 278, dynamic programming |
| Hill climbing, perceptron | 100 | Perfect training score in 69 runs | 1.0, maximum |
| Steepest ascent, perceptron | 100 | Perfect training score in 55 runs | 1.0, maximum |

A PSO run counts as reaching the minimum when its final value is below 1e-6.

```bash
cd advanced-machine-learning
pip install -r requirements.txt
python evaluation/evaluate_optimisers.py                         # all practices, about four minutes
python evaluation/evaluate_optimisers.py ga-traveling-salesman   # one practice
python evaluation/plot_fashion_metrics.py                        # training curves of cnn-fashion-mnist
```

The scripts write their figures to `figures/`.

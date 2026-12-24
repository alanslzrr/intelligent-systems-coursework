# Advanced Machine Learning

Practices of the Advanced Machine Learning course: supervised classification, a convolutional network with ONNX export, metaheuristic optimisation, reinforcement learning and recurrent networks. Each practice states its results next to a baseline or an exact solution when one exists. The metaheuristics are written in Python and NumPy without optimisation libraries. The remaining practices use PyTorch, ONNX Runtime, scikit-learn, Keras, Gymnasium and Stable-Baselines3.

![Line chart of the best SGB128 tour found by the ant colony, which reaches 21,752 at iteration 101, below nearest neighbour at 24,993 and above nearest neighbour with 2-opt at 21,111](evaluation/figures/aco_sgb128_convergence.png)

*Ant colony on the 128-city SGB128 instance compared with two classical heuristics. Source: `evaluation/evaluate_optimisers.py`.*

## Practices and results

| Practice | Problem | Method | Main result | Baseline or optimum |
| --- | --- | --- | --- | --- |
| [cnn-fashion-mnist](cnn-fashion-mnist/) | Classification of 10 garment classes | CNN in PyTorch, ONNX export | Test accuracy 0.9255 | 0.100, chance |
| [classical-classification](classical-classification/) | Iris and WDBC | Six scikit-learn model families | SVM (RBF): test macro F1 0.967 on Iris, test F1 0.976 on WDBC | Majority-class accuracy 0.333 and 0.632 |
| [evolutionary-algorithms-ppo](evolutionary-algorithms-ppo/) | Perceptron weights on WDBC | Genetic algorithm | Test accuracy 0.965 | 0.977, perceptron learning rule |
| [evolutionary-algorithms-ppo/ppo-cartpole](evolutionary-algorithms-ppo/ppo-cartpole/) | CartPole-v1 | PPO from Stable-Baselines3 | Mean training return 500 | 500, maximum return |
| [tsp-ant-colony](tsp-ant-colony/) | Travelling salesman, 11 and 128 cities | Ant colony optimisation | 136 on SP11; 21,752 on SGB128 | 133, exact optimum; 21,111, nearest neighbour with 2-opt |
| [ga-traveling-salesman](ga-traveling-salesman/) | Travelling salesman, 20 cities | Genetic algorithm | Mean length 950.2 in 30 runs | 871.1, exact optimum |
| [particle-swarm-optimization](particle-swarm-optimization/) | Rastrigin and Rosenbrock, 2-D | PSO with three topologies | Von Neumann topology reaches the Rastrigin minimum in 193 of 200 runs | 145 of 200, global-best topology |
| [pso-combinatorial-optimization](pso-combinatorial-optimization/) | 0/1 knapsack, 15 items | Binary PSO | Optimum in 95 of 100 runs | 278, exact optimum |
| [optimization-rl-sequences](optimization-rl-sequences/) | Perceptron weights, FrozenLake, Taxi, Breakout, next-word generation | Local search, Q-learning, DQN, recurrent networks | Taxi-v3 mean return about 7.5, standard deviation 2.7 | Not available |

## Evaluation of the optimisation practices

The scripts of the optimisation practices print the result of a single execution, and several do not fix the random seed. [`evaluation/evaluate_optimisers.py`](evaluation/evaluate_optimisers.py) imports them unchanged, repeats each search with fixed seeds and computes the references: Held-Karp for the travelling salesman instances of 11 and 20 cities, nearest neighbour and 2-opt for SGB128, and dynamic programming for the knapsack. The results are stored in [`evaluation/results.json`](evaluation/results.json).

```mermaid
flowchart LR
    scripts["Practice scripts<br/>unchanged"] --> runs["Seeded repetitions"]
    runs --> compare["evaluate_optimisers.py"]
    exact["Held-Karp and<br/>dynamic programming"] --> compare
    heuristics["Nearest neighbour<br/>and 2-opt"] --> compare
    compare --> json["results.json"]
    compare --> figures["figures/"]
```

## Repository structure

| Path | Content |
| --- | --- |
| One folder per practice | Code, data, report and README |
| [`evaluation/`](evaluation/) | Seeded comparison with exact and classical solutions, and figures |
| `requirements.txt` | Dependencies of the practices that need no deep learning framework |

The CNN, reinforcement learning, sequence and PPO practices have their own `requirements.txt`.

## Getting started

```bash
cd advanced-machine-learning
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python evaluation/evaluate_optimisers.py            # all practices, about four minutes
python evaluation/evaluate_optimisers.py hill-climbing
```

The scripts were run with Python 3.12. The README of each practice gives its own commands.

## Limitations

- The problems are small, and the results do not indicate how the methods scale.
- On both travelling salesman problems the metaheuristics remain above the exact or classical solution.
- The Breakout agent is limited to ten episodes, so it has no performance result.
- The recurrent networks are trained on eight sentences and assessed only by reading the generated text.

## Context and authorship

Coursework of the degree in Intelligent Systems Engineering, Universidad Intercontinental de la Empresa (UIE), A Coruña, academic year 2025-2026. The reports and notebooks are signed by Alan Ariel Salazar. `hill_climbing.py` was developed by Alan Salazar and Yago Ramos Sánchez on a template supplied by the course.

Third-party material:

- `unit2.ipynb` is Unit 2 of the [Hugging Face Deep Reinforcement Learning Course](https://github.com/huggingface/deep-rl-class) (Apache-2.0), and `q_learning.py` is adapted from it.
- `dqn_breakout.py` follows the Keras example [Deep Q-Learning for Atari Breakout](https://keras.io/examples/rl/deep_q_network_breakout/) by Jacob Chapman and Mathias Lechner (Apache-2.0).
- The PPO practice uses the implementation of [Stable-Baselines3](https://github.com/DLR-RM/stable-baselines3).
- The travelling salesman matrices come from [John Burkardt's collection](https://people.math.sc.edu/Burkardt/datasets/cities/cities.html), and the Iris and WDBC files from the UCI Machine Learning Repository.

## Licence

The code written by Alan Salazar is distributed under the [MIT License](../LICENSE) of the repository. The licence does not cover `hill_climbing.py`, which has two authors, the course statements and templates, the datasets, or the third-party material listed above.

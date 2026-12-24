# Local Search, Reinforcement Learning and Sequence Modelling

Three independent practices: local search of the weights of a perceptron, reinforcement learning with tables and neural networks, and next-word generation with recurrent networks. They use Python, NumPy, scikit-learn, Gymnasium, Keras and TensorFlow.

![Line chart of the median balanced accuracy against the number of neighbours evaluated: hill climbing reaches 1.0 after about 90 evaluations and steepest ascent 0.96 after 300](../evaluation/figures/hill_climbing.png)

*Hill climbing and steepest ascent from the same 100 random initialisations.*

## Contents

| Path | Practice | Result |
| --- | --- | --- |
| `hill_climbing.py` | Search of perceptron weights with hill climbing and steepest ascent | Perfect training score in 69 and 55 of 100 runs |
| [`reinforcement-learning/`](reinforcement-learning/) | Q-learning on FrozenLake and Taxi, DQN on Breakout | Mean return of 1.00 on FrozenLake and about 7.5 on Taxi |
| [`sequence-modeling/`](sequence-modeling/) | Next-word generation with SimpleRNN, LSTM and GRU | Qualitative comparison of the generated text |

## Local search

The data are 200 synthetic points with ten features and two classes of 180 and 20 points. The score is the balanced accuracy on the same data, so it measures the search and not generalisation.

| Algorithm, 300 iterations | Neighbours per iteration | Runs with a perfect score | Median neighbours needed |
| --- | ---: | ---: | ---: |
| Hill climbing | 1 | 69 of 100 | 56 |
| Steepest ascent | 20 | 55 of 100 | 160 |

The median counts only the runs that reach a perfect score. Hill climbing accepts neighbours with an equal score and can cross flat regions; steepest ascent moves only when the score improves, and remains blocked more often. Source: [`evaluation/results.json`](../evaluation/results.json).

## Getting started

```bash
cd advanced-machine-learning
pip install -r requirements.txt
python optimization-rl-sequences/hill_climbing.py       # one run, opens a plot
python evaluation/evaluate_optimisers.py hill-climbing  # 100 seeded runs
```

The other two practices have their own `requirements.txt` and commands in their folders.

## Context and authorship

Assessment 2 and laboratory practices of the Advanced Machine Learning course, Universidad Intercontinental de la Empresa (UIE), 2025-2026. `hill_climbing.py` was developed by a team of two, Alan Salazar and Yago Ramos Sánchez; the perceptron and the data generation were supplied by the course. The sources of the reinforcement learning material are listed in its [README](reinforcement-learning/README.md).

## Licence

The code written by Alan Salazar alone is distributed under the [MIT License](../../LICENSE) of the repository. The licence does not cover `hill_climbing.py`, which has two authors, or the third-party material in `reinforcement-learning/`, which keeps its own licence.

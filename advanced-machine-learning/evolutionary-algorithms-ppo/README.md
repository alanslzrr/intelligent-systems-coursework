# Genetic Algorithm for a Perceptron, and PPO on CartPole

Two independent practices. The first is a genetic algorithm, written in NumPy, that searches the weights of a linear perceptron on the Breast Cancer Wisconsin Diagnostic data (WDBC). It reaches a test accuracy of 0.965, below the 0.977 obtained by the perceptron learning rule. The second, in [`ppo-cartpole/`](ppo-cartpole/), trains an agent on CartPole-v1 with the PPO implementation of Stable-Baselines3.

![Line chart of the best training macro F1 of the genetic algorithm, which rises from 0.87 to 0.989 in 38 generations, and a horizontal line at 0.975 for the perceptron learning rule](convergence_plot.png)

*Best fitness per generation. The curve is the macro F1 of the genetic algorithm on the training set, whereas the dashed line is the macro F1 of the learning rule on the test set; the two are not directly comparable.*

## Results of the perceptron practice

| Method (test set, 171 samples) | Accuracy | Macro-F1 | Training time |
| --- | ---: | ---: | ---: |
| Perceptron learning rule | **0.9766** | **0.9749** | 0.025 s |
| Genetic algorithm | 0.9649 | 0.9625 | 3.55 s |
| Majority class | 0.6257 | 0.3849 | |

The best training macro F1 of the genetic algorithm is 0.9892. Scores and times are those of the report; running the script with its fixed seed reproduces the scores.

## Method

| Element | Choice |
| --- | --- |
| Data | WDBC from scikit-learn, 70% training and 30% test, stratified and standardised |
| Individual | Real-valued vector with the weights and the bias |
| Fitness | Macro-F1 on the training set |
| Selection | Tournament of three individuals, with elitism |
| Crossover | One-point or uniform |
| Mutation | Gaussian or reset, rate 0.1 |
| Population and generations | 50 and 150 |

## Repository structure

| Path | Content |
| --- | --- |
| `genetic_perceptron.py` | Genetic algorithm, learning rule and comparison |
| `convergence_plot.png` | Figure written by the script |
| `advanced-machine-learning-assessment-3-genetic-perceptron.pdf` | Report of the first practice |
| [`ppo-cartpole/`](ppo-cartpole/) | PPO practice and its report |

## Getting started

```bash
cd advanced-machine-learning/evolutionary-algorithms-ppo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python genetic_perceptron.py
```

## Limitations

- The comparison uses one split and one seed. The difference between both methods is two test samples.
- A linear classifier already separates these data well, so the problem does not favour a population-based search.

## Context and authorship

Assessment 3 of the Advanced Machine Learning course, Universidad Intercontinental de la Empresa (UIE), March 2026. Author: Alan Salazar.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository.

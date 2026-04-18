# Evolutionary Algorithms & PPO

Two independent implementations: a genetic algorithm that evolves perceptron weights, and a policy-gradient agent solving CartPole.

## Contents

### `genetic_perceptron.py`

Genetic algorithm that evolves the weights of a perceptron using selection, crossover, and mutation. Convergence tracked in `convergence_plot.png`.

### `ppo-cartpole/`

Proximal Policy Optimization (PPO) applied to the CartPole-v1 environment. Implements the clipped surrogate objective with an actor-critic architecture.

## Run

```bash
# Genetic perceptron
pip install -r requirements.txt
python genetic_perceptron.py

# PPO CartPole
pip install -r ppo-cartpole/requirements.txt
python ppo-cartpole/main.py
```

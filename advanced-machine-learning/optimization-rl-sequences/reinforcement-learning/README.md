# Reinforcement Learning: Q-Learning and DQN

Tabular Q-learning on two Gymnasium environments and a deep Q-network (DQN) for Atari Breakout with Keras and TensorFlow. The Q-learning agents solve FrozenLake with a mean return of 1.00 and obtain a mean return of about 7.5 on Taxi. The Breakout script illustrates the algorithm and is not trained to a useful level.

## Results

| Environment | Training episodes | Evaluation episodes | Mean return | Standard deviation |
| --- | ---: | ---: | ---: | ---: |
| FrozenLake-v1, 4x4, not slippery | 10,000 | 100 | 1.00 | 0.00 |
| Taxi-v3 | 25,000 | 100 | about 7.5 | about 2.7 |

The maximum return on FrozenLake is 1. The mean minus the standard deviation on Taxi is about 4.8, above the threshold of 4.5 set by the source course. Source: report of the practice, page 2. The script does not fix the training seed, and three further executions gave mean returns between 7.54 and 7.56 on Taxi.

## Contents and sources

| File | Content | Source |
| --- | --- | --- |
| `q_learning.py` | Q-learning with a decaying epsilon-greedy policy, learning rate 0.7 and discount factor 0.95 | Adapted from Unit 2 of the [Hugging Face Deep Reinforcement Learning Course](https://github.com/huggingface/deep-rl-class) |
| `unit2.ipynb` | Unmodified course notebook, kept as reference; it contains no outputs | Unit 2 of the same course (Apache-2.0) |
| `dqn_breakout.py` | DQN with replay buffer and target network, ten episodes | Follows the Keras example [Deep Q-Learning for Atari Breakout](https://keras.io/examples/rl/deep_q_network_breakout/) by Jacob Chapman and Mathias Lechner (Apache-2.0) |
| `advanced-machine-learning-assessment-2.pdf` | Report of the practice | |

## Getting started

```bash
cd advanced-machine-learning/optimization-rl-sequences/reinforcement-learning
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python q_learning.py
python dqn_breakout.py    # ten episodes
```

Gymnasium is limited to versions below 1.3 because later versions replace Taxi-v3.

## Limitations

- Ten episodes are not enough to learn Breakout, and no performance is reported for the DQN.
- The slippery version of FrozenLake, which is stochastic, was not studied.

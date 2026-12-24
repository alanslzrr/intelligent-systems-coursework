# PPO on CartPole-v1

Training of a cart-pole agent with proximal policy optimisation (PPO). The algorithm is the implementation of [Stable-Baselines3](https://github.com/DLR-RM/stable-baselines3), used with its default hyperparameters and a multilayer perceptron policy; it is not implemented here.

| Measure | Value |
| --- | --- |
| Environment | CartPole-v1 (Gymnasium), maximum return of 500 per episode |
| Training steps | 100,000 requested, 100,352 executed |
| Mean return of the last training episodes | 500 |

The mean return comes from the training log reproduced in the report. The script does not run a separate evaluation; after training it shows the agent for 1,000 steps.

```bash
cd advanced-machine-learning/evolutionary-algorithms-ppo/ppo-cartpole
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py    # opens a window with the trained agent
```

`advanced-machine-learning-assessment-3-ppo.pdf` contains the report of the practice.

"""
Assignment 2 - Q-Learning with FrozenLake and Taxi

This script trains a Q-Learning agent on two environments from Gymnasium:
FrozenLake-v1 (the 4x4 non-slippery version) and Taxi-v3.

Basically we create a Q-table, let the agent explore using epsilon-greedy,
and update the values with the Bellman equation. Then we evaluate how well
the agent learned by running it without any randomness.
"""

import numpy as np
import gymnasium as gym
import random
from tqdm import tqdm


# Helper functions for the Q-table 
def initialize_q_table(state_space, action_space):
    """Just creates a table of zeros with the right shape."""
    return np.zeros((state_space, action_space))
def greedy_policy(q_table, state):
    """Returns the action with the highest value for this state."""
    return np.argmax(q_table[state])
def epsilon_greedy_policy(q_table, state, epsilon, n_actions):
    """Either pick a random action (explore) or the best one (exploit)."""
    if random.random() > epsilon:
        return int(np.argmax(q_table[state]))
    return random.randint(0, n_actions - 1)
# training loop 

def train(env, q_table, hyperparams):
    """Runs Q-Learning training. Epsilon decays over time so the agent
    explores a lot at the start and then focuses on what it already knows."""
    n_episodes = hyperparams["n_training_episodes"]
    lr = hyperparams["learning_rate"]
    gamma = hyperparams["gamma"]
    max_steps = hyperparams["max_steps"]
    max_eps = hyperparams["max_epsilon"]
    min_eps = hyperparams["min_epsilon"]
    decay = hyperparams["decay_rate"]

    n_actions = env.action_space.n

    for episode in tqdm(range(n_episodes), desc="Training"):
        # Decay epsilon over time
        epsilon = min_eps + (max_eps - min_eps) * np.exp(-decay * episode)

        state, _ = env.reset()
        for step in range(max_steps):
            action = epsilon_greedy_policy(q_table, state, epsilon, n_actions)
            new_state, reward, terminated, truncated, _ = env.step(action)

            # Q-value update. If the episode ended we only use the reward,
            # otherwise we also consider the best future value.
            target = reward if (terminated or truncated) else reward + gamma * np.max(q_table[new_state])
            q_table[state, action] += lr * (target - q_table[state, action])

            if terminated or truncated:
                break
            state = new_state

    return q_table
# the evaluation 
def evaluate(env, q_table, n_eval_episodes, max_steps, seeds=None):
    """Runs the trained agent for a number of episodes (no exploration)
    and returns the average reward and its standard deviation."""
    episode_rewards = []

    for ep in range(n_eval_episodes):
        if seeds:
            state, _ = env.reset(seed=seeds[ep])
        else:
            state, _ = env.reset()

        total_reward = 0.0
        for step in range(max_steps):
            action = greedy_policy(q_table, state)
            new_state, reward, terminated, truncated, _ = env.step(action)
            total_reward += reward
            if terminated or truncated:
                break
            state = new_state

        episode_rewards.append(total_reward)

    mean_r = np.mean(episode_rewards)
    std_r = np.std(episode_rewards)
    return mean_r, std_r
# Running the experiments

def run_frozen_lake():
    """FrozenLake experiment: 4x4 grid, no slippery tiles."""
    print("  Part 1: FrozenLake-v1 (4x4, non-slippery)")
    env = gym.make("FrozenLake-v1", map_name="4x4", is_slippery=False)
    state_space = env.observation_space.n
    action_space = env.action_space.n

    print(f"States: {state_space}, Actions: {action_space}")

    q_table = initialize_q_table(state_space, action_space)
    hyperparams = {
        "n_training_episodes": 10000,
        "learning_rate": 0.7,
        "gamma": 0.95,
        "max_steps": 99,
        "max_epsilon": 1.0,
        "min_epsilon": 0.05,
        "decay_rate": 0.0005,
    }
    # Train
    q_table = train(env, q_table, hyperparams)

    # Show learned Q-table
    print("Learned Q-table:")
    print(q_table)

    # Evaluate
    mean_reward, std_reward = evaluate(
        env, q_table,
        n_eval_episodes=100,
        max_steps=hyperparams["max_steps"],
    )
    print(f"\nFrozenLake result: mean_reward={mean_reward:.2f} +/- {std_reward:.2f}")
    print("(Expected: 1.00 +/- 0.00 for non-slippery)\n")

    env.close()
    return q_table, mean_reward, std_reward


def run_taxi():
    """Taxi experiment: 500 states, 6 possible actions."""
    print(" Part 2 Taxi-v3")

    env = gym.make("Taxi-v3")
    state_space = env.observation_space.n
    action_space = env.action_space.n
    print(f"States: {state_space}, Actions: {action_space}")
    q_table = initialize_q_table(state_space, action_space)
    hyperparams = {
        "n_training_episodes": 25000,
        "learning_rate": 0.7,
        "gamma": 0.95,
        "max_steps": 99,
        "max_epsilon": 1.0,
        "min_epsilon": 0.05,
        "decay_rate": 0.005,
    }

    # We use fixed seeds for evaluation to have a consistent benchmark
    eval_seeds = [
        16, 54, 165, 177, 191, 191, 120, 80, 149, 178, 48, 38, 6, 125, 174,
        73, 50, 172, 100, 148, 146, 6, 25, 40, 68, 148, 49, 167, 9, 97, 164,
        176, 61, 7, 54, 55, 161, 131, 184, 51, 170, 12, 120, 113, 95, 126,
        51, 98, 36, 135, 54, 82, 45, 95, 89, 59, 95, 124, 9, 113, 58, 85,
        51, 134, 121, 169, 105, 21, 30, 11, 50, 65, 12, 43, 82, 145, 152,
        97, 106, 55, 31, 85, 38, 112, 102, 168, 123, 97, 21, 83, 158, 26,
        80, 63, 5, 81, 32, 11, 28, 148,
    ]

    # Train
    q_table = train(env, q_table, hyperparams)

    # Only show the first rows because the full table is huge (500x6)
    print("\nQ-table shape:", q_table.shape)
    print(q_table[:5])

    # Evaluate with fixed seeds
    mean_reward, std_reward = evaluate(
        env, q_table,
        n_eval_episodes=100,
        max_steps=hyperparams["max_steps"],
        seeds=eval_seeds,
    )
    print(f"\nTaxi result: mean_reward={mean_reward:.2f} +/- {std_reward:.2f}")
    env.close()
    return q_table, mean_reward, std_reward

if __name__ == "__main__":
    # Run both environments
    fl_qtable, fl_mean, fl_std = run_frozen_lake()
    taxi_qtable, taxi_mean, taxi_std = run_taxi()
    print(f"FrozenLake-v1:  {fl_mean:.2f} +/- {fl_std:.2f}")
    print(f"Taxi-v3:        {taxi_mean:.2f} +/- {taxi_std:.2f}")
    print(f"Taxi score (mean - std): {taxi_mean - taxi_std:.2f}")

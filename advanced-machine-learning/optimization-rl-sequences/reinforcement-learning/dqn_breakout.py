"""
Deep Q-Network for Atari Breakout
----------------------------------
This uses a convolutional neural network to approximate the Q-values
instead of a table. The idea is the same as regular Q-Learning, but
since the state space in Atari games is way too large for a table
(each frame is an 84x84 image), we use a neural network instead.

Note: training this properly takes many hours we putmax_episodes=10
for focus algorithm.
"""

import os
os.environ["KERAS_BACKEND"] = "tensorflow"

import ale_py
import keras
from keras import layers
import gymnasium as gym
from gymnasium.wrappers import AtariPreprocessing, FrameStackObservation
import numpy as np
import tensorflow as tf

# register the Atari environments from ale-py
gym.register_envs(ale_py)


# Hyperparameters

seed = 42
gamma = 0.99                  # how much we care about future rewards
epsilon = 1.0                 # start fully random
epsilon_min = 0.1             # never go below this
epsilon_max = 1.0
epsilon_interval = epsilon_max - epsilon_min
batch_size = 32
max_steps_per_episode = 10000
max_episodes = 10             # set to 0 to run until solved (takes very long)


# env setup
# resize to 84x84) and stack 4 frames so the network can see motion.

env = gym.make("BreakoutNoFrameskip-v4") # BreakoutNoFrameskip-v4 with Atari preprocessing (grayscale,
env = AtariPreprocessing(env)
env = FrameStackObservation(env, 4)
num_actions = 4  # Breakout has 4 actions: NOOP, FIRE, RIGHT, LEFT

# Build the Q-network
# following the architecture three convolutional layers followed by two dense layers.
# the output has one value per action, representing the Q-value.

def create_q_model():
    return keras.Sequential(
        [
            layers.Lambda(
                lambda tensor: keras.ops.transpose(tensor, [0, 2, 3, 1]),
                output_shape=(84, 84, 4),
                input_shape=(4, 84, 84),
            ),
            layers.Conv2D(32, 8, strides=4, activation="relu"),
            layers.Conv2D(64, 4, strides=2, activation="relu"),
            layers.Conv2D(64, 3, strides=1, activation="relu"),
            layers.Flatten(),
            layers.Dense(512, activation="relu"),
            layers.Dense(num_actions, activation="linear"),
        ]
    )
# We need two models: one for choosing actions (model) and one for
# computing target Q-values (model_target). The target model gets
# updated less often so training is more stable.
model = create_q_model()
model_target = create_q_model()
# Training loop
optimizer = keras.optimizers.Adam(learning_rate=0.00025, clipnorm=1.0)
# replay of the buffers - we store past transitions and sample
# random batches from them to break correlation between consecutive steps
action_history = []
state_history = []
state_next_history = []
rewards_history = []
done_history = []
episode_reward_history = []
running_reward = 0
episode_count = 0
frame_count = 0

# for the first 50k frames, just take random actions to fill the buffer
epsilon_random_frames = 50000
epsilon_greedy_frames = 1000000.0
max_memory_length = 100000       # replay buffer size
update_after_actions = 4         # train every 4 steps
update_target_network = 10000    # sync target model every 10k steps
loss_function = keras.losses.Huber()

while True:
    observation, _ = env.reset(seed=seed)
    state = np.array(observation)
    episode_reward = 0

    for timestep in range(1, max_steps_per_episode):
        frame_count += 1

        # Epsilon-greedy random action at the start, then gradually
        # shift towards using the network predictions
        if frame_count < epsilon_random_frames or epsilon > np.random.rand(1)[0]:
            action = np.random.choice(num_actions)
        else:
            state_tensor = keras.ops.convert_to_tensor(state)
            state_tensor = keras.ops.expand_dims(state_tensor, 0)
            action_probs = model(state_tensor, training=False)
            action = keras.ops.argmax(action_probs[0]).numpy()

        # reduce epsilon linearly over time
        epsilon -= epsilon_interval / epsilon_greedy_frames
        epsilon = max(epsilon, epsilon_min)

        # take the action
        state_next, reward, done, _, _ = env.step(action)
        state_next = np.array(state_next)
        episode_reward += reward

        # store this transition in the replay buffer
        action_history.append(action)
        state_history.append(state)
        state_next_history.append(state_next)
        done_history.append(done)
        rewards_history.append(reward)
        state = state_next

        # train on a random batch every 4 frames
        if frame_count % update_after_actions == 0 and len(done_history) > batch_size:

            # sample a random batch from the replay buffer
            indices = np.random.choice(range(len(done_history)), size=batch_size)

            state_sample = np.array([state_history[i] for i in indices])
            state_next_sample = np.array([state_next_history[i] for i in indices])
            rewards_sample = [rewards_history[i] for i in indices]
            action_sample = [action_history[i] for i in indices]
            done_sample = keras.ops.convert_to_tensor(
                [float(done_history[i]) for i in indices]
            )

            # compute target Q-values using the target model
            future_rewards = model_target.predict(state_next_sample)
            updated_q_values = rewards_sample + gamma * keras.ops.amax(
                future_rewards, axis=1
            )

            # if the episode ended, future reward is -1 (no more future)
            updated_q_values = updated_q_values * (1 - done_sample) - done_sample

            # Only update the Q-value for the action we actually took
            masks = keras.ops.one_hot(action_sample, num_actions)

            with tf.GradientTape() as tape:
                q_values = model(state_sample)
                q_action = keras.ops.sum(keras.ops.multiply(q_values, masks), axis=1)
                loss = loss_function(updated_q_values, q_action)

            grads = tape.gradient(loss, model.trainable_variables)
            optimizer.apply_gradients(zip(grads, model.trainable_variables))

        # we copy the weights to target model periodically
        if frame_count % update_target_network == 0:
            model_target.set_weights(model.get_weights())
            template = "running reward: {:.2f} at episode {}, frame count {}"
            print(template.format(running_reward, episode_count, frame_count))

        # Keep the replay buffer from growing too large
        if len(rewards_history) > max_memory_length:
            del rewards_history[:1]
            del state_history[:1]
            del state_next_history[:1]
            del action_history[:1]
            del done_history[:1]

        if done:
            break

    # track the running average reward
    episode_reward_history.append(episode_reward)
    if len(episode_reward_history) > 100:
        del episode_reward_history[:1]
    running_reward = np.mean(episode_reward_history)

    episode_count += 1

    if running_reward > 40:
        print("Solved at episode {}!".format(episode_count))
        break

    if max_episodes > 0 and episode_count >= max_episodes:
        print("Stopped at episode {}!".format(episode_count))
        break
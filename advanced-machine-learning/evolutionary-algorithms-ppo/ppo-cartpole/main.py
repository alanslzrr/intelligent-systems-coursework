import gymnasium as gym
from stable_baselines3 import PPO

# create the environment for training (no rendering, faster)
env = gym.make("CartPole-v1")

# Initialize the PPO algorithm
model = PPO("MlpPolicy", env, verbose=1)

#  Train the AI
model.learn(total_timesteps=100000)
env.close()

#  test the trained AI with a separate env that has rendering enabled
test_env = gym.make("CartPole-v1", render_mode="human")
obs, info = test_env.reset()
for _ in range(1000):
    action, _states = model.predict(obs, deterministic=True)
    obs, reward, terminated, truncated, info = test_env.step(action)
    if terminated or truncated:
        obs, info = test_env.reset()

test_env.close()
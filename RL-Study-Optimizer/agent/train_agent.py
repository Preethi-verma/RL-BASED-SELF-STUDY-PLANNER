import os
from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env
import numpy as np

from env.study_env import StudyEnv

def train_agent(
    total_timesteps: int = 50000,
    learning_rate: float = 3e-4,
    batch_size: int = 64,
    save_path: str = "./models/study_agent"
):
    """
    Train RL agent for study optimization
    """
    
    print("🧠 Starting RL Agent Training...")
    print(f"Total timesteps: {total_timesteps}")
    
    # Create environment
    env = make_vec_env(
        lambda: StudyEnv(seed=42),
        n_envs=1
    )
    
    # Create model
    model = PPO(
        "MlpPolicy",
        env,
        learning_rate=learning_rate,
        n_steps=batch_size,
        batch_size=batch_size,
        n_epochs=4,
        gamma=0.99,
        gae_lambda=0.95,
        clip_range=0.2,
        verbose=1,
    )
    
    # Train
    print("Training in progress (this takes 2-3 minutes)...")
    model.learn(
        total_timesteps=total_timesteps,
        progress_bar=True
    )
    
    # Save model
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    model.save(save_path)
    print(f"✅ Model saved to {save_path}")
    
    return model

def load_agent(model_path: str):
    """Load pre-trained agent"""
    try:
        return PPO.load(model_path)
    except Exception as e:
        print(f"❌ Failed to load model: {e}")
        print("Training new model...")
        return train_agent()

def test_agent(model_path: str, num_episodes: int = 5):
    """Test trained agent"""
    env = StudyEnv()
    model = load_agent(model_path)
    
    print(f"\n🧪 Testing agent for {num_episodes} episodes...")
    
    all_metrics = []
    
    for episode in range(num_episodes):
        state = env.reset()
        done = False
        episode_reward = 0
        
        while not done:
            action, _ = model.predict(state)
            state, reward, done, info = env.step(action)
            episode_reward += reward
        
        metrics = env.compute_metrics()
        metrics['episode_reward'] = episode_reward
        all_metrics.append(metrics)
        
        print(f"Episode {episode+1}: Reward={episode_reward:.2f}, Retention={metrics['avg_retention']:.2f}")
    
    # Summary
    avg_reward = np.mean([m['episode_reward'] for m in all_metrics])
    avg_retention = np.mean([m['avg_retention'] for m in all_metrics])
    avg_efficiency = np.mean([m['study_efficiency'] for m in all_metrics])
    
    print(f"\n📊 Test Summary:")
    print(f"  Average Reward: {avg_reward:.2f}")
    print(f"  Average Retention: {avg_retention:.2f}")
    print(f"  Average Efficiency: {avg_efficiency:.2f}")
    
    return all_metrics

if __name__ == "__main__":
    # Train agent
    model = train_agent(total_timesteps=50000)

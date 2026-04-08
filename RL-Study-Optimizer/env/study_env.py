import gym
from gym import spaces
import numpy as np
from typing import Tuple, Dict, Any

class StudyEnv(gym.Env):
    """
    Custom RL Environment for Study Optimization
    
    State: [study_hours, focus, fatigue, retention]
    Actions: 0=Study, 1=Break, 2=Revise, 3=Switch
    Goal: Maximize learning efficiency with minimal fatigue
    """
    
    metadata = {"render_modes": ["human"]}
    
    def __init__(self, seed: int = 42, session_length: int = 100):
        """Initialize Study Environment"""
        super().__init__()
        
        # Random seed for reproducibility
        np.random.seed(seed)
        self.np_random = np.random.RandomState(seed)
        
        # State space: [study_hours, focus, fatigue, retention]
        self.observation_space = spaces.Box(
            low=0, 
            high=1, 
            shape=(4,), 
            dtype=np.float32
        )
        
        # Action space: 0=Study, 1=Break, 2=Revise, 3=Switch
        self.action_space = spaces.Discrete(4)
        
        # Internal state
        self.state = np.array([0.5, 0.5, 0.5, 0.5], dtype=np.float32)
        self.session_length = session_length
        self.current_step = 0
        self.episode_rewards = []
        
        # Tracking for metrics
        self.focus_history = []
        self.fatigue_history = []
        self.retention_history = []
    
    def reset(self) -> np.ndarray:
        """Reset environment for new episode"""
        self.state = self.np_random.uniform(0.3, 0.7, size=4).astype(np.float32)
        self.current_step = 0
        self.episode_rewards = []
        self.focus_history = []
        self.fatigue_history = []
        self.retention_history = []
        
        return self.state.copy()
    
    def step(self, action: int) -> Tuple[np.ndarray, float, bool, Dict]:
        """Execute one step in environment"""
        study_hours, focus, fatigue, retention = self.state
        
        # Track history
        self.focus_history.append(focus)
        self.fatigue_history.append(fatigue)
        self.retention_history.append(retention)
        
        # State transitions
        if action == 0:  # STUDY
            study_hours = min(1.0, study_hours + 0.1)
            fatigue = min(1.0, fatigue + 0.08)
            retention = min(1.0, retention + 0.05)
            focus = max(0.0, focus - 0.02)
            immediate_reward = 5.0
            
        elif action == 1:  # BREAK
            fatigue = max(0.0, fatigue - 0.15)
            focus = min(1.0, focus + 0.10)
            immediate_reward = 2.0
            
        elif action == 2:  # REVISE
            retention = min(1.0, retention + 0.10)
            study_hours = min(1.0, study_hours + 0.05)
            fatigue = min(1.0, fatigue + 0.05)
            immediate_reward = 4.0
            
        elif action == 3:  # SWITCH SUBJECT
            focus = min(1.0, focus + 0.12)
            fatigue = max(0.0, fatigue - 0.05)
            immediate_reward = 1.0
        else:
            raise ValueError(f"Invalid action: {action}")
        
        # Clip values
        self.state = np.clip(
            [study_hours, focus, fatigue, retention], 
            0, 
            1
        ).astype(np.float32)
        
        # Reward computation
        reward = immediate_reward
        
        # Bonus for maintaining balance
        if retention > 0.5 and fatigue < 0.6:
            reward += 3.0
        
        # Penalty for high fatigue
        if fatigue > 0.75:
            reward -= 5.0
        
        # Bonus for good focus
        if focus > 0.6:
            reward += 2.0
        
        # Penalty for low retention
        if retention < 0.3:
            reward -= 3.0
        
        self.episode_rewards.append(reward)
        self.current_step += 1
        
        done = self.current_step >= self.session_length
        
        info = {
            "episode_reward": sum(self.episode_rewards),
            "step": self.current_step,
        }
        
        return self.state.copy(), float(reward), done, info
    
    def seed(self, seed: int = None):
        """Set random seed"""
        self.np_random = np.random.RandomState(seed)
        return [seed]
    
    def compute_metrics(self) -> Dict[str, float]:
        """Compute programmatic metrics (0.0-1.0 range)"""
        if not self.retention_history:
            return {}
        
        metrics = {
            "avg_retention": float(np.mean(self.retention_history)),
            "avg_focus": float(np.mean(self.focus_history)),
            "avg_fatigue": float(np.mean(self.fatigue_history)),
            "consistency": float(1.0 - np.std(self.focus_history)) if len(self.focus_history) > 1 else 0.5,
            "study_efficiency": float(self._compute_efficiency()),
        }
        
        return metrics
    
    def _compute_efficiency(self) -> float:
        """Efficiency = retention / (hours_studied * fatigue_penalty)"""
        if not self.retention_history:
            return 0.0
        
        avg_retention = np.mean(self.retention_history)
        avg_fatigue = np.mean(self.fatigue_history)
        
        efficiency = (avg_retention + (1.0 - avg_fatigue)) / 2.0
        return np.clip(efficiency, 0.0, 1.0)

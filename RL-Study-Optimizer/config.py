import os

class Config:
    """Central configuration"""
    
    # RL Configuration
    RL_ALGORITHM = "PPO"
    RL_LEARNING_RATE = 3e-4
    RL_BATCH_SIZE = 64
    RL_EPOCHS = 4
    RL_GAMMA = 0.99
    RL_GAE_LAMBDA = 0.95
    
    # Environment
    ENV_SEED = 42
    ENV_SESSION_LENGTH = 100
    
    # LLM Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    LLM_MODEL = "gpt-4o-mini"
    LLM_TEMPERATURE = 0.2
    LLM_MAX_TOKENS = 100
    
    # Grading
    PASS_THRESHOLD = 0.60
    COMPOSITE_WEIGHTS = {
        "rl_reward": 0.50,
        "programmatic": 0.30,
        "llm": 0.20
    }
    
    # Paths
    MODEL_DIR = "./models/"
    LOG_DIR = "./logs/"
    DATA_DIR = "./data/"
    
    @classmethod
    def setup_dirs(cls):
        for dir_path in [cls.MODEL_DIR, cls.LOG_DIR, cls.DATA_DIR]:
            os.makedirs(dir_path, exist_ok=True)

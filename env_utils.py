import os
from dotenv import load_dotenv

def get_env_var(name: str) -> str:
    """Load and strip environment variable relative to the project root!"""
    # Find the root (.env is in c:\ML\AI reels)
    root = os.path.dirname(os.path.abspath(__file__))
    dotenv_path = os.path.join(root, ".env")
    
    load_dotenv(dotenv_path)
    val = os.getenv(name)
    if val:
        return val.strip()
    return ""

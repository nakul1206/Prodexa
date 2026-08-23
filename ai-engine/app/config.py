import os
from pathlib import Path
from dotenv import load_dotenv

# Absolute path resolution based on this config file's location
AI_ENGINE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = AI_ENGINE_DIR.parent
BACKEND_DIR = ROOT_DIR / "backend"

# 1. Primary: load ai-engine/.env explicitly using its absolute path
_ai_engine_env = AI_ENGINE_DIR / ".env"
if _ai_engine_env.exists():
    load_dotenv(_ai_engine_env, override=False)

# 2. Secondary: load backend/.env if present
_backend_env = BACKEND_DIR / ".env"
if _backend_env.exists():
    load_dotenv(_backend_env, override=False)

# 3. Tertiary: load root .env if present
_root_env = ROOT_DIR / ".env"
if _root_env.exists():
    load_dotenv(_root_env, override=False)

# 4. Fallback: load from current working directory
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
GROQ_MODEL_DEMO = os.getenv("GROQ_MODEL_DEMO", "openai/gpt-oss-20b")
MAX_ROWS = int(os.getenv("MAX_ROWS", "5"))

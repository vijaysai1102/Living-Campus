import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
CAMPUS_CONTEXT_DIR = DATA_DIR / "campus_context"
DB_PATH = Path(os.getenv("LC_DB_PATH", str(DATA_DIR / "campus.db")))
NPCS_PATH = DATA_DIR / "npcs.json"
OPINIONS_PATH = DATA_DIR / "npc_opinions.json"
SCHEDULES_PATH = DATA_DIR / "schedules.json"
STORY_DIR = DATA_DIR / "story"
SECRETS_PATH = STORY_DIR / "secrets.json"
FAVORS_PATH = STORY_DIR / "favors.json"
ARCS_PATH = STORY_DIR / "arcs.json"
THRESHOLDS_PATH = STORY_DIR / "thresholds.json"

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b")
# Qwen 3.8 is a Groq *preview* model that can be retired at short notice; this production
# model takes over automatically so the campus keeps talking.
GROQ_FALLBACK_MODEL = os.getenv("GROQ_FALLBACK_MODEL", "openai/gpt-oss-120b")

MEMORY_CONTEXT_COUNT = 5
RAG_TOP_K = 3
STAT_MIN = 0
STAT_MAX = 100

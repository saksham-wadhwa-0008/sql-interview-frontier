"""Configuration settings for SQL Interview Frontier."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "arena" / "data"
DB_DIR.mkdir(parents=True, exist_ok=True)
DEFAULT_DB_PATH = DB_DIR / "frontier_arena.db"

SEED_DIR = BASE_DIR / "arena" / "seed"
PLAYBOOKS_DIR = BASE_DIR / "playbooks"
WEB_DIR = BASE_DIR / "arena" / "web"

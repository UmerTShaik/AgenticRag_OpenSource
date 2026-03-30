from pathlib import Path


# Centralizing config avoids "magic values" being scattered across the codebase.
# A production version would likely load from environment variables or a settings
# class, but constants keep the learning version easy to follow.
BASE_DIR = Path(__file__).resolve().parents[2]
KNOWLEDGE_BASE_DIR = BASE_DIR / "data" / "knowledge_base"
DEFAULT_CHUNK_SIZE = 500
DEFAULT_CHUNK_OVERLAP = 75
DEFAULT_TOP_K = 3

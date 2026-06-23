"""Central configuration. All paths and the LLM model pin live here."""

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = REPO_ROOT / "data"
REGULATION_DIR = DATA_DIR / "regulation"
POLICY_DIR = DATA_DIR / "policy"

EVAL_DIR = REPO_ROOT / "eval"

CACHE_DIR = REPO_ROOT / ".cache"
LLM_CACHE_DIR = CACHE_DIR / "llm"

ARTIFACTS_DIR = REPO_ROOT / "artifacts"
OBLIGATIONS_JSON_PATH = ARTIFACTS_DIR / "obligations.json"
EXTRACTION_WARNINGS_PATH = ARTIFACTS_DIR / "extraction_warnings.json"

DB_PATH = REPO_ROOT / "covenant.db"

CHROMA_DIR = REPO_ROOT / ".chroma"

# --- LLM pin (hard constraint: never change this without explicit instruction) ---
GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_TEMPERATURE = 0.0
GEMINI_API_KEY_ENV_VARS = ("GEMINI_API_KEY", "GOOGLE_API_KEY")


def get_gemini_api_key() -> str | None:
    for var in GEMINI_API_KEY_ENV_VARS:
        val = os.environ.get(var)
        if val:
            return val
    return None

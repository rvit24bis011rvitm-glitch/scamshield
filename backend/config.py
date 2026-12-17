"""Application configuration loaded from environment variables."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Project root: .../scamshield-india
BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env from project root if present.
load_dotenv(BASE_DIR / ".env")

# OpenAI settings
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"

# App settings
MAX_TURNS = int(os.getenv("MAX_TURNS", "6"))  # last N user/bot turns kept as memory
REQUEST_TIMEOUT_SECONDS = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "20"))

# Paths
DB_PATH = Path(os.getenv("DB_PATH", str(BASE_DIR / "scamshield.db")))
PROMPT_PATH = BASE_DIR / "prompts" / "system_prompt.txt"
KNOWLEDGE_PATH = BASE_DIR / "data" / "knowledge.md"
FRONTEND_DIR = BASE_DIR / "frontend"

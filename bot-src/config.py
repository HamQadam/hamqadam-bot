# src/config.py
import os
from logging import INFO

# --- Telegram Bot Configuration ---
BOT_TOKEN = os.getenv("HAMQADAM_TELEGRAM_BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN")

# --- API Configuration ---
CORE_API_URL = os.environ.get("CORE_API_URL", "http://localhost:8080")
INTERNAL_API_KEY = os.environ.get("INTERNAL_API_KEY", "A_VERY_SECRET_KEY")

# --- Application Configuration ---
COMMAND_PREFIX = "hq"
DEFAULT_LANGUAGE = os.environ.get("DEFAULT_LANGUAGE", "fa")
LOGGING_LEVEL = INFO

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

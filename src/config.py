# src/config.py
import os
from logging import INFO

# --- Telegram Bot Configuration ---
BOT_TOKEN = os.getenv("HAMQADAM_TELEGRAM_BOT_TOKEN", "7633356721:AAFsR4u5NxRBPFcV3euhsS5h5v6kROvZqOA")

# --- API Configuration ---
SPRING_API_URL = os.environ.get("SPRING_API_URL", "http://localhost:8080/api/v1")
INTERNAL_API_KEY = os.environ.get("INTERNAL_API_KEY", "A_VERY_SECRET_KEY")

# --- Application Configuration ---
COMMAND_PREFIX = "hq"
DEFAULT_LANGUAGE = os.environ.get("DEFAULT_LANGUAGE", "fa")
LOGGING_LEVEL = INFO
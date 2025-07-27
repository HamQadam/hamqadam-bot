import os

TELEGRAM_BOT_TOKEN = os.getenv("HAMQADAM_TELEGRAM_BOT_TOKEN")

SPRING_API_URL = os.environ.get("SPRING_API_URL", "http://localhost:8080/api/v1")

INTERNAL_API_KEY = os.environ.get("INTERNAL_API_KEY", "A_VERY_SECRET_KEY")

COMMAND_PREFIX = "hq"

# You could add: DEFAULT_LANGUAGE = "en" # or "fa"
DEFAULT_LANGUAGE = "en"

# src/localization/localization.py
import json
import os
from typing import Optional

from src.config import DEFAULT_LANGUAGE


class Localization:
    def __init__(self, locale_path: str):
        self.locale_path = locale_path
        self.strings = {}
        self.load_strings()

    def load_strings(self):
        for lang_file in os.listdir(self.locale_path):
            if lang_file.endswith(".json"):
                lang_code = lang_file.split(".")[0]
                with open(os.path.join(self.locale_path, lang_file), "r", encoding="utf-8") as f:
                    self.strings[lang_code] = json.load(f)

    def get_string(self, key: str, lang: str = DEFAULT_LANGUAGE, **kwargs) -> str:
        lang_strings = self.strings.get(lang, self.strings[DEFAULT_LANGUAGE])

        if not lang_strings:
            lang_strings=self.strings[DEFAULT_LANGUAGE]

        template = lang_strings.get(key, f"<{key}_NOT_FOUND>")
        return template.format(**kwargs)

    def count_key(self, requested_word: str) -> int:
        count = 0
        for key in self.strings:
            if key.startswith(requested_word):
                count += 1
        return count


# --- Initialize Localization ---
# The path is relative to the project root where you run the application
loc = Localization(locale_path="src/localization")
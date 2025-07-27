# src/bot/keyboards.py
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from src.localization.localization import loc

def get_start_keyboard(lang: str) -> InlineKeyboardMarkup:
    """
    Returns the initial keyboard with the registration button.
    The button text is fetched from the localization module.
    """
    keyboard = [
        [
            InlineKeyboardButton(
                loc.get_string("register_button", lang=lang),
                callback_data="register_user"
            )
        ]
    ]
    return InlineKeyboardMarkup(keyboard)
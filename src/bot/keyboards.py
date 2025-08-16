from telegram import ReplyKeyboardMarkup, InlineKeyboardMarkup, InlineKeyboardButton
from src.localization.localization import loc

from telegram import ReplyKeyboardMarkup, InlineKeyboardMarkup, InlineKeyboardButton
from src.localization.localization import loc

def get_start_keyboard(is_registered: bool, lang: str) -> ReplyKeyboardMarkup:
    """
    Returns the appropriate keyboard for the user based on their registration status.
    """
    if is_registered:
        keyboard = [
            [
                loc.get_string("profile_button", lang),
                loc.get_string("new_post_button", lang)
            ],
            [
                loc.get_string("logout_button", lang),
                loc.get_string("change_language_button", lang)
            ]
        ]
    else:
        keyboard = [
            [
                loc.get_string("about_button", lang),
                loc.get_string("login_button", lang)
            ],
            [
                loc.get_string("change_language_button", lang)
            ]
        ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_registration_keyboard(lang: str) -> InlineKeyboardMarkup:
    """
    Returns the inline keyboard for user registration.
    """
    keyboard = [
        [InlineKeyboardButton(loc.get_string("register_button", lang), callback_data="register_user")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_language_selection_keyboard() -> InlineKeyboardMarkup:
    """
    Returns the inline keyboard for language selection.
    """
    keyboard = [
        [
            InlineKeyboardButton("فارسی", callback_data="lang_fa"),
            InlineKeyboardButton("English", callback_data="lang_en")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_cancel_keyboard(lang: str) -> ReplyKeyboardMarkup:
    """
    Returns a simple keyboard with a cancel button.
    """
    keyboard = [
        [loc.get_string("cancel_button", lang)]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
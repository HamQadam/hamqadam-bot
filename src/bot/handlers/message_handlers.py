# src/bot/handlers/message_handlers.py
import logging
from telegram import Update
from telegram.ext import ContextTypes, MessageHandler, filters
from src.localization.localization import loc
from src.config import DEFAULT_LANGUAGE
from src.bot.handlers.command_handlers import (
    login_command,
    about_us,
    say_hello,
    show_profile,
    logout_command
)
from src.bot.scenarios.start_scenario import change_language_command, start

logger = logging.getLogger(__name__)

async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles regular text messages and directs them to the correct handler based on the text.
    This acts as a fallback for reply keyboard buttons.
    """
    text = update.message.text
    lang = context.user_data.get("lang", DEFAULT_LANGUAGE)

    # Dictionary to map button texts to their corresponding command handler functions
    button_handlers = {
        loc.get_string("login_button", lang): login_command,
        loc.get_string("about_button", lang): about_us,
        loc.get_string("profile_button", lang): show_profile,
        loc.get_string("logout_button", lang): logout_command,
        loc.get_string("change_language_button", lang): change_language_command,
    }

    if text in button_handlers:
        # Call the corresponding command handler function
        await button_handlers[text](update, context)
        return

    # Fallback for unrecognized messages
    await update.message.reply_text(loc.get_string("default_message", lang=lang))


text_message_handler = MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message)
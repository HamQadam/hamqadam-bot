# src/bot/handlers/callback_handlers.py
from telegram import Update
from telegram.ext import ContextTypes, CallbackQueryHandler
from src.localization.localization import loc
from src.config import DEFAULT_LANGUAGE


async def handle_registration_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the click on the registration button.
    """
    query = update.callback_query
    await query.answer()

    user = query.from_user
    lang = user.language_code if user.language_code in loc.strings else DEFAULT_LANGUAGE

    # Here you would typically call your backend to register the user.
    # For now, we'll just simulate a success.
    registration_successful = True

    if registration_successful:
        response_text = loc.get_string("registration_success", lang=lang)
    else:
        response_text = loc.get_string("registration_failed", lang=lang)

    await query.edit_message_text(text=response_text)


# --- Callback Handler Instance ---
registration_handler = CallbackQueryHandler(handle_registration_callback, pattern="^register_user$")
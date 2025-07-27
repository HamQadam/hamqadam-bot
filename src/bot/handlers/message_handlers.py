# src/bot/handlers/message_handlers.py
from telegram import Update
from telegram.ext import ContextTypes, MessageHandler, filters
from src.localization.localization import loc
from src.config import DEFAULT_LANGUAGE


async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles regular text messages from the user based on their registration status.
    """
    user = update.effective_user
    lang = user.language_code if user.language_code in loc.strings else DEFAULT_LANGUAGE

    # Check if the user is registered from the state we saved earlier
    is_registered = context.user_data.get('is_registered', False)

    if is_registered:
        # If registered, echo their message back
        user_message = update.message.text
        response_text = loc.get_string("echo_reply", lang=lang, user_message=user_message)
    else:
        # If not registered, ask them to register first
        response_text = loc.get_string("please_register_first", lang=lang)

    await update.message.reply_text(response_text)


# --- Message Handler Instance ---
# This handler will respond to any text message that is not a command.
text_message_handler = MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message)
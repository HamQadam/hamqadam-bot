# src/bot/handlers/command_handlers.py
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from src.bot.keyboards import get_start_keyboard
from src.localization.localization import loc
from src.config import DEFAULT_LANGUAGE


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the /start command and displays the welcome message
    with a registration button.
    """
    user = update.effective_user
    lang = user.language_code if user.language_code in loc.strings else DEFAULT_LANGUAGE

    welcome_text = loc.get_string("welcome_message", lang=lang, name=user.first_name)
    reply_markup = get_start_keyboard(lang=lang)

    await update.message.reply_text(welcome_text, reply_markup=reply_markup)


async def say_hello(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the /start command and displays the welcome message
    with a registration button.
    """
    user = update.effective_user
    lang = user.language_code if user.language_code in loc.strings else DEFAULT_LANGUAGE

    hello_text = loc.get_string("hello_message", lang=lang, name=user.first_name)
    reply_markup = get_start_keyboard(lang=lang)

    await update.message.reply_text(hello_text, reply_markup=reply_markup)

# --- Command Handler Instance ---
start_handler = CommandHandler("start", start)
say_hello_handler = CommandHandler("hello", say_hello)

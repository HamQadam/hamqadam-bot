from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler, ConversationHandler, MessageHandler, filters
from src.bot.keyboards import get_start_keyboard
from src.localization.localization import loc
from src.config import DEFAULT_LANGUAGE

# --- Define Conversation States ---
LANGUAGE_SELECTION = 1
LANGUAGE_CHOICES = [
    ["فارسی", "English"]
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Start command: Asks the user to select a language if not already set.
    """
    # Check if a language has been set for the user
    if context.user_data.get("lang"):
        lang = context.user_data["lang"]
        user = update.effective_user
        welcome_text = loc.get_string("welcome_message", lang=lang, name=user.first_name)
        reply_markup = get_start_keyboard(lang=lang)
        await update.message.reply_text(welcome_text, reply_markup=reply_markup)
        return ConversationHandler.END

    # If language is not set, prompt the user to choose
    reply_markup_language = ReplyKeyboardMarkup(LANGUAGE_CHOICES, resize_keyboard=True, one_time_keyboard=True)
    await update.message.reply_text("لطفاً زبان خود را انتخاب کنید:\n Please choose your language:", reply_markup=reply_markup_language)
    return LANGUAGE_SELECTION

async def language_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the language selection and updates the user's data.
    """
    text = update.message.text
    if text=="فارسی":
        lang = "fa"
    elif text=="English":
        lang = "en"
    else:
        # Fallback to default if the language is not recognized
        lang = DEFAULT_LANGUAGE

    context.user_data["lang"] = lang
    user = update.effective_user
    welcome_text = loc.get_string("welcome_message", lang=lang, name=user.first_name)
    reply_markup = get_start_keyboard(lang=lang)
    await update.message.reply_text(welcome_text, reply_markup=reply_markup)
    return ConversationHandler.END


language_conversation_handler = ConversationHandler(
    entry_points=[CommandHandler("start", start)],
    states={
        LANGUAGE_SELECTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, language_selected)],
    },
    fallbacks=[],
)
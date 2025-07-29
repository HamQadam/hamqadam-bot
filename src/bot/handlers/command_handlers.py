# src/bot/handlers/command_handlers.py
from telegram import Update,ReplyKeyboardMarkup
from telegram.constants import ParseMode
from telegram.ext import ContextTypes, CommandHandler,ConversationHandler,MessageHandler,filters
from src.bot.keyboards import get_start_keyboard
from src.localization.localization import loc
from src.config import DEFAULT_LANGUAGE

LANGUAGE_SELECTION = 1
LANGUAGE_CHOICES = [
    ["فارسی", "English"]
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Start command: Ask user to select a language.
    """
    reply_markup_language = ReplyKeyboardMarkup(LANGUAGE_CHOICES, resize_keyboard=True, one_time_keyboard=True)
    await update.message.reply_text(":لطفاً زبان خود را انتخاب کنید \n Please choose your language:", reply_markup=reply_markup_language)

async def language_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if text=="فارسی":
        lang = "fa"
    elif text=="English":
        lang = "en"

    context.user_data["lang"] = lang
    user = update.effective_user
    welcome_text = loc.get_string("welcome_message", lang=lang, name=user.first_name)
    reply_markup = get_start_keyboard(lang=lang)
    await update.message.reply_text(welcome_text, reply_markup=reply_markup)
    return ConversationHandler.END

async def say_hello(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the /start command and displays the welcome message
    with a registration button. 
    """
    user = update.effective_user
    lang = context.user_data.get("lang", DEFAULT_LANGUAGE)

    hello_text = loc.get_string("hello_message", lang=lang, name=user.first_name)
    reply_markup = get_start_keyboard(lang=lang)

    await update.message.reply_text(hello_text, reply_markup=reply_markup)

async def show_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the /profile command. Fetches and displays user profile info
    if the user is registered.
    """
    user = update.effective_user
    lang = context.user_data.get("lang", DEFAULT_LANGUAGE)

    # Check if user is registered and has an auth token
    if not context.user_data.get('is_registered'):
        await update.message.reply_text(loc.get_string("not_registered_for_profile", lang=lang))
        return

    # Assuming profile data was stored during registration
    # Or you could fetch it again using the token if needed
    profile_data = context.user_data.get('profile')

    if profile_data:
        response_text = loc.get_string(
            "profile_details",
            lang=lang,
            user_id=profile_data.get("id", "N/A"),
            username=profile_data.get("username", user.username or "N/A"),
            name=profile_data.get("name", user.full_name)
        )
        await update.message.reply_text(response_text, parse_mode=ParseMode.MARKDOWN)
    else:
        # Fallback if profile data is missing for some reason
        await update.message.reply_text("Could not retrieve your profile information.")

async def about_us(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the /about command and displays the about us
    """
    user = update.effective_user
    lang = context.user_data.get("lang", DEFAULT_LANGUAGE)
    about_us_text = loc.get_string("about_us", lang=lang, name=user.first_name)
    reply_markup = get_start_keyboard(lang=lang)

    await update.message.reply_text(about_us_text, reply_markup=reply_markup)

async def test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the /about command and displays the about us
    """
    user = update.effective_user
    lang = user.language_code if user.language_code in loc.strings else DEFAULT_LANGUAGE
    about_us_text = loc.get_string("test_message", lang=lang, name=user.first_name)
    reply_markup = get_start_keyboard(lang=lang)

    await update.message.reply_text(about_us_text, reply_markup=reply_markup)


# --- Command Handler Instance ---
start_handler = CommandHandler("start", say_hello)
say_hello_handler = CommandHandler("hello", say_hello)
profile_handler = CommandHandler("profile", show_profile)
about_handler = CommandHandler("about", about_us)
test_handler = CommandHandler("test", about_us)



language_conversation_handler = ConversationHandler(
    entry_points=[CommandHandler("start", start)],
    states={
        LANGUAGE_SELECTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, language_selected)],
    },
    fallbacks=[],
)
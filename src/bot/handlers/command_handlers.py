# src/bot/handlers/command_handlers.py
import logging
from telegram import Update, ReplyKeyboardMarkup, ChatPermissions
from telegram.constants import ParseMode
from telegram.ext import ContextTypes, CommandHandler
from src.bot.keyboards import get_start_keyboard, get_registration_keyboard
from src.localization.localization import loc
from src.config import DEFAULT_LANGUAGE
from src.services.core_api_client import CoreAPIClient

# Initialize the API client
api_client = CoreAPIClient()
logger = logging.getLogger(__name__)


async def show_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the /profile command. Fetches and displays user profile info
    if the user is registered.
    """
    user = update.effective_user
    lang = context.user_data.get("lang", DEFAULT_LANGUAGE)
    auth_token = context.user_data.get('auth_token')

    # Check if user is registered and has an auth token
    if not auth_token:
        await update.message.reply_text(
            loc.get_string("not_registered_for_profile", lang=lang),
            reply_markup=get_registration_keyboard(lang)
        )
        return

    # Fetch profile data from the backend using the auth token
    profile_data_response = await api_client.get_my_profile(auth_token)

    if not profile_data_response.get("_api_error") and "user" in profile_data_response:
        profile_data = profile_data_response["user"]
        response_text = loc.get_string(
            "profile_details",
            lang=lang,
            user_id=profile_data.get("id", "N/A"),
            username=profile_data.get("email", user.username or "N/A"),  # Using email as username
            name=profile_data.get("fullName", user.full_name)
        )
        await update.message.reply_text(response_text, parse_mode=ParseMode.MARKDOWN)
    else:
        # Fallback if profile data is missing or API call failed
        await update.message.reply_text("Could not retrieve your profile information.")


async def login_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the /login command, which sends a one-time login link.
    """
    user = update.effective_user
    lang = context.user_data.get("lang", DEFAULT_LANGUAGE)

    # Check if user is already registered
    if context.user_data.get('is_registered'):
        await update.message.reply_text(loc.get_string("already_registered", lang=lang))
        return

    await update.message.reply_text(loc.get_string("processing_login", lang=lang))
    api_response = await api_client.start_telegram_connect(telegram_id=user.id)

    if not api_response.get("_api_error") and "loginUrl" in api_response:
        response_text = loc.get_string("login_link_message", lang=lang, login_url=api_response["loginUrl"])
    else:
        logger.error(f"Login failed for user {user.id}. API response: {api_response}")
        response_text = loc.get_string("login_failed", lang=lang)

    await update.message.reply_text(response_text)


async def logout_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Clears the user's session data to log them out.
    """
    lang = context.user_data.get("lang", DEFAULT_LANGUAGE)
    # Clear session data
    if 'auth_token' in context.user_data:
        del context.user_data['auth_token']
        context.user_data['is_registered'] = False
        await update.message.reply_text(loc.get_string("logout_success", lang=lang),
                                        reply_markup=get_start_keyboard(False, lang))
    else:
        await update.message.reply_text(loc.get_string("not_logged_in", lang=lang))


async def say_hello(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the /hello command and displays the hello message.
    """
    user = update.effective_user
    lang = context.user_data.get("lang", DEFAULT_LANGUAGE)
    hello_text = loc.get_string("hello_message", lang=lang, name=user.first_name)
    await update.message.reply_text(hello_text)


async def about_us(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the /about command and displays the about us
    """
    user = update.effective_user
    lang = context.user_data.get("lang", DEFAULT_LANGUAGE)
    about_us_text = loc.get_string("about_us", lang=lang, name=user.first_name)
    reply_markup = get_start_keyboard(context.user_data.get('is_registered', False), lang)
    await update.message.reply_text(about_us_text, reply_markup=reply_markup)

# The following "disruptive" handlers are commented out as requested.
# async def pin_command(update: Update, context: ContextTypes.DEFAULT_TYPE): ...
# async def mute_command(update: Update, context: ContextTypes.DEFAULT_TYPE): ...
# async def unmute_command(update: Update, context: ContextTypes.DEFAULT_TYPE): ...
# async def test(update: Update, context: ContextTypes.DEFAULT_TYPE): ...


# --- Command Handler Instance ---
say_hello_handler = CommandHandler("hello", say_hello)
profile_handler = CommandHandler("profile", show_profile)
about_handler = CommandHandler("about", about_us)
login_handler = CommandHandler("login", login_command)
logout_handler = CommandHandler("logout", logout_command)
# Handlers for disabled commands:
# pin_handler = CommandHandler("pin", pin_command)
# mute_handler = CommandHandler("mute", mute_command)
# unmute_handler = CommandHandler("unmute", unmute_command)
# test_handler = CommandHandler("test", test)
# src/bot/handlers/callback_handlers.py
import logging
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes, CallbackQueryHandler

from src.config import DEFAULT_LANGUAGE
from src.localization.localization import loc
from src.services.core_api_client import CoreAPIClient

# Initialize the API client
api_client = CoreAPIClient()
logger = logging.getLogger(__name__)


async def handle_registration_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the click on the registration button, calls the backend API to get a
    registration URL, and informs the user.
    """
    query = update.callback_query
    await query.answer()

    user = query.from_user
    lang = context.user_data.get("lang", user.language_code if user.language_code in loc.strings else DEFAULT_LANGUAGE)

    # Security check: Only allow this process in private chats.
    if update.effective_chat.type != 'private':
        # This message will be sent to the group, but without sensitive info
        await query.edit_message_text(loc.get_string("private_chat_required", lang))
        return

    # Show a processing message
    await query.edit_message_text(text=loc.get_string("processing_registration", lang=lang))

    # --- Call the new API Endpoint ---
    api_response = await api_client.start_telegram_register(
        telegram_id=user.id
    )

    if not api_response.get("_api_error") and "registerUrl" in api_response:
        # The API returned the registration URL, send it to the user
        response_text = loc.get_string("registration_link_message", lang=lang, register_url=api_response["registerUrl"])
        # If the API returns the auth token immediately after registration, store it.
        # This part depends on your backend implementation for the 'complete' endpoint.
        if "accessToken" in api_response:
            context.user_data['auth_token'] = api_response["accessToken"]
            context.user_data['is_registered'] = True
    else:
        logger.error(f"Registration failed for user {user.id}. API response: {api_response}")
        response_text = loc.get_string("registration_failed", lang=lang)

    await query.edit_message_text(text=response_text)


async def handle_login_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the click on the login button, calls the backend API to get a
    login URL, and informs the user.
    """
    query = update.callback_query
    await query.answer()

    user = query.from_user
    lang = context.user_data.get("lang", user.language_code if user.language_code in loc.strings else DEFAULT_LANGUAGE)

    # Security check: Only allow this process in private chats.
    if update.effective_chat.type != 'private':
        await query.edit_message_text(loc.get_string("private_chat_required", lang))
        return

    # Show a processing message
    await query.edit_message_text(text=loc.get_string("processing_login", lang=lang))

    api_response = await api_client.start_telegram_connect(telegram_id=user.id)

    if not api_response.get("_api_error") and "loginUrl" in api_response:
        response_text = loc.get_string("login_link_message", lang=lang, login_url=api_response["loginUrl"])
    else:
        logger.error(f"Login failed for user {user.id}. API response: {api_response}")
        response_text = loc.get_string("login_failed", lang=lang)

    await query.edit_message_text(text=response_text)


# --- Callback Handler Instances ---
# registration_handler = CallbackQueryHandler(handle_registration_callback, pattern="^register_user$")
login_handler = CallbackQueryHandler(handle_login_callback, pattern="^login_user$")
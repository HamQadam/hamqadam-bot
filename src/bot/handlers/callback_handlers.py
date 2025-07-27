# src/bot/handlers/callback_handlers.py
import logging
from telegram import Update
from telegram.ext import ContextTypes, CallbackQueryHandler

from src.config import DEFAULT_LANGUAGE
from src.localization.localization import loc
from src.services.core_api_client import CoreAPIClient

# Initialize the API client
api_client = CoreAPIClient()
logger = logging.getLogger(__name__)


async def handle_registration_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the click on the registration button, calls the backend API to register
    the user, and stores the auth token.
    """
    query = update.callback_query
    await query.answer()

    user = query.from_user
    lang = user.language_code if user.language_code in loc.strings else DEFAULT_LANGUAGE

    # Show a processing message
    await query.edit_message_text(text="Processing your registration...")

    # --- Real API Call Scenario ---
    api_response = await api_client.login_or_register_telegram_user(
        telegram_id=user.id,
        telegram_username=user.username
    )

    # Check if the API call was successful and returned a token
    if not api_response.get("_api_error") and "accessToken" in api_response:
        # Store essential data for future use
        context.user_data['is_registered'] = True
        context.user_data['auth_token'] = api_response["accessToken"]
        context.user_data['profile'] = api_response.get("user") # Assuming the API returns user info

        logger.info(f"User {user.id} registered successfully and received a token.")
        response_text = loc.get_string("registration_success", lang=lang)

    else:
        logger.error(f"Registration failed for user {user.id}. API response: {api_response}")
        response_text = loc.get_string("registration_failed", lang=lang)

    await query.edit_message_text(text=response_text)


# --- Callback Handler Instance ---
registration_handler = CallbackQueryHandler(handle_registration_callback, pattern="^register_user$")
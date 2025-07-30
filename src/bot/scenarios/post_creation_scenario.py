import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)

from src.localization.localization import loc
from src.services.core_api_client import CoreAPIClient
from telegram.ext import ContextTypes
from src.config import DEFAULT_LANGUAGE

# Initialize API client
api_client = CoreAPIClient()
logger = logging.getLogger(__name__)

# --- Define Conversation States ---
# Using integers for states is a common practice
TITLE, CONTENT, CONFIRMATION = range(3)


# --- Helper function for language ---
def get_lang(update: Update, context: ContextTypes.DEFAULT_TYPE) -> str:
    return context.user_data.get("lang") or update.effective_user.language_code or DEFAULT_LANGUAGE


# --- 1. Entry Point: Start the scenario ---
async def start_post_creation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Starts the post creation conversation and asks for a title."""
    lang = get_lang(update, context)
    await update.message.reply_text(
        loc.get_string("prompt_for_title", lang) + "\n\n" +
        loc.get_string("scenario_exit_message", lang)
    )
    return TITLE


# --- 2. Handle Title ---
async def handle_title(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Stores the title and asks for the content."""
    context.user_data['post_title'] = update.message.text
    lang = get_lang(update, context)
    await update.message.reply_text(loc.get_string("prompt_for_content", lang))
    return CONTENT


# --- 3. Handle Content & Ask for Confirmation ---
async def handle_content(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Stores the content, shows a summary, and asks for confirmation."""
    context.user_data['post_content'] = update.message.text
    lang = get_lang(update, context)

    title = context.user_data['post_title']
    content = context.user_data['post_content']

    # Create confirmation keyboard
    keyboard = [
        [
            InlineKeyboardButton(loc.get_string("confirm_button", lang), callback_data="confirm_post"),
            InlineKeyboardButton(loc.get_string("cancel_button", lang), callback_data="cancel_post"),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    # Show summary
    summary_text = loc.get_string("post_summary_confirmation", lang, title=title, content=content)
    await update.message.reply_text(summary_text, reply_markup=reply_markup, parse_mode=ParseMode.MARKDOWN)

    return CONFIRMATION


# --- 4. Handle Confirmation (Callback) ---
async def handle_confirmation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handles the user's confirmation (Yes/No) and submits the post."""
    query = update.callback_query
    await query.answer()
    lang = get_lang(update, context)

    if query.data == "confirm_post":
        # User confirmed, call the API
        auth_token = context.user_data.get("auth_token")
        if not auth_token:
            await query.edit_message_text("Authentication error. Please /start again.")
            return ConversationHandler.END

        post_data = {
            "title": context.user_data['post_title'],
            "contentBody": context.user_data['post_content'],
            "postType": "standard" # Or any other default
        }

        api_response = await api_client.create_post_draft(auth_token, post_data)

        if not api_response.get("_api_error"):
            await query.edit_message_text(loc.get_string("post_creation_success", lang))
        else:
            await query.edit_message_text(loc.get_string("post_creation_failed", lang))
            logger.error(f"Post creation API failed: {api_response}")

    else:
        # User canceled
        await query.edit_message_text(loc.get_string("post_creation_canceled", lang))

    # Clean up user_data
    for key in ['post_title', 'post_content']:
        if key in context.user_data:
            del context.user_data[key]

    return ConversationHandler.END


# --- 5. Fallback: Cancel the scenario ---
async def cancel_scenario(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancels and ends the conversation."""
    lang = get_lang(update, context)
    await update.message.reply_text(loc.get_string("post_creation_canceled", lang))
    # Clean up user_data
    for key in ['post_title', 'post_content']:
        if key in context.user_data:
            del context.user_data[key]
    return ConversationHandler.END


# --- Assemble the ConversationHandler ---
post_creation_handler = ConversationHandler(
    entry_points=[CommandHandler("newpost", start_post_creation)],
    states={
        TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_title)],
        CONTENT: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_content)],
        CONFIRMATION: [CallbackQueryHandler(handle_confirmation)],
    },
    fallbacks=[CommandHandler("cancel", cancel_scenario)],
)
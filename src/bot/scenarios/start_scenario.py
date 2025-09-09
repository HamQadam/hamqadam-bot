import logging
from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes, CommandHandler, ConversationHandler, CallbackQueryHandler, MessageHandler, \
    filters
from src.bot.keyboards import get_start_keyboard
from src.localization.localization import loc
from src.config import DEFAULT_LANGUAGE

# --- Define Conversation States ---
LANGUAGE_SELECTION = 1


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Start command: Asks the user to select a language if not already set.
    """
    # Security check: Only allow this command in private chats for security reasons.
    if update.effective_chat.type != 'private':
        lang = context.user_data.get("lang", DEFAULT_LANGUAGE)
        await update.message.reply_text(loc.get_string("private_chat_required", lang))
        return ConversationHandler.END

    user_lang = context.user_data.get("lang")
    if user_lang:
        # If language is set, send the main keyboard
        user = update.effective_user
        welcome_text = loc.get_string("welcome_message", lang=user_lang, name=user.first_name)
        is_registered = context.user_data.get('is_registered', False)
        reply_markup = get_start_keyboard(is_registered, user_lang)
        await update.message.reply_text(welcome_text, reply_markup=reply_markup)

        # Check if user is not registered and send the inline registration button
        if not is_registered:
            keyboard = [
                [
                    # InlineKeyboardButton(loc.get_string("register_button", user_lang), callback_data="register_user"),
                    InlineKeyboardButton(loc.get_string("login_button", user_lang), callback_data="login_user")
                ]
            ]
            await update.message.reply_text(loc.get_string("registration_prompt", user_lang),
                                            reply_markup=InlineKeyboardMarkup(keyboard))

        return ConversationHandler.END
    else:
        # Prompt the user to choose a language using an inline keyboard
        keyboard = [[
            InlineKeyboardButton("فارسی", callback_data="lang_fa"),
            InlineKeyboardButton("English", callback_data="lang_en")
        ]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "لطفاً زبان خود را انتخاب کنید:\n Please choose your language:",
            reply_markup=reply_markup
        )
        return LANGUAGE_SELECTION


async def change_language_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Allows the user to change their language at any time.
    """
    if update.effective_chat.type != 'private':
        lang = context.user_data.get("lang", DEFAULT_LANGUAGE)
        await update.message.reply_text(loc.get_string("private_chat_required", lang))
        return ConversationHandler.END

    keyboard = [[
        InlineKeyboardButton("فارسی", callback_data="lang_fa"),
        InlineKeyboardButton("English", callback_data="lang_en")
    ]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "لطفاً زبان خود را انتخاب کنید:\n Please choose your language:",
        reply_markup=reply_markup
    )
    return LANGUAGE_SELECTION


async def language_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the language selection from the inline keyboard.
    """
    query = update.callback_query
    await query.answer()

    lang_code = query.data.split("_")[1]
    context.user_data["lang"] = lang_code

    user = query.from_user
    welcome_text = loc.get_string("welcome_message", lang=lang_code, name=user.first_name)
    is_registered = context.user_data.get('is_registered', False)
    reply_markup = get_start_keyboard(is_registered, lang_code)

    # Edit the previous message to remove the inline keyboard
    await query.edit_message_reply_markup(reply_markup=None)

    # Send a new message with the welcome text and the new reply keyboard
    await update.effective_chat.send_message(text=welcome_text, reply_markup=reply_markup)

    # Send the registration button if the user is not registered
    if not is_registered:
        keyboard = [
            [
                # InlineKeyboardButton(loc.get_string("register_button", lang_code), callback_data="register_user"),
                InlineKeyboardButton(loc.get_string("login_button", lang_code), callback_data="login_user")
            ]
        ]
        await update.effective_chat.send_message(loc.get_string("registration_prompt", lang_code),
                                                 reply_markup=InlineKeyboardMarkup(keyboard))

    return ConversationHandler.END


# Add the 'change_language_command' as an entry point as well
language_conversation_handler = ConversationHandler(
    entry_points=[
        CommandHandler("start", start),
        CommandHandler("change_language", change_language_command),
        MessageHandler(filters.Regex(
            "^" + loc.get_string("change_language_button", "fa") + "$|^" + loc.get_string("change_language_button",
                                                                                          "en") + "$"),
                       change_language_command)
    ],
    states={
        LANGUAGE_SELECTION: [CallbackQueryHandler(language_selected, pattern="^lang_")],
    },
    fallbacks=[],
)
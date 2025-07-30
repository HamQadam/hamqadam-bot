# src/bot/handlers/message_handlers.py
from telegram import Update
from telegram.ext import ContextTypes, MessageHandler, filters
from src.localization.localization import loc
from src.config import DEFAULT_LANGUAGE

async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles regular text messages from the user based on their registration status.
    """
    # information:
    ## Check if the user is registered from the state we saved earlier
    is_registered = context.user_data.get('is_registered', False)
    user = update.effective_user
    lang = user.language_code if user.language_code in loc.strings else DEFAULT_LANGUAGE
    user_message: str = update.message.text.lower()
    register_state = "✅" if is_registered else "❌"

    # proces:
    ## Check user message and send a good answer
    ## If not defined just echo the message:

    ## option_1 :
    ### check for all reserved answers(when you add an option, change the number below)
    for _ in range(1):
        if loc.get_string(f"send{_}", lang=lang) in user_message:
            response_text = loc.get_string(f"reply{_}",
                                           lang=lang,
                                           name=context.user_data.get("name", user.full_name),
                                           register_state=register_state
                                           )
            await update.message.reply_text(response_text)
            return # break the proces

    ## option_2 : (echo)
    if is_registered:
        # If registered, echo their message back
        response_text = loc.get_string("echo_reply", lang=lang, user_message=user_message)
    else:
        # If not registered, ask them to register first
        response_text = loc.get_string("please_register_first", lang=lang)

    await update.message.reply_text(response_text)


# --- Message Handler Instance ---
# This handler will respond to any text message that is not a command.
text_message_handler = MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message)
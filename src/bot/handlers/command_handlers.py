# src/bot/handlers/command_handlers.py
from telegram import Update,ReplyKeyboardMarkup
from telegram.constants import ParseMode
from telegram.ext import ContextTypes, CommandHandler
from src.bot.keyboards import get_start_keyboard
from src.localization.localization import loc
from src.config import DEFAULT_LANGUAGE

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


async def pin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    user = update.effective_user
    lang = context.user_data.get("lang", DEFAULT_LANGUAGE)

    # just in groups or super groups
    if chat.type not in ["group", "supergroup"]:
        not_type_group = loc.get_string("check_type_group", lang=lang)
        await update.message.reply_text(not_type_group)
        return

    # checking reply message
    if not update.message.reply_to_message:
        not_reply = loc.get_string("check_reply", lang=lang)
        await update.message.reply_text(not_reply)
        return

    # checking admin
    chat_member = await chat.get_member(user.id)

    if chat_member.status == "creator":
        is_admin = True
    elif chat_member.status == "administrator":
        is_admin = getattr(chat_member, "can_pin_messages", False)
    else:
        is_admin = False

    if not is_admin:
        not_admin = loc.get_string("not_admin", lang=lang)
        await update.message.reply_text(not_admin)
        return
    
    try:
        await update.message.reply_to_message.pin()
    except Exception as e:
        pin_error = loc.get_string("pin_error", lang=lang,e=str(e))
        await update.message.reply_text(pin_error)



async def test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles the /about command and displays the about us
    """
    user = update.effective_user
    lang = context.user_data.get("lang", DEFAULT_LANGUAGE)
    about_us_text = loc.get_string("test_message", lang=lang, name=user.first_name)
    reply_markup = get_start_keyboard(lang=lang)

    await update.message.reply_text(about_us_text, reply_markup=reply_markup)


# --- Command Handler Instance ---
say_hello_handler = CommandHandler("hello", say_hello)
profile_handler = CommandHandler("profile", show_profile)
about_handler = CommandHandler("about", about_us)
pin_handler = CommandHandler("pin", pin_command)
test_handler = CommandHandler("test", test)
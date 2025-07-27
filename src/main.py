# import uvicorn
# import logging
# from typing import Union, Dict
#
# from telegram import Bot, Update
# from telegram.error import TelegramError
# from telegram.ext import Application, CommandHandler, ContextTypes
#
# from fastapi import FastAPI, HTTPException
# from pydantic import BaseModel
# from contextlib import asynccontextmanager
#
# # Bot entrypoint
# import asyncio
#
# from src import config
# from src.localization import localization as loc
# from src.services.core_api_client import api_client
#
# # Store users in memory (will be lost if the server restarts)
# known_users: Dict[int, Dict[str, Union[str, int]]] = {}
#
# # Language configuration
# CURRENT_LANG = getattr(config, 'DEFAULT_LANGUAGE', loc.DEFAULT_LANG)
#
# # Logging configuration
# logging.basicConfig(
#     format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
# )
# logger = logging.getLogger(__name__)
#
# # --- Bot Runner ---
# async def run_bot():
#     """
#     Run the Telegram bot in the background without closing the event loop.
#     """
#     application = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
#
#     application.add_handler(CommandHandler("start", start_command))
#     application.add_handler(CommandHandler("help", help_command))
#     application.add_handler(CommandHandler("me", me_command))
#     application.add_handler(CommandHandler("logout", logout_command))
#
#
#
#     logger.info("Bot is starting...")
#
#     await application.initialize()
#     await application.start()
#     await application.updater.start_polling()
#
# # --- Lifespan Event Handler ---
# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     # Start the bot in background
#     asyncio.create_task(run_bot())
#     yield  # App continues loading
#     # Optional: await application.stop() etc. here on shutdown
#
# # --- FastAPI App Initialization ---
# app = FastAPI(
#     title="Telegram Messenger API",
#     description="An API to send messages via a Telegram Bot.",
#     version="1.0.0",
#     lifespan=lifespan  # Use the lifespan context defined above
# )
#
#
# # Telegram bot instance
# bot = Bot(token=config.TELEGRAM_BOT_TOKEN)
#
# # Pydantic model for incoming message
# class MessagePayload(BaseModel):
#     chat_id: Union[int, str]
#     text: str
#
# @app.post("/send-message")
# async def send_message(payload: MessagePayload):
#     """
#     Sends a message to a specific Telegram chat using a chat_id or username.
#     - chat_id: Can be an integer (user ID) or a string starting with '@' (username).
#     - text: The content of the message to send.
#     """
#     try:
#         await bot.send_message(chat_id=payload.chat_id, text=payload.text)
#         return {"success": True, "message": f"Message sent to {payload.chat_id}"}
#     except TelegramError as e:
#         raise HTTPException(status_code=400, detail=f"Failed to send message: {e.message}")
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")
#
# @app.get("/users")
# async def get_users():
#     """
#     Returns a list of known users who have interacted with the bot.
#     """
#     return {"users": list(known_users.values())}
#
#
# # Telegram bot commands
#
# async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
#     user = update.effective_user
#     telegram_id = user.id
#     telegram_username = user.username
#
#     # Store user in memory for later access
#     known_users[telegram_id] = {
#         "chat_id": telegram_id,
#         "username": f"@{telegram_username}" if telegram_username else None,
#         "full_name": user.full_name,
#     }
#
#     logger.info(f"User {telegram_id} (@{telegram_username}) started the bot.")
#
#     api_login_response = await api_client.login_or_register_telegram_user(
#         telegram_id=telegram_id,
#         telegram_username=telegram_username
#     )
#
#     logger.info(f"API Login Response: {api_login_response}")
#
#     if isinstance(api_login_response, dict) and not api_login_response.get("_api_error"):
#         token = api_login_response.get("accessToken")
#         user_data_from_api = api_login_response.get("user")
#
#         if token and user_data_from_api and user_data_from_api.get("userId"):
#             context.user_data['auth_token'] = token
#             context.user_data['user_info'] = user_data_from_api
#
#             user_name_display = user.mention_html()
#             full_name_value = user_data_from_api.get("fullName")
#
#             if isinstance(full_name_value, str) and full_name_value.strip():
#                 user_name_display = full_name_value
#             elif isinstance(full_name_value, dict):
#                 user_name_display = full_name_value.get(CURRENT_LANG) or user.first_name
#
#             await update.message.reply_html(
#                 loc.get_string("welcome_registered", lang=CURRENT_LANG, user_mention=user_name_display)
#             )
#         else:
#             logger.error("Missing token or user data in API response.")
#             await update.message.reply_text(loc.get_string("login_data_incomplete_error", lang=CURRENT_LANG))
#     else:
#         error_detail = api_login_response.get("message", "Unknown API error.") if isinstance(api_login_response, dict) else "Invalid response"
#         logger.error(f"Login failed for user {telegram_id}: {error_detail}")
#         await update.message.reply_text(loc.get_string("login_failed", lang=CURRENT_LANG, error_details=error_detail))
#
#     await help_command(update, context)
#
# async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
#     await update.message.reply_text(loc.get_string("help_text", lang=CURRENT_LANG))
#
# async def logout_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
#     auth_token = context.user_data.get("auth_token")
#     if not auth_token:
#         await update.message.reply_text("You are not logged in.")
#         return
#
#     response = await api_client.logout_telegram_user(auth_token)
#     if not response.get("_api_error"):
#         context.user_data.clear()
#         await update.message.reply_text("You have been successfully logged out.")
#     else:
#         await update.message.reply_text("Logout failed. Please try again.")
#
# async def me_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
#     auth_token = context.user_data.get('auth_token')
#     if not auth_token:
#         await update.message.reply_text(loc.get_string("not_logged_in", lang=CURRENT_LANG))
#         return
#
#     profile_api_response = await api_client.get_my_profile(auth_token=auth_token)
#     logger.info(f"Profile response: {profile_api_response}")
#
#     if isinstance(profile_api_response, dict) and not profile_api_response.get("_api_error"):
#         user_profile_data = profile_api_response.get("user") or profile_api_response.get("data", {}).get("user") or profile_api_response
#         if user_profile_data.get("userId"):
#             context.user_data['full_profile'] = user_profile_data
#
#             full_name = user_profile_data.get("fullName")
#             if isinstance(full_name, dict):
#                 full_name = full_name.get(CURRENT_LANG, "N/A")
#             elif not full_name:
#                 full_name = update.effective_user.full_name
#
#             profile_text_title = loc.get_string("user_profile_info_title", lang=CURRENT_LANG)
#             profile_text_details = loc.get_string(
#                 "user_profile_info",
#                 lang=CURRENT_LANG,
#                 userId=user_profile_data.get("userId", "N/A"),
#                 fullName=full_name,
#                 telegramUsername=user_profile_data.get("telegramUsername", "N/A"),
#                 accountStatus=user_profile_data.get("accountStatus", "N/A")
#             )
#             await update.message.reply_text(f"{profile_text_title}\n{profile_text_details}")
#         else:
#             await update.message.reply_text(loc.get_string("profile_fetch_error", lang=CURRENT_LANG))
#     else:
#         error_detail = profile_api_response.get("message", "Failed to fetch profile.") if isinstance(profile_api_response, dict) else "Unknown error"
#         await update.message.reply_text(loc.get_string("profile_fetch_error", lang=CURRENT_LANG))
#
#
# # Run FastAPI if executed directly
# if __name__ == "__main__":
#     uvicorn.run(app, host="0.0.0.0", port=8000)
#     main()



# main.py

import uvicorn
from fastapi import FastAPI
from telegram.ext import Application

import config
# وارد کردن هندلرها
from bot.handlers.command_handlers import start_handler
from bot.handlers.callback_handlers import registration_handler
# وارد کردن روتر API
from api.routes import api_router

# ۱. راه‌اندازی FastAPI
app = FastAPI(title="Telegram Bot Service")
app.include_router(api_router, prefix="/api", tags=["Notifications"])

# ۲. راه‌اندازی بات تلگرام
telegram_app = Application.builder().token(config.BOT_TOKEN).build()

# ۳. ثبت کردن هندلرها در بات
telegram_app.add_handler(start_handler)
telegram_app.add_handler(registration_handler)

# ۴. یکپارچه‌سازی و اجرای همزمان
@app.on_event("startup")
async def startup_event():
    """در زمان استارت آپ، نمونه بات را در state فست‌اپی قرار داده و بات را اجرا کن."""
    app.state.telegram_app = telegram_app
    await telegram_app.initialize()
    await telegram_app.start()
    await telegram_app.updater.start_polling()

@app.on_event("shutdown")
async def shutdown_event():
    """در زمان خاموش شدن، بات را متوقف کن."""
    await telegram_app.updater.stop()
    await telegram_app.stop()
    await telegram_app.shutdown()


# برای اجرای مستقیم فایل (اختیاری)
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
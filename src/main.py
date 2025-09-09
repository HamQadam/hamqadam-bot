import logging
import uvicorn
from fastapi import FastAPI
from telegram.ext import Application, PicklePersistence
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from src import config

# Import handlers
from src.bot.handlers.command_handlers import (
    profile_handler,
    say_hello_handler,
    about_handler,
    login_handler as command_login_handler,  # Renamed to avoid conflict
    logout_handler
)
from src.bot.handlers.callback_handlers import (
    # registration_handler as callback_registration_handler,
    login_handler as callback_login_handler,
)
from src.bot.handlers.message_handlers import text_message_handler
from src.bot.scenarios.start_scenario import language_conversation_handler
from src.bot.scenarios.post_creation_scenario import post_creation_handler

from src.api.routes import api_router

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=config.LOGGING_LEVEL,
)
logger = logging.getLogger(__name__)


async def lifespan(app: FastAPI):

    persistence = PicklePersistence(filepath="bot_persistence.pkl")


    telegram_app = (Application.builder()
                    .token(config.BOT_TOKEN)
                    .persistence(persistence)
                    .build())

    # --- Register Handlers ---
    # Conversation Handlers must be added first
    telegram_app.add_handler(language_conversation_handler)
    telegram_app.add_handler(post_creation_handler)

    # Command Handlers for explicit user commands like /start, /login
    telegram_app.add_handler(profile_handler)
    telegram_app.add_handler(command_login_handler)
    telegram_app.add_handler(logout_handler)
    telegram_app.add_handler(say_hello_handler)
    telegram_app.add_handler(about_handler)

    # Callback Query Handlers (for inline buttons)
    # telegram_app.add_handler(callback_registration_handler)
    telegram_app.add_handler(callback_login_handler)

    # The text message handler must be last to act as a fallback for reply keyboard buttons
    telegram_app.add_handler(text_message_handler)

    # --- Disabled Handlers as per request ---
    # The following handlers are commented out to focus on core functionality.
    # telegram_app.add_handler(say_hello_handler) # Replaced by the start conversation
    # telegram_app.add_handler(pin_handler)
    # telegram_app.add_handler(test_handler)
    # telegram_app.add_handler(mute_handler)
    # telegram_app.add_handler(unmute_handler)

    app.state.telegram_app = telegram_app
    await telegram_app.initialize()
    await telegram_app.start()
    await telegram_app.updater.start_polling()
    logger.info("Telegram bot has started.")
    yield
    logger.info("Application shutting down...")
    await telegram_app.updater.stop()
    await telegram_app.stop()
    await telegram_app.shutdown()
    logger.info("Telegram bot has been shut down.")


app = FastAPI(title="Telegram Bot Service", version="1.0.0", lifespan=lifespan)
app.include_router(api_router, prefix="/api", tags=["Notifications"])

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
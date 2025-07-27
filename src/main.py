# src/main.py
import logging
import uvicorn
from fastapi import FastAPI
from telegram.ext import Application
from src import config
from src.bot.handlers.command_handlers import start_handler
from src.bot.handlers.command_handlers import say_hello_handler
from src.bot.handlers.callback_handlers import registration_handler
from src.api.routes import api_router

# --- Logging Configuration ---
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=config.LOGGING_LEVEL,
)
logger = logging.getLogger(__name__)


# --- Lifespan Management for Application Startup/Shutdown ---
async def lifespan(app: FastAPI):
    """
    Handles startup and shutdown events for the application.
    """
    # --- Startup ---
    logger.info("Application starting up...")
    telegram_app = Application.builder().token(config.BOT_TOKEN).build()

    # Register handlers
    telegram_app.add_handler(start_handler)
    telegram_app.add_handler(say_hello_handler)
    telegram_app.add_handler(registration_handler)

    # Store the application instance in the app state
    app.state.telegram_app = telegram_app

    await telegram_app.initialize()
    await telegram_app.start()
    await telegram_app.updater.start_polling()
    logger.info("Telegram bot has started.")

    yield

    # --- Shutdown ---
    logger.info("Application shutting down...")
    await telegram_app.updater.stop()
    await telegram_app.stop()
    await telegram_app.shutdown()
    logger.info("Telegram bot has been shut down.")


# --- FastAPI Application Initialization ---
app = FastAPI(
    title="Telegram Bot Service with FastAPI",
    version="1.0.0",
    lifespan=lifespan
)

# --- Include API Router ---
app.include_router(api_router, prefix="/api", tags=["Notifications"])


# --- Main Entry Point for Running the Application ---
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
import logging
import httpx
from typing import Optional, Dict, Any

from telegram.ext import Application

from src.config import CORE_API_URL

logger = logging.getLogger(__name__)

# Base URL for the Core API, including the version prefix
CORE_API_BASE_URL = CORE_API_URL + "/api/v1"

# API Endpoints for the telegram integration on the backend
TELEGRAM_LOGIN_START_ENDPOINT = f"{CORE_API_BASE_URL}/auth/telegram/login/start"
TELEGRAM_CONNECT_START_ENDPOINT = f"{CORE_API_BASE_URL}/auth/telegram/connect/start"
TELEGRAM_REGISTER_START_ENDPOINT = f"{CORE_API_BASE_URL}/auth/telegram/register/start"


async def log_request_details(request: httpx.Request):
    """Logs the details of an outgoing HTTPX request."""
    logger.info(f"Outgoing HTTPX Request:")
    logger.info(f"Method: {request.method}")
    logger.info(f"URL: {request.url}")
    logger.info(f"Headers: {request.headers}")
    if request.content:
        content_to_log = request.content
        if isinstance(content_to_log, bytes):
            try:
                content_to_log = content_to_log.decode('utf-8', errors='replace')
            except UnicodeDecodeError:
                content_to_log = "[binary content]"
        logger.info(f"Body: {content_to_log}")


class CoreAPIClient:
    """A client to interact with the backend Core API."""

    async def start_telegram_connect(self, telegram_id: int) -> Dict[str, Any] :
        """
        Initiates the login process from Telegram by requesting a one-time login URL.

        Args:
            telegram_id: The unique Telegram user ID.
        Returns:
            A dictionary containing the login URL or an API error.
        """
        payload = {"chatId": str(telegram_id)}
        try:
            async with httpx.AsyncClient(event_hooks={'request': [log_request_details]}) as client:
                response = await client.post(TELEGRAM_CONNECT_START_ENDPOINT, json=payload)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error (start login): {e.response.status_code} - {e.response.text[:500]}")
            return {"_api_error": True, "status_code": e.response.status_code,
                    "message": f"Core API HTTP error: {e.response.status_code}", "error_detail": e.response.text[:500]}
        except httpx.RequestError as e:
            logger.error(f"Request error (start login): {e}")
            return {"_api_error": True, "message": "Core API request error. Is Core service running?",
                    "error_detail": str(e)}
        except Exception as e:
            logger.exception("Unexpected error during API call (start login):")
            return {"_api_error": True, "message": "An unexpected error occurred.", "error_detail": str(e)}

    async def start_telegram_login(self, telegram_id: int) -> Dict[str, Any]:
        """
        Initiates the login process from Telegram by requesting a one-time login URL.

        Args:
            telegram_id: The unique Telegram user ID.
        Returns:
            A dictionary containing the login URL or an API error.
        """
        payload = {"chatId": str(telegram_id)}
        try:
            async with httpx.AsyncClient(event_hooks={'request': [log_request_details]}) as client:
                response = await client.post(TELEGRAM_LOGIN_START_ENDPOINT, json=payload)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error (start login): {e.response.status_code} - {e.response.text[:500]}")
            return {"_api_error": True, "status_code": e.response.status_code,
                    "message": f"Core API HTTP error: {e.response.status_code}", "error_detail": e.response.text[:500]}
        except httpx.RequestError as e:
            logger.error(f"Request error (start login): {e}")
            return {"_api_error": True, "message": "Core API request error. Is Core service running?",
                    "error_detail": str(e)}
        except Exception as e:
            logger.exception("Unexpected error during API call (start login):")
            return {"_api_error": True, "message": "An unexpected error occurred.", "error_detail": str(e)}

    async def start_telegram_register(self, telegram_id: int) -> Dict[str, Any]:
        """
        Initiates the registration process from Telegram by requesting a one-time registration URL.

        Args:
            telegram_id: The unique Telegram user ID.
        Returns:
            A dictionary containing the registration URL or an API error.
        """
        payload = {"chatId": str(telegram_id)}
        try:
            async with httpx.AsyncClient(event_hooks={'request': [log_request_details]}) as client:
                response = await client.post(TELEGRAM_REGISTER_START_ENDPOINT, json=payload)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error (start register): {e.response.status_code} - {e.response.text[:500]}")
            return {"_api_error": True, "status_code": e.response.status_code,
                    "message": f"Core API HTTP error: {e.response.status_code}", "error_detail": e.response.text[:500]}
        except httpx.RequestError as e:
            logger.error(f"Request error (start register): {e}")
            return {"_api_error": True, "message": "Core API request error. Is Core service running?",
                    "error_detail": str(e)}
        except Exception as e:
            logger.exception("Unexpected error during API call (start register):")
            return {"_api_error": True, "message": "An unexpected error occurred.", "error_detail": str(e)}

    # Existing methods like get_my_profile and create_post_draft are not included here for brevity, as they were correct.
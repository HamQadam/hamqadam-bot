# src/api/routes.py
from fastapi import APIRouter, Request, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional # Use 'Optional' for Python 3.9 compatibility
from src.api.security import verify_api_key
from src.localization.localization import loc
from src.bot.keyboards import get_start_keyboard
from telegram.ext import Application

# --- Pydantic Models for Input Data ---

class NotificationPayload(BaseModel):
    """Payload for simple text notifications."""
    chat_id: str
    message: str

class SendMessagePayload(BaseModel):
    """Payload for sending text messages with rich formatting and reply."""
    chat_id: str
    message: str
    reply_to_message_id: Optional[int] = None
    parse_mode: Optional[str] = None # e.g., "MarkdownV2", "HTML"

class SendPhotoPayload(BaseModel):
    """Payload for sending a photo."""
    chat_id: str
    photo_url: str
    caption: Optional[str] = None
    reply_to_message_id: Optional[int] = None

class SendVideoPayload(BaseModel):
    """Payload for sending a video."""
    chat_id: str
    video_url: str
    caption: Optional[str] = None
    reply_to_message_id: Optional[int] = None

class ForwardMessagePayload(BaseModel):
    """Payload for forwarding a message."""
    from_chat_id: str
    message_id: int
    to_chat_id: str


# --- Pydantic Models for Input Data ---
class LoginNotificationPayload(BaseModel):
    """Payload for a login notification."""
    chat_id: str
    access_token: str

# --- API Router ---
api_router = APIRouter()


@api_router.post("/notify", dependencies=[Depends(verify_api_key)])
async def send_notification(payload: NotificationPayload, request: Request):
    """
    An endpoint to send simple text notifications, callable by other services.
    This endpoint is protected by an API Key.
    """
    telegram_app = request.app.state.telegram_app
    await telegram_app.bot.send_message(
        chat_id=payload.chat_id,
        text=payload.message
    )
    return {"status": "success", "message_sent_to": payload.chat_id}

@api_router.post("/messages/send", dependencies=[Depends(verify_api_key)])
async def send_telegram_message(payload: SendMessagePayload, request: Request):
    """Sends a text message with optional rich formatting and reply."""
    telegram_app = request.app.state.telegram_app
    await telegram_app.bot.send_message(
        chat_id=payload.chat_id,
        text=payload.message,
        reply_to_message_id=payload.reply_to_message_id,
        parse_mode=payload.parse_mode
    )
    return {"status": "success", "message_sent_to": payload.chat_id}

@api_router.post("/messages/send_photo", dependencies=[Depends(verify_api_key)])
async def send_telegram_photo(payload: SendPhotoPayload, request: Request):
    """Sends a photo with an optional caption and reply."""
    telegram_app = request.app.state.telegram_app
    await telegram_app.bot.send_photo(
        chat_id=payload.chat_id,
        photo=payload.photo_url,
        caption=payload.caption,
        reply_to_message_id=payload.reply_to_message_id
    )
    return {"status": "success", "message_sent_to": payload.chat_id}

@api_router.post("/messages/send_video", dependencies=[Depends(verify_api_key)])
async def send_telegram_video(payload: SendVideoPayload, request: Request):
    """Sends a video with an optional caption and reply."""
    telegram_app = request.app.state.telegram_app
    await telegram_app.bot.send_video(
        chat_id=payload.chat_id,
        video=payload.video_url,
        caption=payload.caption,
        reply_to_message_id=payload.reply_to_message_id
    )
    return {"status": "success", "message_sent_to": payload.chat_id}

@api_router.post("/messages/forward", dependencies=[Depends(verify_api_key)])
async def forward_telegram_message(payload: ForwardMessagePayload, request: Request):
    """Forwards any message type from one chat to another."""
    telegram_app = request.app.state.telegram_app
    await telegram_app.bot.forward_message(
        chat_id=payload.to_chat_id,
        from_chat_id=payload.from_chat_id,
        message_id=payload.message_id
    )
    return {"status": "success", "message_forwarded_to": payload.to_chat_id}

@api_router.post("/notify/login", dependencies=[Depends(verify_api_key)])
async def handle_login_notification(payload: LoginNotificationPayload, request: Request):
    """
    Receives a login/register notification from the web backend and notifies the user.
    Uses the persistence layer to correctly update user_data.
    """
    telegram_app: Application = request.app.state.telegram_app
    chat_id = int(payload.chat_id)

    try:
        # --- CORRECT WAY TO UPDATE USER_DATA ---

        # 1. Get the current user data (or an empty dict if none exists)
        # We get a copy to avoid trying to modify the read-only view.
        current_data = telegram_app.user_data.get(chat_id, {})
        updated_data = current_data.copy()

        # 2. Modify the copied dictionary
        updated_data['is_authenticated'] = True
        updated_data['auth_token'] = payload.access_token

        # 3. Persist the entire updated dictionary back using the persistence layer
        await telegram_app.persistence.update_user_data(
            user_id=chat_id,
            data=updated_data
        )

        # -----------------------------------------

        # Get user's language or use a default
        lang = updated_data.get("lang", "fa")

        # Send a confirmation message to the user with the new keyboard
        message = loc.get_string("web_login_successful", lang)

        await telegram_app.bot.send_message(
            chat_id=chat_id,
            text=message,
            reply_markup=get_start_keyboard(is_registered=True, lang=lang)
        )
        return {"status": "success", "message": "Notification sent and user state updated."}
    except Exception as e:
        # It's good practice to log the actual exception for debugging
        print(f"Error handling login notification for chat_id {chat_id}: {e}")
        return {"status": "error", "message": f"Failed to handle notification: {e}"}

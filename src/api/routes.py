# src/api/routes.py
from fastapi import APIRouter, Request, Depends
from pydantic import BaseModel
from src.api.security import verify_api_key

# --- Pydantic Model for Input Data ---
class NotificationPayload(BaseModel):
    chat_id: int
    message: str

# --- API Router ---
api_router = APIRouter()


@api_router.post("/notify", dependencies=[Depends(verify_api_key)])
async def send_notification(payload: NotificationPayload, request: Request):
    """
    An endpoint to send notifications, callable by other services.
    This endpoint is protected by an API Key.
    """
    telegram_app = request.app.state.telegram_app

    await telegram_app.bot.send_message(
        chat_id=payload.chat_id,
        text=payload.message
    )

    return {"status": "success", "message_sent_to": payload.chat_id}


@api_router.post("/notify-2", dependencies=[Depends(verify_api_key)])
async def send_notification(payload: NotificationPayload, request: Request):
    """
    An endpoint to send notifications, callable by other services.
    This endpoint is protected by an API Key.
    """
    telegram_app = request.app.state.telegram_app

    await telegram_app.bot.send_message(
        chat_id=payload.chat_id,
        text=payload.message
    )

    return {"status": "success", "message_sent_to": payload.chat_id}
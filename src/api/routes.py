# api/routes.py

from fastapi import APIRouter, Request, Depends
from pydantic import BaseModel
from security import verify_api_key


# مدل داده ورودی از سمت Spring
class NotificationPayload(BaseModel):
    chat_id: int
    message: str


# ساخت یک روتر که بعدا به اپ اصلی اضافه می‌شود
api_router = APIRouter()


@api_router.post("/notify", dependencies=[Depends(verify_api_key)])
async def send_notification(payload: NotificationPayload, request: Request):
    """
    ایندپوینتی برای ارسال نوتیفیکیشن که توسط Spring فراخوانی می‌شود.
    این ایندپوینت با API Key محافظت شده است.
    """
    # دسترسی به نمونه بات که در main.py در state برنامه ذخیره شده
    telegram_app = request.app.state.telegram_app

    await telegram_app.bot.send_message(
        chat_id=payload.chat_id,
        text=payload.message
    )

    return {"status": "success", "message_sent_to": payload.chat_id}
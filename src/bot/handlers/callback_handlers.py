# bot/handlers/callback_handlers.py

from telegram import Update
from telegram.ext import ContextTypes, CallbackQueryHandler

# وارد کردن کلاینت Spring
from services.spring_client import register_user_in_spring


async def handle_registration_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """رسیدگی به کلیک روی دکمه ثبت‌نام."""
    query = update.callback_query
    await query.answer()  # برای اینکه علامت ساعت شنی روی دکمه از بین برود

    user = query.from_user

    # فراخوانی تابع برای ثبت‌نام کاربر در بکند
    success = await register_user_in_spring(
        user_id=user.id,
        first_name=user.first_name,
        last_name=user.last_name
    )

    if success:
        response_text = "ثبت‌نام شما با موفقیت انجام شد!"
    else:
        response_text = "خطایی در ثبت‌نام رخ داد. لطفا دوباره تلاش کنید."

    # ویرایش پیام اصلی و حذف دکمه‌ها
    await query.edit_message_text(text=response_text)


# ساخت یک نمونه از CallbackQueryHandler
# pattern="^register_user$" یعنی فقط به callback_data هایی که دقیقا "register_user" هستند واکنش نشان بده
registration_handler = CallbackQueryHandler(handle_registration_callback, pattern="^register_user$")
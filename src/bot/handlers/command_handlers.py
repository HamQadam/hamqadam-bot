# bot/handlers/command_handlers.py

from telegram import Update
from telegram.ext import ContextTypes, CommandHandler

# وارد کردن کیبورد از فایل مربوطه
from bot.keyboards import get_start_keyboard


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """پاسخ به دستور /start و نمایش دکمه ثبت‌نام."""
    user = update.effective_user
    welcome_text = f"سلام {user.first_name} عزیز! 👋\nبه ربات ما خوش آمدی. برای شروع لطفا ثبت‌نام کن."

    # دریافت کیبورد از فایل keyboards.py
    reply_markup = get_start_keyboard()

    await update.message.reply_text(welcome_text, reply_markup=reply_markup)


# ساخت یک نمونه از CommandHandler
start_handler = CommandHandler("start", start)
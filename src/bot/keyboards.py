# bot/keyboards.py

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def get_start_keyboard():
    """کیبورد اولیه شامل دکمه ثبت‌نام را برمی‌گرداند."""

    keyboard = [
        [
            # متن دکمه می‌تواند از فایل زبان خوانده شود
            # callback_data یک رشته منحصر به فرد است که با کلیک کاربر ارسال می‌شود
            InlineKeyboardButton("✅ ثبت نام", callback_data="register_user")
        ]
    ]

    return InlineKeyboardMarkup(keyboard)
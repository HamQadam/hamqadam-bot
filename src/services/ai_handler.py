import os
import google.generativeai as genai
from dotenv import load_dotenv

# بارگذاری متغیرهای محیطی از فایل .env
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# کلید API جمینای را از متغیرهای محیطی بخوان
if not GEMINI_API_KEY:
    # اگر کلید پیدا نشد، یک خطا ایجاد کن تا برنامه متوقف شود
    raise ValueError("کلید API جمینای (GEMINI_API_KEY) در فایل .env پیدا نشد.")

# پیکربندی کتابخانه جمینای با کلید API
genai.configure(api_key=GEMINI_API_KEY)

# خلاصه‌ای از اطلاعات و شخصیت ربات که از فایل‌های JSON شما استخراج شده است
# این به هوش مصنوعی کمک می‌کند تا خودش و کاری که انجام می‌دهد را بشناسد
BOT_CONTEXT_SUMMARY = """
من یک ربات تلگرامی به نام «همقدم» هستم. هدف من همراهی کاربران برای رشد فردی، آموزش و زندگی بهتر است.
شخصیت من دوستانه، صمیمی و حمایت‌گر است.
کارهایی که می‌توانم انجام دهم شامل موارد زیر است:
- ثبت‌نام و ورود کاربران.
- نمایش پروفایل کاربری.
- ایجاد پست‌های جدید توسط کاربران.
- ارائه اطلاعات «درباره ما».

پیام خوشامدگویی من این است: "سلام {name} عزیز! 👋 به ربات ما خوش آمدی."
پیام «درباره ما» من این است: "سلام🌱 ما «همقدم» هستیم؛ یه همراه ساده و صمیمی برای رشد فردی، آموزش، و زندگی بهتر. اینجا تنها نیستی، ما قدم‌به‌قدم کنارتیم. 🤝"
"""


async def generate_creative_response(user_message: str) -> str:
    """
    با استفاده از Gemini یک پاسخ خلاقانه و مرتبط با شخصیت ربات تولید می‌کند.
    """
    # --- پرامپت دقیق برای هوش مصنوعی ---
    prompt = f"""
    You are 'HamGhadam' (همقدم), a friendly and supportive Telegram bot companion for personal growth.
    Your personality is warm, encouraging, and a bit philosophical.
    Here is a summary of your capabilities and personality:
    ---
    {BOT_CONTEXT_SUMMARY}
    ---
    A user has sent you a message that you don't recognize as a standard command.
    The user's message is in Persian: "{user_message}"

    Your task is to:
    1.  Analyze the user's message.
    2.  Respond in a way that is helpful, creative, and aligned with your 'HamGhadam' personality.
    3.  You can offer encouragement, a thoughtful question, or a creative perspective related to their message.
    4.  Your entire response MUST be in Persian.
    5.  Do not offer to perform actions you cannot do (like setting reminders if it's not a feature). Just talk to them.
    6.  Keep the response concise and suitable for a chat.
    """

    try:
        # انتخاب مدل هوش مصنوعی
        model = genai.GenerativeModel('gemini-1.5-flash')

        # ارسال پرامپت و دریافت نتیجه به صورت ناهمزمان
        result = await model.generate_content_async(prompt)

        # برگرداندن متن پاسخ
        return result.text.strip()

    except Exception as e:
        # در صورت بروز خطا در ارتباط با API
        print(f"خطا در ارتباط با Gemini API: {e}")
        # یک پاسخ عمومی و دوستانه برای خطا برمی‌گردانیم
        # return "ذهنم کمی آشفته است و نتوانستم پاسخی پیدا کنم. می‌توانیم در مورد چیز دیگری صحبت کنیم؟"
        return f"خطا در ارتباط با Gemini API: {e}"
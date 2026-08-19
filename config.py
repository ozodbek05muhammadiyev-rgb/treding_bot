import os

# ============================================
# BU YERGA O'Z KALITLARINGIZNI KIRITING
# Railway.app'da esa bularni "Environment Variables" sifatida kiritasiz,
# shunda kodni ochiq joyga qo'yish (masalan GitHub) xavfsiz bo'ladi.
# ============================================

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "BOTFATHER_DAN_OLGAN_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "SIGNAL_YUBORILADIGAN_CHAT_ID")

TWELVEDATA_API_KEY = os.getenv("TWELVEDATA_API_KEY", "twelvedata.com dan olingan bepul kalit")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "Google AI Studio dan olingan Gemini kalit")

# Ixtiyoriy: yangiliklar/sentiment uchun (bo'sh qoldirsangiz ham bot ishlayveradi,
# faqat yangiliklar qismisiz tahlil qiladi)
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")

# Qaysi juftliklar kuzatiladi (TwelveData formatida)
SYMBOLS = {
    "XAU/USD": "Oltin",
    "XAG/USD": "Kumush",
}

# Signal necha daqiqada bir yuborilsin
CHECK_INTERVAL_MINUTES = 10

# Texnik indikator sozlamalari
RSI_PERIOD = 14
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9
MA_SHORT = 20
MA_LONG = 50

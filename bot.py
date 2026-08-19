"""
XAU/USD va XAG/USD uchun avtomatik signal Telegram bot.
Har CHECK_INTERVAL_MINUTES daqiqada narxni tekshiradi va signal yuboradi.

Ishga tushirish: python bot.py
"""

import asyncio
import logging
from datetime import datetime

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import (
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHAT_ID,
    SYMBOLS,
    CHECK_INTERVAL_MINUTES,
)
from price_fetcher import get_price_history
from indicators import analyze
from news_fetcher import get_recent_headlines
from ai_analysis import generate_signal_text

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=TELEGRAM_BOT_TOKEN)
dp = Dispatcher()


async def build_signal_for_symbol(symbol: str, name: str) -> str:
    df = get_price_history(symbol, interval="5min", outputsize=100)
    analysis = analyze(df)
    analysis["symbol"] = symbol
    headlines = get_recent_headlines()
    text = generate_signal_text(name, analysis, headlines)
    return text


async def send_all_signals():
    """Barcha kuzatilayotgan juftliklar uchun signal yaratib, Telegramga yuboradi."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    for symbol, name in SYMBOLS.items():
        try:
            text = await build_signal_for_symbol(symbol, name)
            message = f"📊 {now}\n\n{text}"
            await bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=message)
            logger.info(f"Signal yuborildi: {symbol}")
        except Exception as e:
            logger.error(f"{symbol} uchun signal yaratishda xato: {e}")
            try:
                await bot.send_message(
                    chat_id=TELEGRAM_CHAT_ID,
                    text=f"⚠️ {name} ({symbol}) uchun signal olishda xatolik yuz berdi. Keyingi tekshiruvda qayta urinamiz.",
                )
            except Exception:
                pass


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Salom! Men XAU/USD (oltin) va XAG/USD (kumush) uchun avtomatik "
        f"texnik+AI signal botiman. Har {CHECK_INTERVAL_MINUTES} daqiqada signal yuboraman.\n\n"
        "Buyruqlar:\n"
        "/signal — hozirgi signalni darhol ko'rish\n\n"
        "Eslatma: bu moliyaviy maslahat emas, faqat texnik tahlil vositasi."
    )


@dp.message(Command("signal"))
async def cmd_signal(message: types.Message):
    await message.answer("Tahlil qilinmoqda, biroz kuting...")
    for symbol, name in SYMBOLS.items():
        try:
            text = await build_signal_for_symbol(symbol, name)
            await message.answer(text)
        except Exception as e:
            await message.answer(f"⚠️ {name} uchun xatolik: {e}")


async def main():
    scheduler = AsyncIOScheduler()
    scheduler.add_job(send_all_signals, "interval", minutes=CHECK_INTERVAL_MINUTES)
    scheduler.start()

    logger.info("Bot ishga tushdi.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

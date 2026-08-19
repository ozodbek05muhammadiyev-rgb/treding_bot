"""
Texnik indikatorlar + yangiliklar sarlavhalarini Gemini AI'ga beradi,
u esa tushunarli, o'zbek tilida signal matnini yozadi.

MUHIM: Bu AI faqat mavjud ma'lumotlarni birlashtirib sharh yozadi.
Kelajakni 100% aniqlik bilan bashorat qila olmaydi — buni foydalanuvchiga
xabarda ham eslatib turamiz.
"""

import requests
from config import GEMINI_API_KEY

GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"


def generate_signal_text(symbol_name: str, analysis: dict, headlines: list) -> str:
    news_block = "\n".join(f"- {h}" for h in headlines) if headlines else "(yangiliklar mavjud emas)"

    prompt = f"""
Sen moliyaviy tahlilchi yordamchisan. Quyidagi {symbol_name} ({analysis.get('symbol', '')}) uchun
texnik ma'lumotlarga asoslanib, Telegram uchun QISQA (5-7 qator), aniq va professional signal xabari yoz.

Ma'lumotlar:
- Hozirgi narx: {analysis['last_close']:.2f}
- RSI: {analysis['rsi']:.1f}
- MACD histogram: {analysis['macd_hist']:.4f}
- Qisqa MA: {analysis['ma_short']:.2f}, Uzun MA: {analysis['ma_long']:.2f}
- Tayanch (support): {analysis['support']:.2f}
- Qarshilik (resistance): {analysis['resistance']:.2f}
- Hisoblangan yo'nalish: {analysis['direction']}
- Ishonch darajasi: {analysis['confidence']*100:.0f}%
- Sabablar: {"; ".join(analysis['reasons'])}

So'nggi bozor yangiliklari:
{news_block}

Talablar:
- Faqat O'ZBEK TILIDA yoz.
- Signal turi (BUY/SELL/KUTISH), hozirgi narx, yaqin tayanch/qarshilik darajalarini ko'rsat.
- Ishonch darajasini foiz sifatida ayt.
- OXIRIDA albatta shu jumlani qo'sh: "Bu moliyaviy maslahat emas, faqat texnik tahlil. Qaror va risk o'zingizga tegishli."
- Ortiqcha suvli gap yozma, faqat aniq va qisqa yoz.
"""

    body = {
        "contents": [{"parts": [{"text": prompt}]}]
    }

    try:
        response = requests.post(GEMINI_URL, json=body, timeout=20)
        data = response.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return text.strip()
    except Exception as e:
        # Gemini ishlamasa, indikatorlar asosida oddiy matn qaytaramiz (bot to'xtab qolmasin)
        return fallback_text(symbol_name, analysis)


def fallback_text(symbol_name: str, analysis: dict) -> str:
    emoji = "🟢" if analysis["direction"] == "BUY" else ("🔴" if analysis["direction"] == "SELL" else "🟡")
    return (
        f"{emoji} {symbol_name}: {analysis['direction']} signali "
        f"(ishonch: {analysis['confidence']*100:.0f}%)\n"
        f"Narx: {analysis['last_close']:.2f}\n"
        f"Tayanch: {analysis['support']:.2f} | Qarshilik: {analysis['resistance']:.2f}\n"
        f"Sabablar: {'; '.join(analysis['reasons'])}\n\n"
        f"Bu moliyaviy maslahat emas, faqat texnik tahlil. Qaror va risk o'zingizga tegishli."
    )

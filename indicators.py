"""
RSI, MACD, Moving Average va support/resistance (tayanch/qarshilik)
darajalarini hisoblaydi. Faqat pandas bilan, qo'shimcha og'ir kutubxonasiz.
"""

import pandas as pd
from config import RSI_PERIOD, MACD_FAST, MACD_SLOW, MACD_SIGNAL, MA_SHORT, MA_LONG


def calculate_rsi(df: pd.DataFrame, period: int = RSI_PERIOD) -> pd.Series:
    delta = df["close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()

    rs = avg_gain / avg_loss.replace(0, 1e-10)
    rsi = 100 - (100 / (1 + rs))
    return rsi


def calculate_macd(df: pd.DataFrame, fast=MACD_FAST, slow=MACD_SLOW, signal=MACD_SIGNAL):
    ema_fast = df["close"].ewm(span=fast, adjust=False).mean()
    ema_slow = df["close"].ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram


def calculate_moving_averages(df: pd.DataFrame, short=MA_SHORT, long=MA_LONG):
    ma_short = df["close"].rolling(window=short).mean()
    ma_long = df["close"].rolling(window=long).mean()
    return ma_short, ma_long


def find_support_resistance(df: pd.DataFrame, lookback: int = 30):
    """Oxirgi N shamdan eng yaqin tayanch (support) va qarshilik (resistance) darajalarini topadi."""
    recent = df.tail(lookback)
    resistance = recent["high"].max()
    support = recent["low"].min()
    return support, resistance


def analyze(df: pd.DataFrame) -> dict:
    """Barcha indikatorlarni hisoblab, oxirgi qiymatlarni va oddiy signalni qaytaradi."""
    rsi = calculate_rsi(df)
    macd_line, signal_line, hist = calculate_macd(df)
    ma_short, ma_long = calculate_moving_averages(df)
    support, resistance = find_support_resistance(df)

    last_close = df["close"].iloc[-1]
    last_rsi = rsi.iloc[-1]
    last_macd = macd_line.iloc[-1]
    last_signal = signal_line.iloc[-1]
    last_hist = hist.iloc[-1]
    prev_hist = hist.iloc[-2]
    last_ma_short = ma_short.iloc[-1]
    last_ma_long = ma_long.iloc[-1]

    # Oddiy ball tizimi: har bir indikator +1 (buy) yoki -1 (sell) beradi
    score = 0
    reasons = []

    if last_rsi < 30:
        score += 1
        reasons.append(f"RSI {last_rsi:.1f} — sotib olingan zonada emas, ko'tarilish ehtimoli bor")
    elif last_rsi > 70:
        score -= 1
        reasons.append(f"RSI {last_rsi:.1f} — haddan tashqari qizigan, tushish ehtimoli bor")
    else:
        reasons.append(f"RSI {last_rsi:.1f} — neytral zona")

    if last_hist > 0 and prev_hist <= 0:
        score += 1
        reasons.append("MACD endigina musbat kesishuv qildi (bullish)")
    elif last_hist < 0 and prev_hist >= 0:
        score -= 1
        reasons.append("MACD endigina manfiy kesishuv qildi (bearish)")
    elif last_hist > 0:
        score += 0.5
        reasons.append("MACD musbat zonada")
    else:
        score -= 0.5
        reasons.append("MACD manfiy zonada")

    if last_ma_short > last_ma_long:
        score += 1
        reasons.append(f"Qisqa MA ({MA_SHORT}) uzun MA ({MA_LONG}) dan yuqorida — o'suvchi trend")
    else:
        score -= 1
        reasons.append(f"Qisqa MA ({MA_SHORT}) uzun MA ({MA_LONG}) dan pastda — pasayuvchi trend")

    if score >= 1.5:
        direction = "BUY"
    elif score <= -1.5:
        direction = "SELL"
    else:
        direction = "KUTISH"

    confidence = min(abs(score) / 3, 1.0)  # 0..1 oralig'ida taxminiy ishonch

    return {
        "last_close": last_close,
        "rsi": last_rsi,
        "macd_hist": last_hist,
        "ma_short": last_ma_short,
        "ma_long": last_ma_long,
        "support": support,
        "resistance": resistance,
        "score": score,
        "direction": direction,
        "confidence": confidence,
        "reasons": reasons,
    }

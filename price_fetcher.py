"""
TwelveData API orqali oltin/kumush narx tarixini olib keladi.
Bepul hisob: twelvedata.com da ro'yxatdan o'tib, API kalit olinadi
(kuniga 800 so'rovgacha bepul — 10 daqiqalik interval uchun yetarli).
"""

import requests
import pandas as pd
from config import TWELVEDATA_API_KEY

BASE_URL = "https://api.twelvedata.com/time_series"


def get_price_history(symbol: str, interval: str = "5min", outputsize: int = 100) -> pd.DataFrame:
    """
    symbol: masalan "XAU/USD"
    interval: "1min", "5min", "15min", "1h" va h.k.
    outputsize: nechta so'nggi shamni (candle) olish

    Qaytaradi: datetime, open, high, low, close, volume ustunlari bilan DataFrame
    (eng eski qatordan eng yangisiga qarab tartiblangan)
    """
    params = {
        "symbol": symbol,
        "interval": interval,
        "outputsize": outputsize,
        "apikey": TWELVEDATA_API_KEY,
    }

    response = requests.get(BASE_URL, params=params, timeout=15)
    data = response.json()

    if "values" not in data:
        raise RuntimeError(f"TwelveData xatosi ({symbol}): {data.get('message', data)}")

    df = pd.DataFrame(data["values"])
    df = df.rename(columns={"datetime": "datetime"})
    df["datetime"] = pd.to_datetime(df["datetime"])
    for col in ["open", "high", "low", "close"]:
        df[col] = df[col].astype(float)

    df = df.sort_values("datetime").reset_index(drop=True)
    return df


def get_current_price(symbol: str) -> float:
    """Eng so'nggi narxni tez olish uchun."""
    params = {"symbol": symbol, "apikey": TWELVEDATA_API_KEY}
    response = requests.get("https://api.twelvedata.com/price", params=params, timeout=15)
    data = response.json()
    if "price" not in data:
        raise RuntimeError(f"Narx olinmadi ({symbol}): {data}")
    return float(data["price"])

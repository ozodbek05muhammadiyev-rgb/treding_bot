"""
Ixtiyoriy modul: NewsAPI orqali oltin/dollar bilan bog'liq so'nggi sarlavhalarni oladi.
NEWS_API_KEY bo'sh bo'lsa, bu modul shunchaki bo'sh ro'yxat qaytaradi va
bot baribir texnik indikatorlar bilan ishlayveradi.

Bepul kalit: newsapi.org saytidan olinadi.
"""

import requests
from config import NEWS_API_KEY


def get_recent_headlines(query: str = "gold OR XAUUSD OR Federal Reserve", limit: int = 5) -> list:
    if not NEWS_API_KEY:
        return []

    try:
        params = {
            "q": query,
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": limit,
            "apiKey": NEWS_API_KEY,
        }
        response = requests.get("https://newsapi.org/v2/everything", params=params, timeout=10)
        data = response.json()
        articles = data.get("articles", [])
        return [a["title"] for a in articles]
    except Exception:
        return []

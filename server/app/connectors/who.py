from typing import List, Dict
import feedparser
from app.config import get_settings

settings = get_settings()

def fetch_who_alerts(limit: int = 5) -> List[Dict]:
    try:
        feed = feedparser.parse(settings.who_alerts_rss)
        items = []
        for e in feed.entries[:limit]:
            items.append({
                "title": e.get("title"),
                "summary": e.get("summary", ""),
                "published": e.get("published", ""),
                "url": e.get("link"),
            })
        return items
    except Exception:
        return []

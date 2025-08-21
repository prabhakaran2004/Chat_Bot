import httpx
from typing import List, Dict
from app.config import get_settings

settings = get_settings()

async def fetch_latest_alerts(limit: int = 5) -> List[Dict]:
    # Use openFDA enforcement reports for recalls/alerts
    url = f"{settings.openfda_base}/drug/enforcement.json"
    params = {"search": "status:Ongoing+OR+classification:Class+I+OR+classification:Class+II", "limit": limit}
    headers = {"User-Agent": "DrugInfoBot/1.0"}
    async with httpx.AsyncClient(timeout=20.0) as client:
        try:
            r = await client.get(url, params=params, headers=headers)
            r.raise_for_status()
            data = r.json()
            results = data.get("results", [])
            return [
                {
                    "reason": x.get("reason_for_recall"),
                    "product": x.get("product_description"),
                    "recall_initiation_date": x.get("recall_initiation_date"),
                    "url": f"https://open.fda.gov/apis/drug/enforcement/",
                }
                for x in results
            ]
        except Exception:
            return []

import httpx
from typing import List, Dict, Optional
from app.config import get_settings

settings = get_settings()

async def search_label(drug_name: str, limit: int = 3) -> List[Dict]:
    url = f"{settings.openfda_base}/drug/label.json"
    params = {
        "search": f"openfda.brand_name:{drug_name}+openfda.generic_name:{drug_name}",
        "limit": limit,
    }
    headers = {"User-Agent": "DrugInfoBot/1.0"}
    if settings.openfda_api_key:
        params["api_key"] = settings.openfda_api_key
    async with httpx.AsyncClient(timeout=20.0) as client:
        r = await client.get(url, params=params, headers=headers)
        r.raise_for_status()
        data = r.json()
    return data.get("results", [])

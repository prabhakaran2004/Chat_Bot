import httpx
from typing import List, Dict
from app.config import get_settings

settings = get_settings()

async def search_pubmed(query: str, retmax: int = 5) -> List[Dict]:
    # ESearch to get IDs
    esearch = f"{settings.pubmed_base}/esearch.fcgi"
    params = {"db": "pubmed", "term": query, "retmode": "json", "retmax": retmax}
    async with httpx.AsyncClient(timeout=20.0) as client:
        r = await client.get(esearch, params=params)
        r.raise_for_status()
        ids = r.json().get("esearchresult", {}).get("idlist", [])
        if not ids:
            return []
        # ESummary for details
        esummary = f"{settings.pubmed_base}/esummary.fcgi"
        r2 = await client.get(esummary, params={"db": "pubmed", "id": ",".join(ids), "retmode": "json"})
        r2.raise_for_status()
        summ = r2.json().get("result", {})
        out = []
        for pid in ids:
            item = summ.get(pid)
            if item:
                out.append({
                    "id": pid,
                    "title": item.get("title"),
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{pid}/",
                })
        return out

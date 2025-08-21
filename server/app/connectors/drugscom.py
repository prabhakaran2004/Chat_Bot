import re
from typing import Dict, Optional

import httpx
from bs4 import BeautifulSoup

BASE = "https://www.drugs.com"

async def fetch_drug_page(drug_name: str) -> Optional[Dict]:
    q = drug_name.strip().lower().replace(" ", "+")
    search_url = f"{BASE}/search.php"
    async with httpx.AsyncClient(timeout=20.0) as client:
        try:
            rs = await client.get(search_url, params={"searchterm": q}, headers={"User-Agent":"DrugInfoBot/1.0"})
            rs.raise_for_status()
            # Try to find a result link
            soup = BeautifulSoup(rs.text, "html.parser")
            first = soup.select_one(".ddc-media-list li a")
            href = first.get("href") if first else None
            if not href:
                # Fallback guessing URL
                href = f"/{drug_name.lower().replace(' ', '-')}.html"
            url = href if href.startswith("http") else f"{BASE}{href}"
            rp = await client.get(url, headers={"User-Agent":"DrugInfoBot/1.0"})
            rp.raise_for_status()
            sp = BeautifulSoup(rp.text, "html.parser")
            title = sp.find("h1")
            sections = []
            for h2 in sp.select("h2"):
                txt = h2.get_text(strip=True)
                if any(k in txt.lower() for k in ["dosage", "side effects", "warnings", "uses"]):
                    # grab following paragraphs
                    content_parts = []
                    sib = h2.find_next_sibling()
                    steps = 0
                    while sib and steps < 10 and sib.name in ["p", "ul", "ol"]:
                        content_parts.append(sib.get_text(" ", strip=True))
                        sib = sib.find_next_sibling()
                        steps += 1
                    content = "\n".join(content_parts)
                    if content:
                        sections.append(f"{txt}:\n{content}")
            content = "\n\n".join(sections)[:3000]
            return {"title": title.get_text(strip=True) if title else drug_name.title(), "url": url, "content": content}
        except Exception:
            return None

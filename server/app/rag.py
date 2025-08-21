from typing import Dict, List
import os
import httpx

from app.config import get_settings
from app.connectors.fda import search_label
from app.connectors.pubmed import search_pubmed

settings = get_settings()

SYSTEM_PATIENT = "You are a medical assistant for patients. Explain in simple terms, avoid jargon, and include dosage only when asked. Always cite sources as [n] with URL list at the end."
SYSTEM_DOCTOR = "You are a clinical assistant for healthcare professionals. Provide evidence-based, detailed guidance with dosing ranges, contraindications, and monitoring. Cite sources as [n] with URL list at the end."

async def gather_context(query: str) -> List[Dict]:
    # naive parallel fetch: FDA label + PubMed summaries
    labels = await search_label(query, limit=3)
    pubs = await search_pubmed(query, retmax=5)
    sources = []
    for l in labels:
        url = l.get("url", "https://open.fda.gov/apis/drug/label/")
        title = ", ".join(l.get("openfda", {}).get("brand_name", []) or l.get("openfda", {}).get("generic_name", []) or ["FDA Label"])
        txts = []
        for k in ("indications_and_usage", "dosage_and_administration", "warnings", "adverse_reactions"):
            v = l.get(k)
            if isinstance(v, list):
                txts.append("\n".join(v)[:2000])
            elif isinstance(v, str):
                txts.append(v[:2000])
        content = "\n".join(txts)
        sources.append({"title": title, "url": url, "content": content})
    for p in pubs:
        sources.append({"title": p.get("title"), "url": p.get("url"), "content": p.get("title", "")})
    return sources

async def llm_generate(prompt: str) -> str:
    # Use OpenAI if key present, else simple fallback summarizer
    api_key = settings.openai_api_key
    if not api_key:
        return prompt[:1800]
    import openai
    openai.api_key = api_key
    resp = await openai.ChatCompletion.acreate(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return resp.choices[0].message["content"]

async def answer_query(query: str, mode: str = "patient", language: str = "en") -> Dict:
    sources = await gather_context(query)
    # Build citations list and compact context
    citation_lines = []
    context_chunks = []
    for i, s in enumerate(sources, start=1):
        citation_lines.append(f"[{i}] {s['title'] or 'Source'} - {s['url']}")
        context_chunks.append(f"Source [{i}]\nURL: {s['url']}\nContent:\n{s['content'][:2000]}\n---")
    system = SYSTEM_PATIENT if mode == "patient" else SYSTEM_DOCTOR
    prompt = (
        f"{system}\n\n"
        f"Answer the user's question using only the provided sources."
        f" If information is missing, say you cannot confirm and suggest consulting a healthcare professional."
        f" Always include citations [n] inline.\n\n"
        f"Language: {language}.\n\n"
        f"Question: {query}\n\n"
        f"Context:\n" + "\n".join(context_chunks) + "\n\n"
        f"Citations:\n" + "\n".join(citation_lines)
    )
    answer = await llm_generate(prompt)
    return {
        "answer": answer,
        "sources": [{"title": s["title"], "url": s["url"]} for s in sources],
    }

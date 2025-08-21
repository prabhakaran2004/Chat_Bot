from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional, Literal

from app.config import get_settings
from app.rag import answer_query
from app.connectors.alerts import fetch_latest_alerts
from app.db import init_db, log_query
from app.pdf import generate_pdf

settings = get_settings()
app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AskRequest(BaseModel):
    query: str
    mode: Literal["patient", "doctor"] = "patient"
    language: str = "en"
    voice: Optional[bool] = False

class Source(BaseModel):
    title: Optional[str] = None
    url: str

class AskResponse(BaseModel):
    answer: str
    sources: List[Source]
    alerts: Optional[List[dict]] = None

@app.on_event("startup")
async def startup():
    await init_db()

@app.post("/ask", response_model=AskResponse)
async def ask(req: AskRequest):
    try:
        result = await answer_query(req.query, mode=req.mode, language=req.language)
        await log_query(req.query, result["answer"], req.mode, req.language, result["sources"])
        # include any matching alerts
        alerts = await fetch_latest_alerts()
        return AskResponse(answer=result["answer"], sources=result["sources"], alerts=alerts)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/export/pdf")
async def export_pdf(req: AskRequest):
    try:
        result = await answer_query(req.query, mode=req.mode, language=req.language)
        pdf_bytes = generate_pdf("Drug Info Response", result["answer"])
        return StreamingResponse(iter([pdf_bytes]), media_type="application/pdf", headers={
            "Content-Disposition": "attachment; filename=drug_info.pdf"
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/alerts")
async def alerts():
    return await fetch_latest_alerts()

@app.get("/")
async def root():
    return {"status": "ok", "service": settings.app_name}

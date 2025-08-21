import json
from datetime import datetime
from typing import Any, List

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from app.config import get_settings

settings = get_settings()

engine = create_engine(settings.database_url, connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class QueryLog(Base):
    __tablename__ = "query_logs"
    id = Column(Integer, primary_key=True, index=True)
    query = Column(Text)
    answer = Column(Text)
    mode = Column(String(20))
    language = Column(String(10))
    sources = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

async def init_db():
    Base.metadata.create_all(bind=engine)

async def log_query(query: str, answer: str, mode: str, language: str, sources: List[dict]):
    session = SessionLocal()
    try:
        log = QueryLog(
            query=query,
            answer=answer,
            mode=mode,
            language=language,
            sources=json.dumps(sources),
        )
        session.add(log)
        session.commit()
    finally:
        session.close()

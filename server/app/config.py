import os
from functools import lru_cache

class Settings:
    app_name: str = "DrugInfoChatbot"
    environment: str = os.getenv("ENV", "dev")
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "12001"))
    allowed_origins: list[str] = os.getenv("ALLOWED_ORIGINS", "*").split(",")

    # DB
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./drugchat.db")

    # APIs / Keys
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    openfda_api_key: str | None = os.getenv("OPENFDA_API_KEY")

    # External endpoints
    openfda_base: str = os.getenv("OPENFDA_BASE", "https://api.fda.gov")
    pubmed_base: str = os.getenv("PUBMED_BASE", "https://eutils.ncbi.nlm.nih.gov/entrez/eutils")
    who_alerts_rss: str = os.getenv(
        "WHO_ALERTS_RSS",
        "https://www.who.int/feeds/entity/medicines/news/medicines/en/rss.xml",
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()

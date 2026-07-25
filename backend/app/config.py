"""
config.py
---------
Centralised application configuration.

We use `python-dotenv` to load a local `.env` file during development and
`pydantic-settings` to validate & type-check every environment variable in
one place. Every other module imports `settings` from here instead of
calling `os.getenv(...)` directly - this keeps configuration consistent
and makes it obvious what env vars the app needs.
"""

from functools import lru_cache
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# Load variables from a .env file into the process environment.
# This must run before Settings() is instantiated.
load_dotenv()


class Settings(BaseSettings):
    # --- App ---
    APP_NAME: str = "ResearchFlow AI"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # --- Database ---
    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/researchflow"

    # --- LLM (Groq) ---
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # --- Search tools ---
    TAVILY_API_KEY: str = ""

    # --- Embeddings ---
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

    # --- Vector store ---
    CHROMA_PERSIST_DIR: str = "./chroma_db"

    # --- Uploads ---
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_MB: int = 20

    # --- CORS ---
    FRONTEND_ORIGIN: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    """Cached singleton so we don't re-parse env vars on every import."""
    return Settings()


settings = get_settings()

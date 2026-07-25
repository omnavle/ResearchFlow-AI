"""
main.py
--------
FastAPI application entrypoint. Wires together middleware, routers, and
startup/shutdown hooks. Run with:

    uvicorn app.main:app --reload
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import init_db
from app.core.logging_config import setup_logging, get_logger
from app.api import routes_research, routes_upload, routes_chat

setup_logging()
logger = get_logger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="Multi-agent AI research assistant powered by LangGraph.",
    version="1.0.0",
)

# --- CORS: allow the Vite dev server / production frontend to call the API ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Global error handler so unhandled exceptions return clean JSON, not a stack trace ---
@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception on %s %s", request.method, request.url)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.on_event("startup")
def on_startup():
    logger.info("Starting %s (%s)", settings.APP_NAME, settings.ENVIRONMENT)
    init_db()


@app.get("/api/health", tags=["health"])
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}


# --- Routers ---
app.include_router(routes_research.router)
app.include_router(routes_upload.router)
app.include_router(routes_chat.router)

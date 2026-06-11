"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import audio, settings as settings_router, synthesize, voices


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure storage directories exist
    (settings.storage_dir / "voices").mkdir(parents=True, exist_ok=True)
    (settings.storage_dir / "audio").mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(
    title="EchoMe API",
    description="Voice cloning + TTS",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(settings_router.router, prefix="/api", tags=["settings"])
app.include_router(voices.router, prefix="/api", tags=["voices"])
app.include_router(synthesize.router, prefix="/api", tags=["synthesize"])
app.include_router(audio.router, prefix="/api", tags=["audio"])


@app.get("/api/health")
async def health():
    return {"status": "ok"}

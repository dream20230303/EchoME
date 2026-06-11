"""Audio file serving endpoints."""

from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.config import settings

router = APIRouter()


@router.get("/samples/{voice_id}/{filename}")
async def serve_sample(voice_id: str, filename: str):
    """Serve an audio sample file."""
    file_path = settings.storage_dir / "voices" / voice_id / "samples" / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Sample not found")
    return FileResponse(file_path)

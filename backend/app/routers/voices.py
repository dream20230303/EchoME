"""Voice management endpoints."""

import logging
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile, File, Form

from app.config import settings
from app.models.schemas import (
    VoiceCloneRequest,
    VoiceListResponse,
    VoiceResponse,
)
from app.services import voice_service
from app.services.providers.current import current_provider
from app.storage import store

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/voices", response_model=VoiceResponse, status_code=201)
async def create_voice(
    name: str = Form(...),
    description: str = Form(""),
    files: list[UploadFile] = File(...),
):
    """Create a new voice with uploaded audio samples."""
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    voice = store.create_voice(name=name, description=description)

    # Read file contents
    file_data = []
    for f in files:
        content = await f.read()
        file_data.append((f.filename or "recording.webm", content))

    # Save and convert samples
    samples = await voice_service.save_samples(voice["id"], file_data)
    store.update_voice(voice["id"], {"samples": samples})
    voice["samples"] = samples

    # For providers that don't need a clone step (MiMo, OpenAI-compatible),
    # mark as ready immediately — reference audio will be sent inline.
    provider = current_provider()
    if not provider.needs_clone_step():
        store.update_voice(voice["id"], {"clone_status": "ready"})
        voice["clone_status"] = "ready"

    return voice


@router.get("/voices", response_model=VoiceListResponse)
async def list_voices():
    """List all voices."""
    return VoiceListResponse(voices=store.list_voices())


@router.get("/voices/{voice_id}", response_model=VoiceResponse)
async def get_voice(voice_id: str):
    """Get voice details."""
    voice = store.get_voice(voice_id)
    if not voice:
        raise HTTPException(status_code=404, detail="Voice not found")
    return voice


@router.post("/voices/{voice_id}/clone", response_model=VoiceResponse)
async def clone_voice_endpoint(voice_id: str, body: VoiceCloneRequest | None = None):
    """Trigger voice cloning (only needed for ElevenLabs-style providers)."""
    voice = store.get_voice(voice_id)
    if not voice:
        raise HTTPException(status_code=404, detail="Voice not found")
    if not voice.get("samples"):
        raise HTTPException(status_code=400, detail="No samples to clone from")
    if voice.get("clone_status") == "ready":
        return voice

    provider = current_provider()

    # For providers without explicit clone step, just mark ready
    if not provider.needs_clone_step():
        store.update_voice(voice_id, {"clone_status": "ready"})
        return store.get_voice(voice_id)

    # Set status to cloning
    store.update_voice(voice_id, {"clone_status": "cloning", "clone_error": None})

    # Gather sample file paths
    samples_dir = settings.storage_dir / "voices" / voice_id / "samples"
    sample_paths: list[Path] = []
    for s in voice["samples"]:
        p = samples_dir / s["filename"]
        if p.exists():
            sample_paths.append(p)

    if not sample_paths:
        store.update_voice(voice_id, {"clone_status": "failed", "clone_error": "Sample files not found"})
        raise HTTPException(status_code=400, detail="Sample files not found")

    # Call provider clone
    try:
        description = (body.description if body else "") or ""
        voice_id_result = await provider.clone_voice(
            name=voice["name"],
            sample_paths=sample_paths,
            description=description,
        )
        store.update_voice(voice_id, {
            "elevenlabs_voice_id": voice_id_result,
            "clone_status": "ready",
            "clone_error": None,
        })
    except Exception as e:
        logger.exception("Clone failed")
        store.update_voice(voice_id, {"clone_status": "failed", "clone_error": str(e)})
        raise HTTPException(status_code=502, detail=f"Clone failed: {e}")

    return store.get_voice(voice_id)


@router.delete("/voices/{voice_id}", status_code=204)
async def delete_voice(voice_id: str):
    """Delete a voice."""
    voice = store.get_voice(voice_id)
    if not voice:
        raise HTTPException(status_code=404, detail="Voice not found")

    # Delete from provider if needed
    if voice.get("elevenlabs_voice_id"):
        provider = current_provider()
        await provider.delete_voice(voice["elevenlabs_voice_id"])

    store.delete_voice(voice_id)

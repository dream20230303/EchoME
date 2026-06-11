"""TTS synthesis endpoint."""

import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from app.config import settings
from app.models.schemas import SynthesizeRequest
from app.services.providers.current import current_provider
from app.storage import store

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/synthesize")
async def synthesize(request: SynthesizeRequest):
    """Generate speech from text using a cloned voice.

    Returns audio bytes (MP3 for ElevenLabs, WAV for MiMo).
    """
    voice = store.get_voice(request.voice_id)
    if not voice:
        raise HTTPException(status_code=404, detail="Voice not found")
    if voice.get("clone_status") != "ready":
        raise HTTPException(status_code=400, detail="Voice not ready for synthesis")

    provider = current_provider()

    # Determine voice_id and reference audio based on provider
    voice_id = voice.get("elevenlabs_voice_id")
    reference_audio_path = None

    if not provider.needs_clone_step():
        # MiMo / OpenAI-compatible: use first sample as reference audio
        if voice.get("samples"):
            from pathlib import Path
            sample = voice["samples"][0]
            ref_path = settings.storage_dir / "voices" / voice["id"] / "samples" / sample["filename"]
            if ref_path.exists():
                reference_audio_path = ref_path

    # Determine response media type
    if reference_audio_path:
        media_type = "audio/wav"  # MiMo returns WAV
    else:
        media_type = "audio/mpeg"  # ElevenLabs returns MP3

    try:
        audio_bytes = await provider.synthesize(
            text=request.text,
            voice_id=voice_id,
            reference_audio_path=reference_audio_path,
            stability=request.voice_settings.stability,
            similarity_boost=request.voice_settings.similarity_boost,
        )
        return Response(content=audio_bytes, media_type=media_type)
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        logger.exception("TTS synthesis failed")
        raise HTTPException(status_code=500, detail=f"Synthesis failed: {e}")

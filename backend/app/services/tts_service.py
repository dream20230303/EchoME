"""ElevenLabs TTS synthesis service."""

import logging
from collections.abc import AsyncIterator

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

ELEVENLABS_BASE = "https://api.elevenlabs.io/v1"


async def synthesize_stream(
    text: str,
    voice_id: str,
    model_id: str = "eleven_multilingual_v2",
    stability: float = 0.5,
    similarity_boost: float = 0.75,
) -> AsyncIterator[bytes]:
    """Stream TTS audio from ElevenLabs.

    Yields chunks of MP3 audio data.
    """
    if not settings.elevenlabs_api_key:
        raise ValueError("ELEVENLABS_API_KEY not configured")

    async with httpx.AsyncClient(timeout=60.0) as client:
        async with client.stream(
            "POST",
            f"{ELEVENLABS_BASE}/text-to-speech/{voice_id}",
            headers={
                "xi-api-key": settings.elevenlabs_api_key,
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
            },
            json={
                "text": text,
                "model_id": model_id,
                "voice_settings": {
                    "stability": stability,
                    "similarity_boost": similarity_boost,
                    "style": 0,
                    "use_speaker_boost": True,
                },
            },
        ) as resp:
            if resp.status_code >= 400:
                body = await resp.aread()
                raise ValueError(
                    f"ElevenLabs TTS error {resp.status_code}: {body.decode()[:500]}"
                )
            async for chunk in resp.aiter_bytes(chunk_size=4096):
                yield chunk

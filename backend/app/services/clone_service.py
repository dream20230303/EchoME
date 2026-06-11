"""ElevenLabs voice cloning integration."""

import logging
from pathlib import Path

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from app.config import settings

logger = logging.getLogger(__name__)

ELEVENLABS_BASE = "https://api.elevenlabs.io/v1"


class ElevenLabsError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"ElevenLabs API error {status_code}: {detail}")


@retry(
    retry=retry_if_exception_type(ElevenLabsError),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=30),
    reraise=True,
)
async def clone_voice(
    name: str,
    sample_paths: list[Path],
    description: str = "",
) -> str:
    """Clone a voice on ElevenLabs from audio sample files.

    Args:
        name: Display name for the voice.
        sample_paths: Paths to audio files (mp3/wav/m4a).
        description: Optional description.

    Returns:
        The ElevenLabs voice_id string.

    Raises:
        ElevenLabsError: If the API returns an error.
    """
    if not settings.elevenlabs_api_key:
        raise ElevenLabsError(401, "ELEVENLABS_API_KEY not configured")

    # Build multipart files
    files = []
    for path in sample_paths:
        content = path.read_bytes()
        mime = "audio/mpeg" if path.suffix == ".mp3" else "audio/wav"
        files.append(("files", (path.name, content, mime)))

    async with httpx.AsyncClient(timeout=120.0) as client:
        resp = await client.post(
            f"{ELEVENLABS_BASE}/voices/add",
            headers={"xi-api-key": settings.elevenlabs_api_key},
            data={"name": name, "description": description or f"EchoMe cloned voice: {name}"},
            files=files,
        )

    if resp.status_code == 429:
        raise ElevenLabsError(429, "Rate limited, retrying...")
    if resp.status_code == 401:
        raise ElevenLabsError(401, "Invalid API key")
    if resp.status_code >= 400:
        detail = resp.text[:500]
        raise ElevenLabsError(resp.status_code, detail)

    data = resp.json()
    voice_id = data.get("voice_id")
    if not voice_id:
        raise ElevenLabsError(500, f"No voice_id in response: {data}")

    logger.info("Cloned voice %s -> ElevenLabs voice_id=%s", name, voice_id)
    return voice_id


async def delete_voice(voice_id: str) -> bool:
    """Delete a voice from ElevenLabs."""
    if not settings.elevenlabs_api_key:
        return False

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.delete(
            f"{ELEVENLABS_BASE}/voices/{voice_id}",
            headers={"xi-api-key": settings.elevenlabs_api_key},
        )
    return resp.status_code == 200

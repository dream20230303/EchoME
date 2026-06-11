"""ElevenLabs TTS provider."""

import logging
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.services.providers.base import TTSProvider

logger = logging.getLogger(__name__)


class ElevenLabsError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"ElevenLabs API error {status_code}: {detail}")


class ElevenLabsProvider(TTSProvider):
    def __init__(self, base_url: str, api_key: str, model: str = "eleven_multilingual_v2", **kwargs: Any):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model

    def needs_clone_step(self) -> bool:
        return True

    @retry(
        retry=retry_if_exception_type(ElevenLabsError),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        reraise=True,
    )
    async def clone_voice(
        self,
        name: str,
        sample_paths: list[Path],
        description: str = "",
    ) -> str:
        if not self.api_key:
            raise ElevenLabsError(401, "API key not configured")

        files = []
        for path in sample_paths:
            content = path.read_bytes()
            mime = "audio/mpeg" if path.suffix == ".mp3" else "audio/wav"
            files.append(("files", (path.name, content, mime)))

        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                f"{self.base_url}/voices/add",
                headers={"xi-api-key": self.api_key},
                data={"name": name, "description": description or f"EchoMe: {name}"},
                files=files,
            )

        if resp.status_code == 429:
            raise ElevenLabsError(429, "Rate limited")
        if resp.status_code == 401:
            raise ElevenLabsError(401, "Invalid API key")
        if resp.status_code >= 400:
            raise ElevenLabsError(resp.status_code, resp.text[:500])

        data = resp.json()
        voice_id = data.get("voice_id")
        if not voice_id:
            raise ElevenLabsError(500, f"No voice_id in response: {data}")

        logger.info("Cloned voice %s -> voice_id=%s", name, voice_id)
        return voice_id

    async def synthesize(
        self,
        text: str,
        voice_id: str | None = None,
        reference_audio_path: Path | None = None,
        **kwargs: Any,
    ) -> bytes:
        if not voice_id:
            raise ValueError("voice_id is required for ElevenLabs")
        if not self.api_key:
            raise ValueError("API key not configured")

        stability = kwargs.get("stability", 0.5)
        similarity_boost = kwargs.get("similarity_boost", 0.75)

        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                f"{self.base_url}/text-to-speech/{voice_id}",
                headers={
                    "xi-api-key": self.api_key,
                    "Accept": "audio/mpeg",
                    "Content-Type": "application/json",
                },
                json={
                    "text": text,
                    "model_id": self.model,
                    "voice_settings": {
                        "stability": stability,
                        "similarity_boost": similarity_boost,
                        "style": 0,
                        "use_speaker_boost": True,
                    },
                },
            )

        if resp.status_code >= 400:
            raise ValueError(f"ElevenLabs TTS error {resp.status_code}: {resp.text[:500]}")
        return resp.content

    async def delete_voice(self, voice_id: str) -> bool:
        if not self.api_key:
            return False
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.delete(
                f"{self.base_url}/voices/{voice_id}",
                headers={"xi-api-key": self.api_key},
            )
        return resp.status_code == 200

    async def synthesize_stream(
        self,
        text: str,
        voice_id: str,
        **kwargs: Any,
    ) -> AsyncIterator[bytes]:
        """Stream TTS audio (used by StreamingResponse)."""
        if not self.api_key:
            raise ValueError("API key not configured")

        stability = kwargs.get("stability", 0.5)
        similarity_boost = kwargs.get("similarity_boost", 0.75)

        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/text-to-speech/{voice_id}",
                headers={
                    "xi-api-key": self.api_key,
                    "Accept": "audio/mpeg",
                    "Content-Type": "application/json",
                },
                json={
                    "text": text,
                    "model_id": self.model,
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
                    raise ValueError(f"ElevenLabs error {resp.status_code}: {body.decode()[:500]}")
                async for chunk in resp.aiter_bytes(chunk_size=4096):
                    yield chunk

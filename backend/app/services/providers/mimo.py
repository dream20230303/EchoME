"""MiMo / OpenAI-compatible TTS provider.

Uses the chat completions API with audio output:
  POST {base_url}/chat/completions
  Body: { model, messages, audio: { voice: "<base64 reference audio>" } }
  Response: { choices: [{ message: { audio: { data: "<base64 WAV>" } } }] }
"""

import base64
import json
import logging
from pathlib import Path
from typing import Any

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.services.providers.base import TTSProvider

logger = logging.getLogger(__name__)


class MiMoError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"MiMo API error {status_code}: {detail}")


class MiMoProvider(TTSProvider):
    def __init__(
        self,
        base_url: str,
        api_key: str,
        model: str = "mimo-v2.5-tts-voiceclone",
        **kwargs: Any,
    ):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        # For non-voiceclone model, use base TTS
        self.base_tts_model = kwargs.get("base_tts_model", "mimo-v2.5-tts")

    def needs_clone_step(self) -> bool:
        return False  # Reference audio is sent inline with each synthesis request

    async def clone_voice(
        self,
        name: str,
        sample_paths: list[Path],
        description: str = "",
    ) -> str | None:
        """No-op for MiMo — reference audio is stored locally and sent inline."""
        return None

    @retry(
        retry=retry_if_exception_type(MiMoError),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        reraise=True,
    )
    async def synthesize(
        self,
        text: str,
        voice_id: str | None = None,
        reference_audio_path: Path | None = None,
        **kwargs: Any,
    ) -> bytes:
        if not self.api_key:
            raise ValueError("API key not configured")

        use_clone = reference_audio_path is not None
        model = self.model if use_clone else self.base_tts_model

        # Build messages
        messages = [
            {"role": "user", "content": ""},
            {"role": "assistant", "content": text},
        ]

        # Build request body
        body: dict[str, Any] = {
            "model": model,
            "messages": messages,
        }

        # Add reference audio for voiceclone (must be a DataURL)
        if use_clone and reference_audio_path:
            audio_bytes = reference_audio_path.read_bytes()
            audio_b64 = base64.b64encode(audio_bytes).decode()
            suffix = reference_audio_path.suffix.lower()
            mime = "audio/wav" if suffix == ".wav" else "audio/mp3"
            voice_dataurl = f"data:{mime};base64,{audio_b64[:30]}..."
            logger.info(f"MiMo voice clone: file={reference_audio_path.name}, suffix={suffix}, mime={mime}, dataurl_prefix={voice_dataurl}")
            body["audio"] = {"voice": f"data:{mime};base64,{audio_b64}"}

        async with httpx.AsyncClient(timeout=60.0) as client:
            logger.info(f"MiMo request: model={model}, has_audio={'audio' in body}")
            resp = await client.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json=body,
            )

        if resp.status_code == 429:
            raise MiMoError(429, "Rate limited")
        if resp.status_code >= 400:
            raise MiMoError(resp.status_code, resp.text[:500])

        # Parse response — audio is base64 WAV in choices[0].message.audio.data
        data = resp.json()
        try:
            audio_b64 = data["choices"][0]["message"]["audio"]["data"]
            audio_bytes = base64.b64decode(audio_b64)
        except (KeyError, IndexError, json.JSONDecodeError) as e:
            raise ValueError(f"Unexpected MiMo response format: {e}")

        return audio_bytes

    async def delete_voice(self, voice_id: str) -> bool:
        """No-op for MiMo — no server-side voice to delete."""
        return True

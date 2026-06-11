"""Abstract base class for TTS providers."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class TTSProvider(ABC):
    """Base class all TTS providers must implement."""

    @abstractmethod
    async def clone_voice(
        self,
        name: str,
        sample_paths: list[Path],
        description: str = "",
    ) -> str | None:
        """Clone or register a voice from audio samples.

        Returns:
            A voice_id string for providers that need one (e.g. ElevenLabs).
            None for providers that use reference audio inline (e.g. MiMo).
        """
        ...

    @abstractmethod
    async def synthesize(
        self,
        text: str,
        voice_id: str | None = None,
        reference_audio_path: Path | None = None,
        **kwargs: Any,
    ) -> bytes:
        """Synthesize speech from text.

        Args:
            text: The text to synthesize.
            voice_id: Provider-specific voice identifier (ElevenLabs).
            reference_audio_path: Path to reference audio file (MiMo/OpenAI-compatible).
            **kwargs: Provider-specific settings.

        Returns:
            Audio bytes (format depends on provider).
        """
        ...

    @abstractmethod
    async def delete_voice(self, voice_id: str) -> bool:
        """Delete a cloned voice from the provider."""
        ...

    def needs_clone_step(self) -> bool:
        """Whether this provider requires an explicit clone step before synthesis.

        ElevenLabs: True (upload samples, get voice_id first)
        MiMo/OpenAI-compatible: False (reference audio sent with each request)
        """
        return True

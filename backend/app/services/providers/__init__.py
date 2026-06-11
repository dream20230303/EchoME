"""Provider factory — creates the right TTSProvider based on config."""

import logging
from typing import Any

from app.services.providers.base import TTSProvider
from app.services.providers.elevenlabs import ElevenLabsProvider
from app.services.providers.mimo import MiMoProvider

logger = logging.getLogger(__name__)

# Registry of provider classes
PROVIDERS: dict[str, type[TTSProvider]] = {
    "elevenlabs": ElevenLabsProvider,
    "mimo": MiMoProvider,
    "openai_compatible": MiMoProvider,  # MiMo provider works for any OpenAI-compatible API
}

# Default configurations for built-in providers
DEFAULTS: dict[str, dict[str, Any]] = {
    "elevenlabs": {
        "base_url": "https://api.elevenlabs.io/v1",
        "model": "eleven_multilingual_v2",
    },
    "mimo": {
        "base_url": "https://token-plan-cn.xiaomimimo.com/v1",
        "model": "mimo-v2.5-tts-voiceclone",
    },
}


def get_provider(
    provider_type: str,
    base_url: str = "",
    api_key: str = "",
    model: str = "",
    **kwargs: Any,
) -> TTSProvider:
    """Create a TTSProvider instance.

    Args:
        provider_type: One of "elevenlabs", "mimo", "openai_compatible".
        base_url: API base URL (uses default if empty).
        api_key: API key for authentication.
        model: Model name (uses default if empty).
        **kwargs: Additional provider-specific options.

    Returns:
        Configured TTSProvider instance.
    """
    provider_cls = PROVIDERS.get(provider_type)
    if not provider_cls:
        raise ValueError(f"Unknown provider: {provider_type}. Available: {list(PROVIDERS.keys())}")

    defaults = DEFAULTS.get(provider_type, {})
    final_base_url = base_url or defaults.get("base_url", "")
    final_model = model or defaults.get("model", "")

    logger.info("Creating provider: type=%s, base_url=%s, model=%s", provider_type, final_base_url, final_model)

    return provider_cls(
        base_url=final_base_url,
        api_key=api_key,
        model=final_model,
        **kwargs,
    )

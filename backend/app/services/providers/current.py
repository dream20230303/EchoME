"""Helper to get the current TTS provider from stored settings."""

from app.services.providers import get_provider
from app.services.providers.base import TTSProvider
from app.storage import store


def current_provider() -> TTSProvider:
    """Get a TTSProvider instance based on current stored settings."""
    data = store.load_settings()
    pc = data.get("provider", {})
    return get_provider(
        provider_type=pc.get("provider", "mimo"),
        base_url=pc.get("base_url", ""),
        api_key=pc.get("api_key", ""),
        model=pc.get("model", ""),
    )

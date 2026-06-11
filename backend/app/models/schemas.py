"""Pydantic models for request/response schemas."""

from pydantic import BaseModel, Field


# --- Provider / Settings models ---

class ProviderConfig(BaseModel):
    """TTS provider configuration (LLM-style: base_url + api_key + model)."""
    provider: str = "mimo"  # elevenlabs | mimo | openai_compatible
    base_url: str = ""
    api_key: str = ""
    model: str = ""


class SettingsResponse(BaseModel):
    """Full app settings response."""
    provider: ProviderConfig = ProviderConfig()


class SettingsUpdate(BaseModel):
    """Request to update settings."""
    provider: ProviderConfig | None = None


# --- Voice models ---

class VoiceCreate(BaseModel):
    """Request to create a new voice (name is sent as form field)."""
    name: str = Field(..., min_length=1, max_length=100)
    description: str = ""


class VoiceCloneRequest(BaseModel):
    """Request to trigger voice cloning."""
    description: str = ""


class SampleInfo(BaseModel):
    id: str
    filename: str
    duration_sec: float = 0


class VoiceResponse(BaseModel):
    id: str
    name: str
    description: str = ""
    samples: list[SampleInfo] = []
    elevenlabs_voice_id: str | None = None
    clone_status: str  # pending | cloning | ready | failed
    clone_error: str | None = None
    created_at: str


class VoiceListResponse(BaseModel):
    voices: list[VoiceResponse]


# --- Synthesis models ---

class VoiceSettings(BaseModel):
    stability: float = 0.5
    similarity_boost: float = 0.75
    style: float = 0
    use_speaker_boost: bool = True


class SynthesizeRequest(BaseModel):
    voice_id: str
    text: str = Field(..., min_length=1, max_length=5000)
    voice_settings: VoiceSettings = VoiceSettings()


# --- Generic ---

class ErrorResponse(BaseModel):
    detail: str

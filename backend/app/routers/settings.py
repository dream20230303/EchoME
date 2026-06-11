"""Settings API endpoints."""

from fastapi import APIRouter

from app.models.schemas import SettingsResponse, SettingsUpdate, ProviderConfig
from app.storage import store

router = APIRouter()


@router.get("/settings", response_model=SettingsResponse)
async def get_settings():
    """Get current app settings."""
    data = store.load_settings()
    provider_data = data.get("provider", {})
    return SettingsResponse(
        provider=ProviderConfig(**provider_data) if provider_data else ProviderConfig()
    )


@router.put("/settings", response_model=SettingsResponse)
async def update_settings(body: SettingsUpdate):
    """Update app settings."""
    updates = {}
    if body.provider is not None:
        updates["provider"] = body.provider.model_dump()
    store.update_settings(updates)
    return await get_settings()

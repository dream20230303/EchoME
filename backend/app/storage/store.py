"""JSON file-based storage for voice metadata and app settings."""

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import settings


def _voices_path() -> Path:
    return settings.storage_dir / "voices.json"


def _load() -> dict[str, Any]:
    path = _voices_path()
    if not path.exists():
        return {}
    return json.loads(path.read_text())


def _save(data: dict[str, Any]) -> None:
    _voices_path().write_text(json.dumps(data, indent=2, ensure_ascii=False))


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_id(prefix: str = "v") -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def list_voices() -> list[dict[str, Any]]:
    return list(_load().values())


def get_voice(voice_id: str) -> dict[str, Any] | None:
    return _load().get(voice_id)


def create_voice(
    name: str,
    description: str = "",
    samples: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    data = _load()
    voice_id = new_id()
    voice = {
        "id": voice_id,
        "name": name,
        "description": description,
        "samples": samples or [],
        "elevenlabs_voice_id": None,
        "clone_status": "pending",  # pending | cloning | ready | failed
        "clone_error": None,
        "created_at": _now_iso(),
    }
    data[voice_id] = voice
    _save(data)
    return voice


def update_voice(voice_id: str, updates: dict[str, Any]) -> dict[str, Any] | None:
    data = _load()
    if voice_id not in data:
        return None
    data[voice_id].update(updates)
    _save(data)
    return data[voice_id]


def delete_voice(voice_id: str) -> bool:
    data = _load()
    if voice_id not in data:
        return False
    del data[voice_id]
    _save(data)
    # Clean up sample files
    voice_dir = settings.storage_dir / "voices" / voice_id
    if voice_dir.exists():
        import shutil
        shutil.rmtree(voice_dir)
    return True


# --- App settings storage ---

def _settings_path() -> Path:
    return settings.storage_dir / "settings.json"


def load_settings() -> dict[str, Any]:
    path = _settings_path()
    if not path.exists():
        return {
            "provider": {
                "provider": "mimo",
                "base_url": "",
                "api_key": "",
                "model": "",
            }
        }
    return json.loads(path.read_text())


def save_settings(data: dict[str, Any]) -> None:
    _settings_path().write_text(json.dumps(data, indent=2, ensure_ascii=False))


def update_settings(updates: dict[str, Any]) -> dict[str, Any]:
    current = load_settings()
    # Deep merge provider config
    if "provider" in updates and isinstance(updates["provider"], dict):
        current.setdefault("provider", {}).update(updates["provider"])
    else:
        current.update(updates)
    save_settings(current)
    return current

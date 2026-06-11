"""Voice CRUD + sample management service."""

import uuid
from pathlib import Path

from app.config import settings
from app.services.audio_utils import convert_to_mp3, get_duration
from app.storage import store


async def save_samples(
    voice_id: str,
    files: list[tuple[str, bytes]],
) -> list[dict]:
    """Save uploaded audio samples for a voice.

    Args:
        voice_id: The voice to attach samples to.
        files: List of (filename, file_bytes) tuples.

    Returns:
        List of sample metadata dicts.
    """
    samples_dir = settings.storage_dir / "voices" / voice_id / "samples"
    samples_dir.mkdir(parents=True, exist_ok=True)

    samples = []
    for filename, content in files:
        sample_id = f"s_{uuid.uuid4().hex[:8]}"

        # Save original file
        ext = Path(filename).suffix or ".webm"
        original_path = samples_dir / f"{sample_id}{ext}"
        original_path.write_bytes(content)

        # Convert to mp3
        mp3_path = samples_dir / f"{sample_id}.mp3"
        try:
            await convert_to_mp3(original_path, mp3_path)
            # Remove original if different from mp3
            if original_path != mp3_path and original_path.exists():
                original_path.unlink()
            final_path = mp3_path
            final_filename = f"{sample_id}.mp3"
        except Exception:
            # Keep original if conversion fails
            final_path = original_path
            final_filename = f"{sample_id}{ext}"

        duration = await get_duration(final_path)

        samples.append({
            "id": sample_id,
            "filename": final_filename,
            "duration_sec": round(duration, 1),
        })

    return samples


def get_sample_path(voice_id: str, filename: str) -> Path | None:
    """Get the filesystem path for a sample file."""
    path = settings.storage_dir / "voices" / voice_id / "samples" / filename
    return path if path.exists() else None

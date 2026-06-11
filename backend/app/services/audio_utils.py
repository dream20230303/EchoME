"""Audio file processing utilities (ffmpeg)."""

import asyncio
from pathlib import Path


class AudioConversionError(Exception):
    pass


async def convert_to_mp3(input_path: Path, output_path: Path) -> Path:
    """Convert any audio file to MP3 (128k) using ffmpeg."""
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg", "-y", "-i", str(input_path),
        "-acodec", "libmp3lame", "-ab", "128k",
        "-ar", "44100",
        str(output_path),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()
    if proc.returncode != 0:
        raise AudioConversionError(f"ffmpeg failed: {stderr.decode()}")
    return output_path


async def convert_to_wav(input_path: Path, output_path: Path, sample_rate: int = 22050) -> Path:
    """Convert any audio file to WAV (16-bit PCM) using ffmpeg."""
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg", "-y", "-i", str(input_path),
        "-acodec", "pcm_s16le",
        "-ar", str(sample_rate),
        str(output_path),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()
    if proc.returncode != 0:
        raise AudioConversionError(f"ffmpeg failed: {stderr.decode()}")
    return output_path


async def get_duration(file_path: Path) -> float:
    """Get audio duration in seconds using ffprobe."""
    proc = await asyncio.create_subprocess_exec(
        "ffprobe", "-v", "quiet",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(file_path),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, _ = await proc.communicate()
    try:
        return float(stdout.decode().strip())
    except (ValueError, TypeError):
        return 0.0

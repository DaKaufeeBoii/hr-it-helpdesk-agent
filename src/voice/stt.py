"""Speech-to-Text (STT) wrapper using OpenAI Whisper API."""

from __future__ import annotations

import io
from openai import OpenAI

from src.config import get_settings


def transcribe_audio(audio_bytes: bytes, filename: str = "audio.webm") -> str:
    """Transcribe spoken audio bytes into text."""
    settings = get_settings()
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is required for Whisper STT.")

    client = OpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
    )
    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = filename
    transcript = client.audio.transcriptions.create(
        model=settings.stt_model,
        file=audio_file,
    )
    return transcript.text.strip()

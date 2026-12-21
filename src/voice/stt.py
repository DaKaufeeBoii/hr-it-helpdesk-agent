"""Speech-to-Text (STT) wrapper using Gemini audio transcription or OpenAI Whisper API."""

from __future__ import annotations

import base64
import io
import mimetypes
import httpx
from openai import OpenAI

from src.config import get_settings


def _transcribe_with_gemini(audio_bytes: bytes, filename: str, api_key: str, model: str) -> str:
    mime_type, _ = mimetypes.guess_type(filename)
    if not mime_type or not mime_type.startswith("audio/"):
        mime_type = "audio/webm"

    audio_b64 = base64.b64encode(audio_bytes).decode("ascii")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": "Transcribe the following audio verbatim. Return only the transcript text."},
                    {"inline_data": {"mime_type": mime_type, "data": audio_b64}},
                ]
            }
        ]
    }
    resp = httpx.post(url, params={"key": api_key}, json=payload, timeout=30.0)
    resp.raise_for_status()
    data = resp.json()
    parts = (
        data.get("candidates", [{}])[0]
        .get("content", {})
        .get("parts", [])
    )
    return "".join(p.get("text", "") for p in parts).strip()


def transcribe_audio(audio_bytes: bytes, filename: str = "audio.webm") -> str:
    """Transcribe spoken audio bytes into text."""
    settings = get_settings()
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is required for STT.")

    is_gemini = "generativelanguage.googleapis.com" in (settings.openai_base_url or "") or settings.openai_model.startswith("gemini")
    if is_gemini:
        return _transcribe_with_gemini(
            audio_bytes,
            filename=filename,
            api_key=settings.openai_api_key,
            model=settings.openai_model,
        )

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

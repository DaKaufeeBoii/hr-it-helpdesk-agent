"""Text-to-Speech (TTS) wrapper supporting Edge-TTS (default) and OpenAI TTS."""

from __future__ import annotations

import io
import edge_tts
from openai import OpenAI

from src.config import get_settings


async def synthesize_speech(text: str) -> bytes:
    """Convert response text into MP3 audio bytes."""
    settings = get_settings()

    if settings.tts_provider == "openai" and settings.openai_api_key:
        client = OpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )
        resp = client.audio.speech.create(
            model="tts-1",
            voice="alloy",
            input=text,
        )
        return resp.content

    # Default: free Edge-TTS (no API key required)
    communicate = edge_tts.Communicate(text, voice="en-US-AriaNeural")
    buf = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            buf.write(chunk["data"])
    return buf.getvalue()

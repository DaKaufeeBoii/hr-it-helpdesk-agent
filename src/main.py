"""FastAPI server for HR/IT Helpdesk Agent (text chat + voice I/O)."""

from __future__ import annotations

import base64
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

from src.agent.graph import run_helpdesk_agent
from src.config import BASE_DIR
from src.voice.stt import transcribe_audio
from src.voice.tts import synthesize_speech

app = FastAPI(title="HR/IT Helpdesk Agent", version="1.0.0")


class ChatRequest(BaseModel):
    query: str
    session_id: str = "default"


class ChatResponse(BaseModel):
    answer: str
    sources: list[str]
    blocked: bool
    block_category: str
    pii_redacted: list[str]


class VoiceResponse(ChatResponse):
    transcript: str
    audio_base64: str
    audio_mime: str = "audio/mpeg"


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/favicon.ico", include_in_schema=False)
def favicon() -> Response:
    return Response(status_code=204)


@app.get("/")
def index() -> FileResponse:
    html_path = Path(BASE_DIR) / "frontend" / "index.html"
    return FileResponse(html_path)


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    result = run_helpdesk_agent(req.query, session_id=req.session_id)
    return ChatResponse(**result)


@app.post("/api/voice", response_model=VoiceResponse)
async def voice(
    audio: UploadFile = File(...),
    session_id: str = Form("default"),
) -> VoiceResponse:
    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio upload.")

    transcript = transcribe_audio(audio_bytes, filename=audio.filename or "recording.webm")
    result = run_helpdesk_agent(transcript, session_id=session_id)
    tts_bytes = await synthesize_speech(result["answer"])
    audio_b64 = base64.b64encode(tts_bytes).decode("ascii")

    return VoiceResponse(
        transcript=transcript,
        audio_base64=audio_b64,
        **result,
    )

"""FastAPI server for HR/IT Helpdesk Agent (text chat, voice I/O, and live workspace views)."""

from __future__ import annotations

import base64
import re
from pathlib import Path
from typing import Any

import psycopg
from fastapi import FastAPI, File, Form, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

from src.agent.graph import run_helpdesk_agent
from src.config import BASE_DIR, get_settings
from src.voice.stt import transcribe_audio
from src.voice.tts import synthesize_speech

app = FastAPI(title="HR/IT Helpdesk Agent", version="2.0.0")


class ChatRequest(BaseModel):
    query: str
    session_id: str = "default"


class TraceStep(BaseModel):
    step: str
    status: str
    detail: str = ""


class ChatResponse(BaseModel):
    answer: str
    sources: list[str]
    blocked: bool
    block_category: str
    pii_redacted: list[str]
    trace: list[TraceStep] = Field(default_factory=list)
    tickets_created: list[dict[str, Any]] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)


class VoiceResponse(ChatResponse):
    transcript: str
    audio_base64: str
    audio_mime: str = "audio/mpeg"


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/favicon.ico", include_in_schema=False)
def favicon() -> Response:
    logo_path = Path(BASE_DIR) / "frontend" / "logo.jpg"
    if logo_path.exists():
        return FileResponse(logo_path, media_type="image/jpeg")
    return Response(status_code=204)


@app.get("/logo.jpg", include_in_schema=False)
def logo_asset() -> Response:
    logo_path = Path(BASE_DIR) / "frontend" / "logo.jpg"
    if logo_path.exists():
        return FileResponse(logo_path, media_type="image/jpeg")
    return Response(status_code=404)


@app.get("/creator.jpg", include_in_schema=False)
def creator_asset() -> Response:
    creator_path = Path(BASE_DIR) / "frontend" / "creator.jpg"
    if creator_path.exists():
        return FileResponse(creator_path, media_type="image/jpeg")
    return Response(status_code=404)


@app.get("/")
@app.get("/workspace")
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


@app.get("/api/tickets")
def get_tickets(status: str = "", category: str = "") -> dict[str, Any]:
    """Read-only endpoint for the Live Tickets tab."""
    settings = get_settings()
    conditions: list[str] = []
    params: list[Any] = []
    if status.strip():
        conditions.append("LOWER(t.status) = LOWER(%s)")
        params.append(status.strip())
    if category.strip():
        conditions.append("LOWER(t.category) = LOWER(%s)")
        params.append(category.strip())
    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    sql = f"""
        SELECT t.ticket_id, t.employee_id, e.full_name, e.department,
               t.category, t.summary, t.priority, t.status, t.created_at::text
        FROM tickets t
        LEFT JOIN employees e ON t.employee_id = e.employee_id
        {where_clause}
        ORDER BY t.created_at DESC, t.ticket_id DESC
        LIMIT 50
    """
    try:
        with psycopg.connect(settings.database_url, row_factory=dict_row) as conn, conn.cursor() as cur:
            cur.execute(sql, params)
            rows = [dict(r) for r in cur.fetchall()]
        for r in rows:
            r["ticket_code"] = f"TKT-{r['ticket_id']}"
        return {"tickets": rows}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/employees")
def get_employees(q: str = "", department: str = "") -> dict[str, Any]:
    """Read-only, PII-masked employee directory endpoint."""
    settings = get_settings()
    conditions: list[str] = []
    params: list[Any] = []
    if q.strip():
        like_q = f"%{q.strip()}%"
        conditions.append(
            "(e.employee_id ILIKE %s OR e.full_name ILIKE %s OR e.role ILIKE %s OR e.location ILIKE %s OR e.department ILIKE %s)"
        )
        params.extend([like_q, like_q, like_q, like_q, like_q])
    if department.strip():
        conditions.append("LOWER(e.department) = LOWER(%s)")
        params.append(department.strip())
    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    sql = f"""
        SELECT e.employee_id, e.full_name, e.department, e.role, e.manager_id,
               e.location, e.hire_date::text,
               COALESCE(lb.annual_days_left, 0) AS annual_days_left,
               COALESCE(lb.sick_days_left, 0) AS sick_days_left,
               COALESCE(lb.parental_days_left, 0) AS parental_days_left,
               (SELECT COUNT(*) FROM it_assets a WHERE a.employee_id = e.employee_id) AS asset_count
        FROM employees e
        LEFT JOIN leave_balances lb ON e.employee_id = lb.employee_id
        {where_clause}
        ORDER BY e.employee_id
    """
    try:
        with psycopg.connect(settings.database_url, row_factory=dict_row) as conn, conn.cursor() as cur:
            cur.execute(sql, params)
            rows = [dict(r) for r in cur.fetchall()]
        for r in rows:
            r["email_masked"] = "[REDACTED_EMAIL]"
            r["phone_masked"] = "[REDACTED_PHONE]"
        return {"employees": rows}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/policies")
def get_policies() -> dict[str, Any]:
    """Return browsable HR and IT policy documents."""
    settings = get_settings()
    policies_dir = Path(settings.policies_dir)
    docs: list[dict[str, Any]] = []
    if policies_dir.exists():
        for md_file in sorted(policies_dir.glob("*.md")):
            raw = md_file.read_text(encoding="utf-8")
            lines = raw.splitlines()
            title = md_file.stem.replace("_", " ").title()
            for line in lines:
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
            sections = [m.strip() for m in re.findall(r"^##\s+(.+)$", raw, flags=re.MULTILINE)]
            category = "HR Policy" if md_file.name.startswith("hr_") else "IT Policy"
            docs.append(
                {
                    "filename": md_file.name,
                    "title": title,
                    "category": category,
                    "sections": sections,
                    "content": raw,
                }
            )
    return {"policies": docs}

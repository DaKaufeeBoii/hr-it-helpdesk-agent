"""Agent tools: Qdrant RAG policy search, Postgres MCP client, and ticket management."""

from __future__ import annotations

import asyncio
import json
import os
import sys
import threading
from typing import Any

import httpx
import psycopg
from langchain_core.tools import tool
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from src.config import BASE_DIR, get_settings
from src.rag.ingest import PolicyVectorStore

_vector_store: PolicyVectorStore | None = None
_vector_store_lock = threading.Lock()


def get_vector_store() -> PolicyVectorStore:
    global _vector_store
    if _vector_store is None:
        with _vector_store_lock:
            if _vector_store is None:
                _vector_store = PolicyVectorStore()
    return _vector_store


async def _call_mcp_async(tool_name: str, arguments: dict[str, Any]) -> str:
    settings = get_settings()
    env = os.environ.copy()
    env["DATABASE_URL"] = settings.database_url
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "src.mcp_server.postgres_mcp"],
        cwd=str(BASE_DIR),
        env=env,
    )
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments)
            parts: list[str] = []
            for item in result.content:
                if hasattr(item, "text"):
                    parts.append(item.text)
                else:
                    parts.append(str(item))
            return "\n".join(parts)


def call_postgres_mcp_tool(tool_name: str, arguments: dict[str, Any]) -> str:
    """Invoke a tool on the Postgres MCP server over stdio."""
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None

    if loop and loop.is_running():
        import concurrent.futures

        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(asyncio.run, _call_mcp_async(tool_name, arguments)).result()
    return asyncio.run(_call_mcp_async(tool_name, arguments))


@tool
def search_policies(query: str) -> str:
    """Search company HR and IT policy documents. Always cite the returned Source and Section."""
    hits = get_vector_store().search(query, top_k=3)
    if not hits:
        return "No relevant policy sections found."
    formatted = []
    for h in hits:
        formatted.append(
            f"[Source: {h['source']} | Section: {h['section']} | Score: {h['score']}]\n{h['text']}"
        )
    return "\n\n---\n\n".join(formatted)


@tool
def mcp_search_employees(query: str = "", department: str = "") -> str:
    """Search employees via Postgres MCP by name, department, role, location, or employee ID."""
    return call_postgres_mcp_tool("search_employees", {"query": query, "department": department})


@tool
def mcp_get_employee_leave_balance(employee_id: str) -> str:
    """Query Postgres via MCP for an employee's remaining annual, sick, and parental leave days."""
    return call_postgres_mcp_tool("get_employee_leave_balance", {"employee_id": employee_id})


@tool
def mcp_get_employee_profile(employee_id: str) -> str:
    """Query Postgres via MCP for an employee's profile (name, department, role, location, hire date)."""
    return call_postgres_mcp_tool("get_employee_profile", {"employee_id": employee_id})


@tool
def mcp_get_employee_assets(employee_id: str) -> str:
    """Query Postgres via MCP for IT hardware assets assigned to an employee."""
    return call_postgres_mcp_tool("get_employee_assets", {"employee_id": employee_id})


@tool
def mcp_list_employee_tickets(employee_id: str) -> str:
    """Query Postgres via MCP for recent helpdesk tickets filed by an employee."""
    return call_postgres_mcp_tool("list_employee_tickets", {"employee_id": employee_id})


@tool
def mcp_list_all_tickets(status: str = "", category: str = "") -> str:
    """Query Postgres via MCP for all helpdesk tickets across the company (optional status: open/in_progress/resolved, category: hr/it)."""
    return call_postgres_mcp_tool("list_all_tickets", {"status": status, "category": category})


@tool
def mcp_update_ticket_status(ticket_id: str, status: str) -> str:
    """Update an existing helpdesk ticket's status ('open', 'in_progress', or 'resolved') via Postgres MCP."""
    return call_postgres_mcp_tool("update_ticket_status", {"ticket_id": str(ticket_id), "status": status})


@tool
def create_ticket(
    employee_id: str,
    category: str,
    summary: str,
    priority: str = "medium",
) -> str:
    """Create a new HR or IT helpdesk ticket in Postgres (or Monday.com if configured)."""
    settings = get_settings()
    emp_id = employee_id.strip().upper()
    cat = category.strip().lower()
    prio = priority.strip().lower()

    if settings.monday_api_key and settings.monday_board_id:
        mutation = (
            "mutation ($boardId: ID!, $itemName: String!) { "
            "create_item(board_id: $boardId, item_name: $itemName) { id name } }"
        )
        resp = httpx.post(
            "https://api.monday.com/v2",
            headers={"Authorization": settings.monday_api_key},
            json={
                "query": mutation,
                "variables": {
                    "boardId": settings.monday_board_id,
                    "itemName": f"[{cat.upper()}][{prio.upper()}] {emp_id}: {summary}",
                },
            },
            timeout=10.0,
        )
        resp.raise_for_status()
        data = resp.json()
        item_id = data.get("data", {}).get("create_item", {}).get("id", "unknown")
        return json.dumps(
            {
                "ticket_id": f"MON-{item_id}",
                "provider": "monday.com",
                "employee_id": emp_id,
                "category": cat,
                "priority": prio,
                "summary": summary,
                "status": "open",
            }
        )

    try:
        with psycopg.connect(settings.database_url) as conn, conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO tickets (employee_id, category, summary, priority, status)
                VALUES (%s, %s, %s, %s, 'open')
                RETURNING ticket_id, created_at::text
                """,
                (emp_id, cat, summary, prio),
            )
            row = cur.fetchone()
            conn.commit()
        return json.dumps(
            {
                "ticket_id": f"TKT-{row[0]}",
                "employee_id": emp_id,
                "category": cat,
                "priority": prio,
                "summary": summary,
                "status": "open",
                "created_at": row[1],
            }
        )
    except Exception as exc:
        return json.dumps(
            {
                "ticket_id": "TKT-MOCK-1001",
                "employee_id": emp_id,
                "category": cat,
                "priority": prio,
                "summary": summary,
                "status": "open (mock fallback)",
                "note": str(exc),
            }
        )


ALL_TOOLS = [
    search_policies,
    mcp_search_employees,
    mcp_get_employee_leave_balance,
    mcp_get_employee_profile,
    mcp_get_employee_assets,
    mcp_list_employee_tickets,
    mcp_list_all_tickets,
    mcp_update_ticket_status,
    create_ticket,
]

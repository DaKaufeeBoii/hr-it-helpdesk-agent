"""PostgreSQL MCP server for employee HR and IT records."""

from __future__ import annotations

import os
import re
from typing import Any

import psycopg
from psycopg.rows import dict_row

try:
    from mcp.server.mcpserver import MCPServer
except ImportError:  # mcp < 2.0 fallback
    from mcp.server.fastmcp import FastMCP as MCPServer

mcp = MCPServer("hr-it-postgres")


def _get_conn() -> psycopg.Connection:
    dsn = os.getenv(
        "DATABASE_URL",
        "postgresql://helpdesk:helpdesk_pass@localhost:5432/helpdesk_db",
    )
    return psycopg.connect(dsn, row_factory=dict_row)


@mcp.tool()
def search_employees(query: str = "", department: str = "") -> list[dict[str, Any]]:
    """Search employees by name, employee ID, role, location, or department."""
    q = query.strip()
    dept = department.strip()
    conditions: list[str] = []
    params: list[Any] = []

    if q:
        like_q = f"%{q}%"
        conditions.append(
            "(employee_id ILIKE %s OR full_name ILIKE %s OR role ILIKE %s OR location ILIKE %s OR department ILIKE %s)"
        )
        params.extend([like_q, like_q, like_q, like_q, like_q])
    if dept:
        conditions.append("department ILIKE %s")
        params.append(f"%{dept}%")

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    sql = f"""
        SELECT employee_id, full_name, department, role, manager_id, location, hire_date::text
        FROM employees
        {where_clause}
        ORDER BY employee_id
        LIMIT 25
    """
    with _get_conn() as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        rows = cur.fetchall()
    if not rows:
        return [{"message": f"No employees matched query='{q}' department='{dept}'."}]
    return [dict(r) for r in rows]


@mcp.tool()
def get_employee_leave_balance(employee_id: str) -> dict[str, Any]:
    """Get remaining annual, sick, and parental leave days for an employee ID (e.g., E102)."""
    emp_id = employee_id.strip().upper()
    with _get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT e.employee_id, e.full_name, e.department,
                   lb.annual_days_total, lb.annual_days_used, lb.annual_days_left,
                   lb.sick_days_left, lb.parental_days_left, lb.updated_at::text
            FROM employees e
            JOIN leave_balances lb ON e.employee_id = lb.employee_id
            WHERE e.employee_id = %s
            """,
            (emp_id,),
        )
        row = cur.fetchone()
    if not row:
        return {"error": f"No leave balance record found for employee_id '{emp_id}'."}
    return dict(row)


@mcp.tool()
def get_employee_profile(employee_id: str) -> dict[str, Any]:
    """Get employee profile details (name, department, role, location, hire date, contact) by employee ID."""
    emp_id = employee_id.strip().upper()
    with _get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT employee_id, full_name, department, role, manager_id,
                   work_email, personal_phone, ssn_last4, hire_date::text, location
            FROM employees
            WHERE employee_id = %s
            """,
            (emp_id,),
        )
        row = cur.fetchone()
    if not row:
        return {"error": f"No employee found with employee_id '{emp_id}'."}
    return dict(row)


@mcp.tool()
def get_employee_assets(employee_id: str) -> list[dict[str, Any]]:
    """Get IT hardware assets (laptops, monitors, phones, security keys) assigned to an employee ID."""
    emp_id = employee_id.strip().upper()
    with _get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT asset_id, employee_id, device_type, model, serial_number,
                   assigned_date::text, status
            FROM it_assets
            WHERE employee_id = %s
            ORDER BY asset_id
            """,
            (emp_id,),
        )
        rows = cur.fetchall()
    if not rows:
        return [{"message": f"No IT assets assigned to '{emp_id}'."}]
    return [dict(r) for r in rows]


@mcp.tool()
def list_employee_tickets(employee_id: str) -> list[dict[str, Any]]:
    """List recent HR/IT helpdesk tickets filed by an employee ID."""
    emp_id = employee_id.strip().upper()
    with _get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT ticket_id, employee_id, category, summary, priority, status, created_at::text
            FROM tickets
            WHERE employee_id = %s
            ORDER BY created_at DESC
            LIMIT 10
            """,
            (emp_id,),
        )
        rows = cur.fetchall()
    if not rows:
        return [{"message": f"No tickets found for '{emp_id}'."}]
    return [dict(r) for r in rows]


@mcp.tool()
def list_all_tickets(status: str = "", category: str = "", limit: int = 25) -> list[dict[str, Any]]:
    """List HR/IT helpdesk tickets across the company, optionally filtered by status or category."""
    conditions: list[str] = []
    params: list[Any] = []
    if status.strip():
        conditions.append("LOWER(t.status) = LOWER(%s)")
        params.append(status.strip())
    if category.strip():
        conditions.append("LOWER(t.category) = LOWER(%s)")
        params.append(category.strip())
    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    safe_limit = max(1, min(int(limit), 50))
    params.append(safe_limit)

    sql = f"""
        SELECT t.ticket_id, t.employee_id, e.full_name, e.department,
               t.category, t.summary, t.priority, t.status, t.created_at::text
        FROM tickets t
        LEFT JOIN employees e ON t.employee_id = e.employee_id
        {where_clause}
        ORDER BY t.created_at DESC, t.ticket_id DESC
        LIMIT %s
    """
    with _get_conn() as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        rows = cur.fetchall()
    if not rows:
        return [{"message": "No tickets matched the requested filter."}]
    return [dict(r) for r in rows]


@mcp.tool()
def update_ticket_status(ticket_id: str, status: str) -> dict[str, Any]:
    """Update a ticket's status to 'open', 'in_progress', or 'resolved'."""
    digits = re.sub(r"\D", "", str(ticket_id))
    if not digits:
        return {"error": f"Invalid ticket_id '{ticket_id}'."}
    tid = int(digits)
    normalized_status = status.strip().lower().replace(" ", "_")
    if normalized_status not in {"open", "in_progress", "resolved"}:
        return {"error": "Status must be one of: open, in_progress, resolved."}

    with _get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            UPDATE tickets
            SET status = %s
            WHERE ticket_id = %s
            RETURNING ticket_id, employee_id, category, summary, priority, status, created_at::text
            """,
            (normalized_status, tid),
        )
        row = cur.fetchone()
        conn.commit()
    if not row:
        return {"error": f"No ticket found with ID TKT-{tid}."}
    result = dict(row)
    result["ticket_code"] = f"TKT-{result['ticket_id']}"
    return result


if __name__ == "__main__":
    mcp.run(transport="stdio")

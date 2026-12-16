"""Read-only PostgreSQL MCP server for employee HR and IT records."""

from __future__ import annotations

import os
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
    """Get IT hardware assets (laptops, security keys) assigned to an employee ID."""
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


if __name__ == "__main__":
    mcp.run(transport="stdio")

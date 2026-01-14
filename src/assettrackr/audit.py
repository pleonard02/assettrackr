from __future__ import annotations
import sqlite3
from typing import Optional
from .db import get_connection

ALLOWED_SEVERITIES = {"info", "low", "medium", "high", "critical"}

def _validate_severity(severity: str) -> str:
    sev = (severity or "").strip().lower()
    if sev not in ALLOWED_SEVERITIES:
        raise ValueError(f"Invalid severity '{severity}'. Allowed: {sorted(ALLOWED_SEVERITIES)}")
    return sev

def log_security_event(
    event_type: str,
    actor: str | None = None,
    employee_id: str | None = None,
    details: str | None = None,
    severity: str = "info",
    ticket_id: int | None = None,
) -> int:
    sev = _validate_severity(severity)
    
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO security_events (event_type, severity, ticket_id, actor, employee_id, details)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (event_type, sev, ticket_id, actor, employee_id, details),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def has_security_event(employee_id: str, event_type: str, ticket_id: int | None = None) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    
    if ticket_id is None:
        cur.execute(
            """
            SELECT 1 FROM security_events
            WHERE employee_id = ? AND event_type = ?
            LIMIT 1
            """,
            (employee_id, event_type),
        )
    else: 
        cur.execute(
            """
            SELECT 1 FROM security_events
            WHERE employee_id = ? AND event_type = ? AND ticket_id = ?
            LIMIT 1
            """,
            (employee_id, event_type, ticket_id),
        )

    row = cur.fetchone()
    conn.close()
    return row is not None

def list_security_events(limit: int = 20):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT id,
               severity,
               event_type,
               actor,
               employee_id,
               ticket_id,
               details,
               created_at
        FROM security_events
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,),
    )

    rows = cur.fetchall()
    conn.close()
    return rows
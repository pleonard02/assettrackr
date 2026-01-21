from __future__ import annotations

import sqlite3
import hashlib
from typing import Optional
from .db import get_connection

ALLOWED_SEVERITIES = {"info", "low", "medium", "high", "critical"}

def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def _get_last_event_hash(conn) -> str:
    cur = conn.cursor()
    cur.execute(
        "SELECT event_hash FROM security_events ORDER BY id DESC LIMIT 1"
    )

    row = cur.fetchone()
    return row["event_hash"] if row["event_hash"] else "GENESIS"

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

    prev_hash = _get_last_event_hash(conn)

    material = "|".join([
        prev_hash,
        event_type or "",
        severity or "",
        actor or "",
        employee_id or "",
        str(ticket_id or ""),
        (details or "").strip(),
    ])

    event_hash = _sha256(material)

    cur.execute(
        """
        INSERT INTO security_events (event_type, severity, actor, employee_id, ticket_id, details, prev_hash, event_hash)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (event_type, severity, actor, employee_id, ticket_id, details, prev_hash, event_hash),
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

def verify_security_event_chain() -> tuple[bool, str]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT id, event_type, severity, actor, employee_id, ticket_id, details, prev_hash, event_hash
        FROM security_events
        ORDER BY id ASC
        """
    )
    rows = cur.fetchall()
    conn.close()

    if not rows:
        return True, "No security events to verify."

    expected_prev = "GENESIS"

    import hashlib
    def sha256(s: str) -> str:
        return hashlib.sha256(s.encode("utf-8")).hexdigest()

    for r in rows:
        material = "|".join([
            expected_prev,
            r["event_type"] or "",
            r["severity"] or "",
            r["actor"] or "",
            r["employee_id"] or "",
            str(r["ticket_id"] or ""),
            (r["details"] or "").strip(),
        ])
        expected_hash = sha256(material)

        if (r["prev_hash"] or "GENESIS") != expected_prev:
            return False, f"Chain broken at event id={r['id']} (prev_hash mismatch)."

        if (r["event_hash"] or "") != expected_hash:
            return False, f"Chain broken at event id={r['id']} (event_hash mismatch)."

        expected_prev = expected_hash

    return True, f"Audit log verified: {len(rows)} events, chain intact."
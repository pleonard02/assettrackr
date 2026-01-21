import sqlite3
from .db import get_connection

ALLOWED_PRIORITIES = {"low", "medium", "high", "critical"}
ALLOWED_STATUSES = {"open", "assigned", "in_progress", "resolved", "closed"}

def create_ticket(
    title: str,
    description: str | None = None,
    priority: str = "medium",
    asset_tag: str | None = None,
    created_by: str | None = None,
) -> int:
    priority = (priority or "medium").strip().lower()
    if priority not in ALLOWED_PRIORITIES:
        raise ValueError("Invalid priority. Use: low, medium, high, critical.")

    asset_tag = asset_tag.strip().upper() if asset_tag else None
    title = (title or "").strip()
    if not title:
        raise ValueError("Title is required.")

    conn = get_connection()
    cur = conn.cursor()

    if asset_tag:
        cur.execute("SELECT 1 FROM assets WHERE asset_tag = ?", (asset_tag,))
        if cur.fetchone() is None:
            conn.close()
            raise ValueError(f"Asset tag '{asset_tag}' does not exist.")

    cur.execute(
        """
        INSERT INTO tickets (title, description, priority, status, asset_tag, created_by)
        VALUES (?, ?, ?, 'open', ?, ?)
        """,
        (title, description, priority, asset_tag, created_by),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id

def list_tickets() -> list[sqlite3.Row]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT ticket_id, title, priority, status, asset_tag, created_by, assigned_tech_id, created_at, updated_at
        FROM tickets
        ORDER BY created_at DESC
        """
    )
    rows = cur.fetchall()
    conn.close()
    return rows


def assign_ticket(ticket_id: int, tech_id: str) -> int:
    tech_id = (tech_id or "").strip().upper()
    if not tech_id:
        raise ValueError("Tech ID is required.")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT 1 FROM tickets WHERE ticket_id = ?", (ticket_id,))
    if cur.fetchone() is None:
        conn.close()
        raise ValueError(f"Ticket #{ticket_id} does not exist.")

    cur.execute(
        "SELECT 1 FROM technicians WHERE tech_id = ? AND active = 1",
        (tech_id,),
    )
    if cur.fetchone() is None:
        conn.close()
        raise ValueError(f"Technician '{tech_id}' does not exist or is inactive.")

    cur.execute(
        """
        UPDATE tickets
        SET assigned_tech_id = ?,
            status = 'assigned',
            updated_at = datetime('now')
        WHERE ticket_id = ?
        """,
        (tech_id, ticket_id),
    )
    conn.commit()
    updated = cur.rowcount
    conn.close()
    return updated



def update_ticket_status(ticket_id: int, new_status: str) -> int:
    new_status = (new_status or "").strip().lower()
    if new_status not in ALLOWED_STATUSES:
        raise ValueError("Invalid status. Use: open, assigned, in_progress, resolved, closed.")

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE tickets
        SET status = ?,
            updated_at = datetime('now')
        WHERE ticket_id = ?
        """,
        (new_status, ticket_id),
    )
    conn.commit()
    updated = cur.rowcount
    conn.close()
    return updated

def get_ticket(ticket_id: int) -> sqlite3.Row | None:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT ticket_id, title, description, priority, status, asset_tag, created_by, assigned_tech_id, created_at, updated_at
        FROM tickets
        WHERE ticket_id = ?
        """,
        (ticket_id,),
    )

    row = cur.fetchone()
    conn.close()
    return row

def has_open_offboarding_ticket(employee_id: str) -> bool:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT 1
        FROM tickets
        WHERE title LIKE ?
            AND status IN('open', 'assigned', 'in_progress')
        LIMIT 1
        """,
        (f"%({employee_id})%",),
    )

    row = cur.fetchone()
    conn.close()
    return row is not None
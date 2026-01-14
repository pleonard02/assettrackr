import sqlite3
from .db import get_connection

def add_technician(tech_id: str, name: str, email: str, role: str = "technician") -> int:
    conn = get_connection()
    cur = conn.cursor()

    conn.execute(
        """
        INSERT OR IGNORE INTO technicians(tech_id, name, email, role, active)
        VALUES (?, ?, ?, ?, 1)
        """,
        (tech_id.strip().upper(), name.strip(), email.strip().lower(), role.strip().lower()),
    )

    conn.commit()
    created = cur.rowcount
    new_id = 1 if created == 1 else 0
    conn.close()
    return new_id

def list_technicians() -> list[sqlite3.Row]:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT tech_id, name, email, role, active
        FROM technicians
        ORDER BY name ASC
        """
    )

    rows = cur.fetchall()
    conn.close()
    return rows

def get_technician(tech_id: str) -> sqlite3.Row | None:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT tech_id, name, email, role, active
        FROM technicians
        WHERE tech_id = ?
        """,
        (tech_id.strip().upper(),),
    )

    row = cur.fetchone()
    conn.close()
    return row
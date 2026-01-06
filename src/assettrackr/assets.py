from typing import Optional
import sqlite3
from .db import get_connection


def add_asset(asset_tag: str, name: str, category: str | None = None) -> int:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT OR IGNORE INTO assets (asset_tag, name, category)
        VALUES (?, ?, ?)
        """,
        (asset_tag, name, category),
    )

    conn.commit()
    created = cursor.rowcount
    new_id = cursor.lastrowid if created == 1 else 0
    conn.close()
    return new_id


def list_assets() -> list[sqlite3.Row]:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT asset_tag, name, category, status, assigned_to, assigned_employee_id, location, created_at
        FROM assets
        ORDER BY created_at DESC
        """
    )

    rows = cursor.fetchall()
    conn.close()
    return rows


def get_asset(asset_tag: str) -> Optional[sqlite3.Row]:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT asset_tag, name, category, status, assigned_to, assigned_employee_id, location, created_at
        FROM assets
        WHERE asset_tag = ?
        """,
        (asset_tag,),
    )

    row = cursor.fetchone()
    conn.close()
    return row


def assign_asset(asset_tag: str, employee_id: str, employee_name: str, location: str) -> int:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE assets
        SET assigned_employee_id = ?, assigned_to = ?, location = ?, status = 'assigned'
        WHERE asset_tag = ?
        """,
        (employee_id, employee_name, location, asset_tag),
    )

    conn.commit()
    updated = cursor.rowcount
    conn.close()
    return updated


def update_status(asset_tag: str, new_status: str) -> int:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE assets
        SET status = ?
        WHERE asset_tag = ?
        """,
        (new_status, asset_tag),
    )

    conn.commit()
    updated = cursor.rowcount
    conn.close()
    return updated
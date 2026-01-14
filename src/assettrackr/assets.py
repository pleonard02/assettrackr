from typing import Optional
import sqlite3
from .db import get_connection
from .validators import validate_serial_number


def add_asset(asset_tag: str, serial_number: str | None, name: str, category: str | None = None, status: str | None = None, location: str | None = None) -> int:
    asset_tag = asset_tag.strip().upper()
    serial_number = serial_number.strip().upper() if serial_number else None

    validate_serial_number(category, serial_number)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT OR IGNORE INTO assets (asset_tag, serial_number, name, category, status, location)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (asset_tag, serial_number or None, name, category, status, location),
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
        SELECT asset_tag, serial_number name, category, status, assigned_to, assigned_employee_id, location, created_at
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

def get_assets_assigned_to_employee(employee_id: str): 
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT asset_tag,
               name, 
               serial_number,
               status, 
               location
        FROM assets
        WHERE assigned_employee_id = ?
        ORDER BY created_at DESC;
        """,
        (employee_id,),
    )

    rows = cur.fetchall()
    conn.close()
    return rows
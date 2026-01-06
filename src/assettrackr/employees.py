from typing import Optional
import sqlite3
from .db import get_connection


def add_employee(
    employee_id: str,
    name: str,
    department: Optional[str] = None,
    employment_status: str = "active",
) -> int:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT OR IGNORE INTO employees (employee_id, name, department, employment_status)
        VALUES (?, ?, ?, ?)
        """,
        (employee_id, name, department, employment_status),
    )

    conn.commit()
    created = cursor.rowcount  # 1 if inserted, 0 if ignored
    new_id = cursor.lastrowid if created == 1 else 0
    conn.close()
    return new_id


def get_employee(employee_id: str) -> Optional[sqlite3.Row]:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT employee_id, name, department, employment_status, created_at
        FROM employees
        WHERE employee_id = ?
        """,
        (employee_id,),
    )

    row = cursor.fetchone()
    conn.close()
    return row


def set_employment_status(employee_id: str, new_status: str) -> int:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE employees
        SET employment_status = ?
        WHERE employee_id = ?
        """,
        (new_status, employee_id),
    )

    conn.commit()
    updated = cursor.rowcount
    conn.close()
    return updated


def list_employees() -> list[sqlite3.Row]:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT employee_id, name, department, employment_status, created_at
        FROM employees
        ORDER BY id DESC
        """
    )

    rows = cursor.fetchall()
    conn.close()
    return rows
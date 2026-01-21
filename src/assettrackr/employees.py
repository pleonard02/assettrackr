from typing import Optional
import sqlite3
from .db import get_connection
from assettrackr.security import require_role, ROLE_HR


def add_employee(employee_id: str, name: str, department: str | None = None, email: str | None = None) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR IGNORE INTO employees (employee_id, name, department, email)
        VALUES (?, ?, ?, ?)
        """,
        (employee_id, name, department, email),
    )
    conn.commit()
    created = cur.rowcount
    conn.close()
    return created

def get_employee(employee_id: str) -> Optional[sqlite3.Row]:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT employee_id, name, department, employment_status, email, created_at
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
        SELECT employee_id, name, department, employment_status, email, created_at
        FROM employees
        ORDER BY id DESC
        """
    )

    rows = cursor.fetchall()
    conn.close()
    return rows

def view_hr_private(db, *, actor_user_id: str, employee_id: str):
    require_role(
        db,
        actor_user_id=actor_user_id,
        required_role=ROLE_HR,
        action="HR_PRIVATE_READ",
        target=employee_id,
    )

    return db.execute(
        """
        SELECT employee_id, salary_cents
        FROM hr_private
        WHERE employee_id = ?
        """,
        (employee_id,),
    ).fetchone()

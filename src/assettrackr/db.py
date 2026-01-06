import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "assettrackr.db"

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    conn = get_connection()
    cursor = conn.cursor()

    # Assets
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_tag TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            category TEXT,
            status TEXT NOT NULL DEFAULT 'in_stock',
            assigned_to TEXT,
            assigned_employee_id TEXT,
            location TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
    """)

    # Repairs
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS repairs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_tag TEXT NOT NULL,
            repair_type TEXT NOT NULL,
            cause_category TEXT,
            summary TEXT NOT NULL,
            parts_replaced TEXT,
            part_condition TEXT,
            vendor TEXT,
            ticket_id TEXT,
            performed_by TEXT,
            cost REAL,
            notes TEXT,
            performed_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY(asset_tag) REFERENCES assets(asset_tag)
        );
    """)

    # Employees
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            department TEXT,
            employment_status TEXT NOT NULL DEFAULT 'active',
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
    """)

    conn.commit()
    conn.close()

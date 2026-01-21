import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2]/"assettrackr.db"

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()

    # Assets
    cur.execute("""
        CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_tag TEXT UNIQUE NOT NULL,
            serial_number TEXT UNIQUE,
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
    cur.execute("""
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
    cur.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            department TEXT,
            email TEXT,  -- <-- ADD THIS HERE
            employment_status TEXT NOT NULL DEFAULT 'active',
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
    """)

    # Migration for older DBs that were created before 'email' existed
    try:
        cur.execute("ALTER TABLE employees ADD COLUMN email TEXT;")
    except sqlite3.OperationalError:
        pass

    # HR Private
    cur.execute("""
        CREATE TABLE IF NOT EXISTS hr_private(
                employee_id TEXT PRIMARY KEY,
                ssn_last4 TEXT,
                home_address_enc TEXT,
                salary_cents INTEGER,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
            );    
    """)

    # Technicians (must come before tickets if tickets references technicians)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS technicians (
            tech_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'technician',
            active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
    """)

    # Tickets
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            priority TEXT NOT NULL DEFAULT 'medium',
            status TEXT NOT NULL DEFAULT 'open',
            asset_tag TEXT,
            created_by TEXT,
            assigned_tech_id TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (asset_tag) REFERENCES assets(asset_tag),
            FOREIGN KEY (assigned_tech_id) REFERENCES technicians(tech_id)
        );
    """)

    # Audit / Security Events
    cur.execute("""
        CREATE TABLE IF NOT EXISTS security_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            severity TEXT NOT NULL DEFAULT 'info',
            actor TEXT NOT NULL DEFAULT 'system',
            employee_id TEXT,
            ticket_id INTEGER,
            details TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (ticket_id) REFERENCES tickets(ticket_id)
        );
    """)

    try:
        cur.execute("ALTER TABLE security_events ADD COLUMN prev_hash TEXT;")
    except sqlite3.OperationalError:
        pass

    try:
        cur.execute("ALTER TABLE security_events ADD COLUMN event_hash TEXT;")
    except sqlite3.OperationalError:
        pass

    # USER_ROLES
    cur.execute("""
    CREATE TABLE IF NOT EXISTS user_roles(
            user_id TEXT NOT NULL,
            role TEXT NOT NULL, 
            PRIMARY KEY (user_id, role)
        );
    """)

    # AUDIT_LOG
    cur.execute("""
    CREATE TABLE IF NOT EXISTS audit_log(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts TEXT NOT NULL,
        actor_user_id TEXT NOT NULL,
        target TEXT,
        success INTEGER NOT NULL,
        reason TEXT
        )
    """)

    conn.commit()
    conn.close()
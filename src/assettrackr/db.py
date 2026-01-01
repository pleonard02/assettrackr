import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "assettrackr.db"

def get_connection() :
    return sqlite3.connect(DB_PATH)

def init_db() : 
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS assets (
                        id INTEGER PRIMARY KEY AUTOINCREMENT, 
                        asset_tag TEXT UNIQUE NOT NULL,
                        name TEXT NOT NULL, 
                        category TEXT,
                        status TEXT NOT NULL DEFAULT 'in_stock',
                        assigned_to TEXT,
                        location TEXT,
                        created_at TEXT NOT NULL DEFAULT (datetime('now'))
                    )
                ''')
    conn.commit()
    conn.close()

def get_asset(asset_tag):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT asset_tag, name, category, status, assigned_to, location
        FROM assets
        WHERE asset_tag = ?
    ''', (asset_tag,))

    row = cursor.fetchone()
    conn.close()
    return row

def add_asset(asset_tag, name, category):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
                   INSERT INTO assets(asset_tag, name, category) VALUES (?, ?, ?)''',
    (asset_tag, name, category),
    )

    conn.commit()
    conn.close()

def list_assets() :
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   SELECT asset_tag, name, category, status, assigned_to, location, created_at 
                   FROM assets
                   ORDER BY id DESC
                   ''')
    
    rows = cursor.fetchall()
    conn.close()
    return rows

def assign_asset(asset_tag, assigned_to, location):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        UPDATE assets
        SET assigned_to = ?, location = ?, status = 'assigned'
        WHERE asset_tag = ?
    ''', (assigned_to, location, asset_tag))

    conn.commit()
    conn.close()

def update_status(asset_tag, status):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   UPDATE assets
                   SET status = ?
                   WHERE asset_tag = ?
                   ''', (status, asset_tag))
    
    conn.commit()
    conn.close()
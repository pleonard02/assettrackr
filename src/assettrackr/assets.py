from .db import get_connection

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

def list_assets():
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
    updated = cursor.rowcount
    conn.close()
    return updated

def update_status(asset_tag, status):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   UPDATE assets
                   SET status = ?
                   WHERE asset_tag = ?
                   ''', (status, asset_tag))
    
    conn.commit()
    updated = cursor.rowcount
    conn.close()
    return updated
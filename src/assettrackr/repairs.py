from .db import get_connection

def add_repair(
    asset_tag: str,
    repair_type: str,
    summary: str,
    cause_category: str | None = None,
    parts_replaced: str | None = None,
    part_condition: str | None = None,
    vendor: str | None = None,
    ticket_id: str | None = None,
    performed_by: str | None = None,
    cost: float | None = None,
    notes: str | None = None,
) -> int:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        '''
        INSERT INTO repairs (
            asset_tag,
            repair_type,
            cause_category,
            summary,
            parts_replaced,
            part_condition,
            vendor,
            ticket_id,
            performed_by,
            cost,
            notes
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''',
        (
            asset_tag,
            repair_type,
            cause_category,
            summary,
            parts_replaced,
            part_condition,
            vendor,
            ticket_id,
            performed_by,
            cost,
            notes,
        ),
    )

    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def list_repairs(asset_tag: str):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        '''
        SELECT
            repair_type,
            summary,
            parts_replaced,
            part_condition,
            vendor,
            ticket_id,
            performed_by,
            cost,
            notes,
            performed_at
        FROM repairs
        WHERE asset_tag = ?
        ORDER BY performed_at DESC
        ''',
        (asset_tag,),
    )

    rows = cursor.fetchall()
    conn.close()
    return rows

def list_repairs_with_cost(asset_tag: str):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT
            repair_type,
            cause_category,
            summary,
            cost,
            performed_at
        FROM repairs
        WHERE asset_tag = ?
        ORDER BY performed_at DESC
        ''', (asset_tag,),
    )

    rows = cursor.fetchall()
    conn.close()
    return rows
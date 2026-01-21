def seed_demo_users(db):
    db.execute(
        "INSERT OR IGNORE INTO user_roles (user_id, role) VALUES (?, ?)",
        ("hr_user", "HR"),
    )
    db.execute(
        "INSERT OR IGNORE INTO user_roles (user_id, role) VALUES (?, ?)",
        ("it_user", "IT"),
    )

    db.commit()
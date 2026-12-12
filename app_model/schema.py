
"""
schema.py - Week 10: create the tables.
"""


import sqlite3


def create_user_table(conn):
    """Create the users table and add missing columns."""

    cur = conn.cursor()

    # Create the table if it does not already exist
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            password_hint TEXT,
            two_factor_secret TEXT,
            two_factor_enabled INTEGER DEFAULT 0
        )
    """)

    # Check which columns already exist
    cur.execute("PRAGMA table_info(users)")
    existing_columns = [column[1] for column in cur.fetchall()]

    # Add missing columns without deleting existing data
    if "password_hint" not in existing_columns:
        cur.execute("ALTER TABLE users ADD COLUMN password_hint TEXT")

    if "two_factor_secret" not in existing_columns:
        cur.execute("ALTER TABLE users ADD COLUMN two_factor_secret TEXT")

    if "two_factor_enabled" not in existing_columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN two_factor_enabled INTEGER DEFAULT 0"
        )

    conn.commit()

"""
schema.py - Week 10: create the tables.
"""


from dbm import sqlite3
import sqlite3


def create_user_table(conn):
    """Create the users table if it is not there yet."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'user',
            password_hint TEXT
        )
    """)

        # Safely add password_hint if the table was created before this column existed
    try:
        cur.execute("ALTER TABLE users ADD COLUMN password_hint TEXT")
    except sqlite3.OperationalError:
        pass  # Column already exists
    conn.commit()
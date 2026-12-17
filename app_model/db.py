
"""
db.py - Week 10: how the rest of the project connects to the database.
"""

import sqlite3
from pathlib import Path

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_FOLDER / "DATA" / "app.db"


def connect_database(path=DB_PATH):
    """Open the database file and return the connection."""

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    return sqlite3.connect(path)

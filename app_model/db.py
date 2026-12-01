"""Open the Coursework 2 SQLite database."""

import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).parent.parent / "DATA" / "app.db"


def connect_database(path=DB_PATH):
    """Open the database file, creating its parent folder if needed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(path)

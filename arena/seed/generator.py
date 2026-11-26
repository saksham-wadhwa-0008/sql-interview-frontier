"""Seed generator and database initializer."""
import sqlite3
from pathlib import Path
from arena.config import DEFAULT_DB_PATH, SEED_DIR
from arena.db import get_connection

def initialize_database(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Initializes and seeds the database with all domain schemas."""
    if db_path.exists():
        db_path.unlink()
    
    conn = get_connection(str(db_path))
    sql_files = ["hyperlocal.sql", "healthcare.sql", "fintech_crm.sql", "bain_corporate_relations.sql"]
    
    for filename in sql_files:
        filepath = SEED_DIR / filename
        if filepath.exists():
            with open(filepath, "r", encoding="utf-8") as f:
                script = f.read()
                conn.executescript(script)
    conn.commit()
    return conn

if __name__ == "__main__":
    conn = initialize_database()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in cursor.fetchall() if not row[0].startswith("sqlite_")]
    print(f"Database successfully seeded at {DEFAULT_DB_PATH}")
    print(f"Total tables: {len(tables)} -> {', '.join(tables)}")
    conn.close()

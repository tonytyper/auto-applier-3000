"""Saves roles to a local SQLite file so they're remembered between runs"""

import sqlite3
from pathlib import Path

# status starts as new, the plan is to change it to skipped or applied later
CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS roles (
    id TEXT PRIMARY KEY,
    company_name TEXT NOT NULL,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'new'
)
"""

# IGNORE leaves roles that are already saved alone, so their status doesn't get reset
SAVE_ROLE = """
INSERT OR IGNORE INTO roles (id, company_name, title, url)
VALUES (:id, :company_name, :title, :url)
"""


def open_database(path: str | Path) -> sqlite3.Connection:
    """Open the database, or make it if this is the first run"""
    db = sqlite3.connect(path)
    db.execute(CREATE_TABLE)
    return db


def save_roles(db: sqlite3.Connection, roles: list[dict]) -> int:
    """Save any roles that aren't in the database yet and return how many were added"""
    # "with db" saves everything at the end, or nothing at all if something fails
    with db:
        return db.executemany(SAVE_ROLE, roles).rowcount

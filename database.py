"""Saves roles to a local SQLite file so they're remembered between runs"""

import sqlite3
from pathlib import Path

# status is new until I mark the role as applied or skipped
CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS roles (
    id TEXT PRIMARY KEY,
    company_name TEXT NOT NULL,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'new'
)
"""

# a separate table means databases made before this existed still work
CREATE_DESCRIPTIONS_TABLE = """
CREATE TABLE IF NOT EXISTS descriptions (
    role_id TEXT PRIMARY KEY REFERENCES roles (id),
    description TEXT NOT NULL
)
"""

# how well each role fits my resume, according to the AI
CREATE_FITS_TABLE = """
CREATE TABLE IF NOT EXISTS fits (
    role_id TEXT PRIMARY KEY REFERENCES roles (id),
    score INTEGER NOT NULL,
    reason TEXT NOT NULL,
    missing TEXT NOT NULL
)
"""

# a role with no row in fits hasn't been scored yet
UNSCORED_DESCRIPTIONS = """
SELECT role_id, description FROM descriptions
WHERE role_id NOT IN (SELECT role_id FROM fits)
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
    db.execute(CREATE_DESCRIPTIONS_TABLE)
    db.execute(CREATE_FITS_TABLE)
    return db


def save_roles(db: sqlite3.Connection, roles: list[dict]) -> int:
    """Save any roles that aren't in the database yet and return how many were added"""
    # "with db" saves everything at the end, or nothing at all if something fails
    with db:
        return db.executemany(SAVE_ROLE, roles).rowcount


def set_status(db: sqlite3.Connection, role_id: str, status: str) -> None:
    with db:
        db.execute("UPDATE roles SET status = ? WHERE id = ?", (status, role_id))


def unreviewed_ids(db: sqlite3.Connection) -> set[str]:
    """Get the ids of roles I haven't applied to or skipped yet"""
    # each row comes back as a tuple, even with only one column
    return {role_id for (role_id,) in db.execute("SELECT id FROM roles WHERE status = 'new'")}


def save_description(db: sqlite3.Connection, role_id: str, description: str) -> None:
    with db:
        db.execute("INSERT INTO descriptions VALUES (?, ?)", (role_id, description))


def described_ids(db: sqlite3.Connection) -> set[str]:
    """Get the ids of roles that already have a description saved"""
    return {role_id for (role_id,) in db.execute("SELECT role_id FROM descriptions")}


def unscored_descriptions(db: sqlite3.Connection) -> dict[str, str]:
    """Get the descriptions the AI hasn't scored yet, by role id"""
    return dict(db.execute(UNSCORED_DESCRIPTIONS).fetchall())


def save_fit(
    db: sqlite3.Connection, role_id: str, score: int, reason: str, missing: list[str]
) -> None:
    with db:
        db.execute(
            "INSERT INTO fits VALUES (?, ?, ?, ?)", (role_id, score, reason, ", ".join(missing))
        )


def load_fits(db: sqlite3.Connection) -> dict[str, dict]:
    """Get every saved score with its reason and missing requirements, by role id"""
    rows = db.execute("SELECT role_id, score, reason, missing FROM fits")
    return {
        role_id: {"score": score, "reason": reason, "missing": missing}
        for role_id, score, reason, missing in rows
    }

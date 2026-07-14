"""
database.py
-----------
Stores parsed NOTAM records in SQLite so the feed becomes searchable by
location, severity, or subject -- instead of scrolling through raw text.
"""

import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS notams (
    notam_id     TEXT PRIMARY KEY,
    location     TEXT,
    fir          TEXT,
    subject      TEXT,
    condition    TEXT,
    severity     TEXT,
    valid_from   TEXT,
    valid_until  TEXT,
    description  TEXT,
    raw_text     TEXT
);
"""


def init_db(path: str = "notams.db") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute(SCHEMA)
    conn.commit()
    return conn


def insert_records(conn: sqlite3.Connection, records: list) -> None:
    rows = [
        (
            r.get("notam_id"),
            r.get("location"),
            r.get("fir"),
            r.get("subject"),
            r.get("condition"),
            r.get("severity"),
            str(r.get("valid_from")),
            str(r.get("valid_until")),
            r.get("description"),
            r.get("raw_text"),
        )
        for r in records
    ]
    conn.executemany(
        """INSERT OR REPLACE INTO notams
           (notam_id, location, fir, subject, condition, severity,
            valid_from, valid_until, description, raw_text)
           VALUES (?,?,?,?,?,?,?,?,?,?)""",
        rows,
    )
    conn.commit()


def search(conn: sqlite3.Connection, location: str = None, severity: str = None) -> list:
    query = """SELECT notam_id, location, subject, condition, severity, description
               FROM notams WHERE 1=1"""
    params = []
    if location:
        query += " AND location = ?"
        params.append(location)
    if severity:
        query += " AND severity = ?"
        params.append(severity)
    query += " ORDER BY location, severity"
    return conn.execute(query, params).fetchall()


def counts_by_severity(conn: sqlite3.Connection) -> dict:
    rows = conn.execute("SELECT severity, COUNT(*) FROM notams GROUP BY severity").fetchall()
    return dict(rows)

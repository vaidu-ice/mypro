"""database.py - all SQLite work: BMI records and the admin account."""
import os
import sqlite3
from datetime import datetime

# always next to this file, so it works from any folder in VS Code
DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bmi_data.db")

RECORD_COLS = ["ID", "Name", "Gender", "Birthdate", "Weight (kg)", "Height (cm)",
               "BMI", "Category", "Date"]
_SELECT = "SELECT id, name, gender, birthdate, weight, height, bmi, category, date FROM bmi_records"


def _connect():
    return sqlite3.connect(DB_NAME)


def init_db():
    """Create tables; upgrade an older bmi_data.db by adding missing columns."""
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS bmi_records (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                name      TEXT NOT NULL,
                weight    REAL NOT NULL,
                height    REAL NOT NULL,
                bmi       REAL NOT NULL,
                category  TEXT NOT NULL,
                date      TEXT NOT NULL,
                gender    TEXT DEFAULT 'Not specified',
                birthdate TEXT
            )
            """
        )
        have = [r[1] for r in conn.execute("PRAGMA table_info(bmi_records)")]
        if "gender" not in have:
            conn.execute("ALTER TABLE bmi_records ADD COLUMN gender TEXT DEFAULT 'Not specified'")
        if "birthdate" not in have:
            conn.execute("ALTER TABLE bmi_records ADD COLUMN birthdate TEXT")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS admin_users (
                username        TEXT PRIMARY KEY,
                salt            TEXT NOT NULL,
                pw_hash         TEXT NOT NULL,
                failed_attempts INTEGER DEFAULT 0,
                locked_until    TEXT
            )
            """
        )


# ---------------- BMI records ----------------
def add_record(name, gender, birthdate, weight, height, bmi, category):
    """Save one record and return its new id. birthdate is a datetime.date."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO bmi_records (name, weight, height, bmi, category, date, gender, birthdate) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (name, weight, height, bmi, category, now, gender, birthdate.isoformat()),
        )
        return cur.lastrowid


def get_records():
    with _connect() as conn:
        return conn.execute(_SELECT + " ORDER BY id ASC").fetchall()


def get_records_by_ids(ids):
    """Only the given ids (used so a visitor sees only their own history)."""
    ids = [int(i) for i in ids]
    if not ids:
        return []
    marks = ",".join("?" * len(ids))
    with _connect() as conn:
        return conn.execute(_SELECT + f" WHERE id IN ({marks}) ORDER BY id ASC", ids).fetchall()


def get_history(name, birthdate_iso):
    """Admin view: all records of the same person (same name + birthdate)."""
    with _connect() as conn:
        return conn.execute(
            _SELECT + " WHERE lower(trim(name)) = lower(trim(?)) AND IFNULL(birthdate, '') = ? "
                      "ORDER BY id ASC",
            (name, birthdate_iso or ""),
        ).fetchall()


def update_record(record_id, name, gender, birthdate, weight, height, bmi, category):
    with _connect() as conn:
        conn.execute(
            "UPDATE bmi_records SET name = ?, gender = ?, birthdate = ?, weight = ?, "
            "height = ?, bmi = ?, category = ? WHERE id = ?",
            (name, gender, birthdate.isoformat(), weight, height, bmi, category, record_id),
        )


def delete_record(record_id):
    with _connect() as conn:
        conn.execute("DELETE FROM bmi_records WHERE id = ?", (record_id,))


def clear_all():
    with _connect() as conn:
        conn.execute("DELETE FROM bmi_records")
        conn.execute("DELETE FROM sqlite_sequence WHERE name = 'bmi_records'")


# ---------------- admin account (used by auth.py) ----------------
def admin_exists():
    with _connect() as conn:
        return conn.execute("SELECT 1 FROM admin_users LIMIT 1").fetchone() is not None


def get_admin(username):
    with _connect() as conn:
        return conn.execute(
            "SELECT username, salt, pw_hash, failed_attempts, locked_until "
            "FROM admin_users WHERE username = ?", (username,)
        ).fetchone()


def save_admin(username, salt, pw_hash):
    """Insert or replace the admin and clear any lock."""
    with _connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO admin_users (username, salt, pw_hash, failed_attempts, locked_until) "
            "VALUES (?, ?, ?, 0, NULL)", (username, salt, pw_hash),
        )


def set_admin_attempts(username, failed, locked_until):
    with _connect() as conn:
        conn.execute(
            "UPDATE admin_users SET failed_attempts = ?, locked_until = ? WHERE username = ?",
            (failed, locked_until, username),
        )


def delete_other_admins(keep_username):
    with _connect() as conn:
        conn.execute("DELETE FROM admin_users WHERE username != ?", (keep_username,))

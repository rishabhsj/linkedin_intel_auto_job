##> ------ Rishabh Jain : rishabhsj - Feature (SQLite Application History - replaces CSV) ------
'''
modules/db_handler.py
Replaces the original CSV-based logging with a persistent SQLite database.
Provides full CRUD operations, duplicate detection, and analytics queries.
'''

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "applied_jobs.db")


def get_connection() -> sqlite3.Connection:
    '''
    Returns a sqlite3 connection with row_factory set for dict-like access.
    Creates the DB file if it does not exist.
    '''
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    '''
    Initialises the database schema. Safe to call on every startup — uses IF NOT EXISTS.
    Creates the `applications` table if not already present.
    '''
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS applications (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id         TEXT,
            job_title      TEXT NOT NULL,
            company        TEXT NOT NULL,
            location       TEXT DEFAULT '',
            job_url        TEXT UNIQUE,
            resume         TEXT DEFAULT '',
            date_listed    TEXT DEFAULT 'Unknown',
            date_applied   TEXT NOT NULL,
            status         TEXT NOT NULL DEFAULT 'applied',
            ai_match_score INTEGER,
            salary_info    TEXT DEFAULT '',
            questions      TEXT DEFAULT '',
            notes          TEXT DEFAULT '',
            created_at     TEXT DEFAULT (datetime('now'))
        )
    ''')
    conn.commit()
    conn.close()


def insert_application(
    job_title: str,
    company: str,
    location: str = '',
    job_url: str = '',
    job_id: str = '',
    resume: str = '',
    date_listed: str = 'Unknown',
    status: str = 'applied',
    ai_match_score: int | None = None,
    salary_info: str = '',
    questions: str = '',
    notes: str = ''
) -> bool:
    '''
    Inserts a new job application record into the database.
    Returns True on success, False if the URL already exists (duplicate guard).
    - `status` valid values: "applied", "skipped", "failed"
    - `ai_match_score` is 0-100 integer from ai_scorer, or None if disabled
    '''
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO applications
                (job_id, job_title, company, location, job_url, resume,
                 date_listed, date_applied, status, ai_match_score, salary_info, questions, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            job_id, job_title, company, location, job_url, resume,
            date_listed,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            status, ai_match_score, salary_info, questions, notes
        ))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def is_already_applied(job_url: str) -> bool:
    '''
    Returns True if a record with the given job_url already exists in the database.
    Used to prevent duplicate applications across bot sessions.
    '''
    if not job_url:
        return False
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM applications WHERE job_url = ?", (job_url,))
    result = cursor.fetchone()
    conn.close()
    return result is not None


def get_all_applications(status_filter: str | None = None, limit: int = 500) -> list[dict]:
    '''
    Returns all application records as a list of dicts, ordered newest first.
    - `status_filter`: optional filter by "applied", "skipped", or "failed"
    - `limit`: max rows to return (default 500)
    '''
    conn = get_connection()
    cursor = conn.cursor()
    if status_filter:
        cursor.execute(
            "SELECT * FROM applications WHERE status = ? ORDER BY date_applied DESC LIMIT ?",
            (status_filter, limit)
        )
    else:
        cursor.execute("SELECT * FROM applications ORDER BY date_applied DESC LIMIT ?", (limit,))
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def get_applications_today() -> list[dict]:
    '''
    Returns all application records where date_applied starts with today's date.
    '''
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM applications WHERE date_applied LIKE ? ORDER BY date_applied DESC",
        (f"{today}%",)
    )
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def get_stats() -> dict:
    '''
    Returns aggregated statistics dict for the analytics dashboard and email digest.
    Keys: total, by_status, daily (last 14 days), top_companies, top_titles, avg_ai_score
    '''
    conn = get_connection()
    cursor = conn.cursor()
    stats = {}

    cursor.execute("SELECT COUNT(*) as total FROM applications")
    stats["total"] = cursor.fetchone()["total"]

    cursor.execute("SELECT status, COUNT(*) as count FROM applications GROUP BY status")
    stats["by_status"] = {row["status"]: row["count"] for row in cursor.fetchall()}

    cursor.execute('''
        SELECT DATE(date_applied) as day, COUNT(*) as count
        FROM applications
        WHERE date_applied >= DATE('now', '-14 days')
        GROUP BY day ORDER BY day ASC
    ''')
    stats["daily"] = [dict(row) for row in cursor.fetchall()]

    cursor.execute('''
        SELECT company, COUNT(*) as count FROM applications
        WHERE status = 'applied'
        GROUP BY company ORDER BY count DESC LIMIT 10
    ''')
    stats["top_companies"] = [dict(row) for row in cursor.fetchall()]

    cursor.execute('''
        SELECT job_title, COUNT(*) as count FROM applications
        WHERE status = 'applied'
        GROUP BY job_title ORDER BY count DESC LIMIT 10
    ''')
    stats["top_titles"] = [dict(row) for row in cursor.fetchall()]

    cursor.execute("SELECT AVG(ai_match_score) as avg FROM applications WHERE ai_match_score IS NOT NULL")
    row = cursor.fetchone()
    stats["avg_ai_score"] = round(row["avg"], 1) if row["avg"] else None

    conn.close()
    return stats

##<

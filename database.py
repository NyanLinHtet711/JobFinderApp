"""
database.py — SQLite setup and all DB operations for Job Tracker
"""

import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "jobs.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables if they don't exist."""
    with get_conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS jobs (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                company     TEXT    NOT NULL,
                role        TEXT    NOT NULL,
                location    TEXT,
                url         TEXT,
                salary_min  INTEGER,
                salary_max  INTEGER,
                status      TEXT    NOT NULL DEFAULT 'Applied',
                applied_at  TEXT    NOT NULL DEFAULT (date('now')),
                updated_at  TEXT    NOT NULL DEFAULT (datetime('now')),
                notes       TEXT,
                resume_used TEXT
            );

            CREATE TABLE IF NOT EXISTS interviews (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id       INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
                round        TEXT    NOT NULL,   -- e.g. 'Phone Screen', 'Technical', 'Final'
                scheduled_at TEXT    NOT NULL,
                duration_min INTEGER,
                interviewer  TEXT,
                notes        TEXT,
                outcome      TEXT                -- 'Passed', 'Failed', 'Pending'
            );

            CREATE TABLE IF NOT EXISTS contacts (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id   INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
                name     TEXT    NOT NULL,
                title    TEXT,
                email    TEXT,
                linkedin TEXT,
                notes    TEXT
            );

            CREATE TABLE IF NOT EXISTS keywords (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id  INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
                keyword TEXT    NOT NULL
            );
        """)
    print("✅  Database initialised at", DB_PATH)


# ─── JOBS ────────────────────────────────────────────────────────────────────

VALID_STATUSES = [
    "Wishlist", "Applied", "Phone Screen",
    "Interview", "Offer", "Rejected", "Withdrawn", "Accepted"
]


def add_job(company, role, location="", url="", salary_min=None,
            salary_max=None, notes="", resume_used=""):
    with get_conn() as conn:
        cur = conn.execute(
            """INSERT INTO jobs
               (company, role, location, url, salary_min, salary_max, notes, resume_used)
               VALUES (?,?,?,?,?,?,?,?)""",
            (company, role, location, url, salary_min, salary_max, notes, resume_used)
        )
        return cur.lastrowid


def update_status(job_id, status):
    if status not in VALID_STATUSES:
        raise ValueError(f"Invalid status '{status}'. Choose from: {VALID_STATUSES}")
    with get_conn() as conn:
        conn.execute(
            "UPDATE jobs SET status=?, updated_at=datetime('now') WHERE id=?",
            (status, job_id)
        )


def update_notes(job_id, notes):
    with get_conn() as conn:
        conn.execute(
            "UPDATE jobs SET notes=?, updated_at=datetime('now') WHERE id=?",
            (notes, job_id)
        )


def delete_job(job_id):
    with get_conn() as conn:
        conn.execute("DELETE FROM jobs WHERE id=?", (job_id,))


def get_job(job_id):
    with get_conn() as conn:
        return conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()


def list_jobs(status=None, company=None):
    query = "SELECT * FROM jobs WHERE 1=1"
    params = []
    if status:
        query += " AND status=?"
        params.append(status)
    if company:
        query += " AND company LIKE ?"
        params.append(f"%{company}%")
    query += " ORDER BY updated_at DESC"
    with get_conn() as conn:
        return conn.execute(query, params).fetchall()


# ─── INTERVIEWS ───────────────────────────────────────────────────────────────

def add_interview(job_id, round_name, scheduled_at, duration_min=60,
                  interviewer="", notes=""):
    with get_conn() as conn:
        cur = conn.execute(
            """INSERT INTO interviews
               (job_id, round, scheduled_at, duration_min, interviewer, notes, outcome)
               VALUES (?,?,?,?,?,?,'Pending')""",
            (job_id, round_name, scheduled_at, duration_min, interviewer, notes)
        )
        # auto-update job status
        conn.execute(
            "UPDATE jobs SET status='Interview', updated_at=datetime('now') WHERE id=?",
            (job_id,)
        )
        return cur.lastrowid


def set_interview_outcome(interview_id, outcome):
    with get_conn() as conn:
        conn.execute(
            "UPDATE interviews SET outcome=? WHERE id=?",
            (outcome, interview_id)
        )


def get_interviews(job_id):
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM interviews WHERE job_id=? ORDER BY scheduled_at",
            (job_id,)
        ).fetchall()


def upcoming_interviews(days=7):
    """Return interviews scheduled within the next N days."""
    with get_conn() as conn:
        return conn.execute(
            """SELECT i.*, j.company, j.role
               FROM interviews i JOIN jobs j ON i.job_id = j.id
               WHERE i.scheduled_at BETWEEN datetime('now') AND datetime('now', ? || ' days')
               AND i.outcome = 'Pending'
               ORDER BY i.scheduled_at""",
            (str(days),)
        ).fetchall()


# ─── CONTACTS ────────────────────────────────────────────────────────────────

def add_contact(job_id, name, title="", email="", linkedin="", notes=""):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO contacts (job_id,name,title,email,linkedin,notes) VALUES (?,?,?,?,?,?)",
            (job_id, name, title, email, linkedin, notes)
        )
        return cur.lastrowid


def get_contacts(job_id):
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM contacts WHERE job_id=?", (job_id,)
        ).fetchall()


# ─── KEYWORDS ────────────────────────────────────────────────────────────────

def add_keywords(job_id, keywords: list[str]):
    with get_conn() as conn:
        conn.executemany(
            "INSERT INTO keywords (job_id, keyword) VALUES (?,?)",
            [(job_id, kw.strip().lower()) for kw in keywords if kw.strip()]
        )


def get_keywords(job_id):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT keyword FROM keywords WHERE job_id=?", (job_id,)
        ).fetchall()
        return [r["keyword"] for r in rows]


def top_keywords(limit=20):
    """Most frequently requested skills across all jobs."""
    with get_conn() as conn:
        return conn.execute(
            """SELECT keyword, COUNT(*) as freq
               FROM keywords
               GROUP BY keyword
               ORDER BY freq DESC
               LIMIT ?""",
            (limit,)
        ).fetchall()

"""
db.py — SQLite persistence layer for SkinAI.

Mirrors the original sql/dbskin.sql schema (users, patients, analysis_reports)
so the app behaves like the MySQL-backed Next.js version, but with zero
external services required — perfect for a local demo or Streamlit Cloud.

To move to a real MySQL/Postgres instance in production, swap `sqlite3`
calls below for SQLAlchemy + your driver of choice; the function signatures
in this module are deliberately the only thing the rest of the app touches,
so the swap is isolated to this one file.
"""

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from modules.auth import hash_password

DB_PATH = Path(__file__).resolve().parent.parent / "skin_db.sqlite"


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Create tables if they don't exist and seed demo accounts."""
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                username    TEXT NOT NULL UNIQUE,
                password    TEXT NOT NULL,
                role        TEXT NOT NULL CHECK(role IN ('Doctor','Patient')),
                created_at  TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS patients (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id       INTEGER NOT NULL,
                full_name     TEXT,
                age           INTEGER,
                phone         TEXT,
                email         TEXT,
                address       TEXT,
                registered_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS analysis_reports (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_name   TEXT,
                patient_id     INTEGER,
                diagnosis      TEXT,
                confidence     TEXT,
                risk_level     TEXT CHECK(risk_level IN ('Low','Moderate','High')) DEFAULT 'Low',
                symptoms_noted TEXT,
                image_filename TEXT,
                doctor_notes   TEXT,
                analysis_date  TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE SET NULL
            );
            """
        )

        # Seed demo accounts (idempotent) — password for both is "1234"
        existing = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if existing == 0:
            demo_hash = hash_password("1234")
            conn.executemany(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                [
                    ("admin", demo_hash, "Doctor"),
                    ("patient01", demo_hash, "Patient"),
                ],
            )


# ---------------------------------------------------------------- users ----
def get_user(username: str, role: str):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE username = ? AND role = ?", (username, role)
        ).fetchone()
        return dict(row) if row else None


# ------------------------------------------------------------- patients ----
def upsert_patient(user_id: int, full_name: str, age, phone: str, email: str, address: str = ""):
    with get_conn() as conn:
        existing = conn.execute(
            "SELECT id FROM patients WHERE user_id = ?", (user_id,)
        ).fetchone()
        if existing:
            conn.execute(
                """UPDATE patients SET full_name=?, age=?, phone=?, email=?, address=?
                   WHERE user_id=?""",
                (full_name, age, phone, email, address, user_id),
            )
        else:
            conn.execute(
                """INSERT INTO patients (user_id, full_name, age, phone, email, address)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (user_id, full_name, age, phone, email, address),
            )


def get_patient_by_user(user_id: int):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM patients WHERE user_id = ?", (user_id,)
        ).fetchone()
        return dict(row) if row else None


def get_all_patients():
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT p.*, u.username FROM patients p
               JOIN users u ON p.user_id = u.id
               ORDER BY p.registered_at DESC"""
        ).fetchall()
        return [dict(r) for r in rows]


# --------------------------------------------------------------- reports ---
def insert_report(patient_name, diagnosis, confidence, risk_level, symptoms_noted,
                   image_filename=None, patient_id=None):
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO analysis_reports
               (patient_name, patient_id, diagnosis, confidence, risk_level,
                symptoms_noted, image_filename, analysis_date)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (patient_name, patient_id, diagnosis, confidence, risk_level,
             symptoms_noted, image_filename, datetime.now().isoformat(timespec="seconds")),
        )


def get_reports(limit: int = 100):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM analysis_reports ORDER BY analysis_date DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(r) for r in rows]


def update_report_notes(report_id: int, notes: str):
    with get_conn() as conn:
        conn.execute(
            "UPDATE analysis_reports SET doctor_notes = ? WHERE id = ?", (notes, report_id)
        )

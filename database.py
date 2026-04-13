"""
database.py — SQLite interface for the Events Reminder Bot.

Tables
------
events
  id          INTEGER PRIMARY KEY AUTOINCREMENT
  chat_id     INTEGER  — Telegram chat ID
  event_date  TEXT     — ISO date string YYYY-MM-DD
  description TEXT     — Free-form event description

users
  chat_id     INTEGER PRIMARY KEY
  lang        TEXT     — 'en' or 'he', defaults to 'en'
"""

import sqlite3
from datetime import date
from pathlib import Path

DB_PATH = Path(__file__).parent / "events.db"


def init_db() -> None:
    """Create all tables if they do not already exist."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id     INTEGER NOT NULL,
                event_date  TEXT    NOT NULL,
                description TEXT    NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                chat_id INTEGER PRIMARY KEY,
                lang    TEXT    NOT NULL DEFAULT 'en'
            )
        """)
        conn.commit()


# ── language preferences ───────────────────────────────────────────────────────

def get_user_lang(chat_id: int) -> str:
    """Return the user's saved language code ('en' or 'he'). Defaults to 'en'."""
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT lang FROM users WHERE chat_id = ?", (chat_id,)
        ).fetchone()
    return row[0] if row else "en"


def set_user_lang(chat_id: int, lang: str) -> None:
    """Upsert the language preference for a chat."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO users (chat_id, lang) VALUES (?, ?)
            ON CONFLICT(chat_id) DO UPDATE SET lang = excluded.lang
            """,
            (chat_id, lang),
        )
        conn.commit()


# ── events ─────────────────────────────────────────────────────────────────────

def add_event(chat_id: int, event_date: str, description: str) -> int:
    """
    Insert a new event row.
    :param event_date: ISO format string YYYY-MM-DD
    :returns: the auto-assigned row ID
    """
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "INSERT INTO events (chat_id, event_date, description) VALUES (?, ?, ?)",
            (chat_id, event_date, description),
        )
        conn.commit()
        return cursor.lastrowid


def get_events(chat_id: int) -> list[tuple]:
    """
    Return all upcoming (today or future) events for *one* chat,
    ordered by date ascending.
    Columns: (id, event_date, description)
    """
    today = date.today().isoformat()
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            """
            SELECT id, event_date, description
            FROM   events
            WHERE  chat_id = ? AND event_date >= ?
            ORDER  BY event_date
            """,
            (chat_id, today),
        ).fetchall()
    return rows


def get_all_upcoming_events() -> list[tuple]:
    """
    Return all upcoming events across every chat, joined with the user's
    language preference — used by the morning reminder job.
    Columns: (chat_id, event_date, description, lang)
    """
    today = date.today().isoformat()
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            """
            SELECT e.chat_id,
                   e.event_date,
                   e.description,
                   COALESCE(u.lang, 'en') AS lang
            FROM   events e
            LEFT   JOIN users u ON u.chat_id = e.chat_id
            WHERE  e.event_date >= ?
            ORDER  BY e.chat_id, e.event_date
            """,
            (today,),
        ).fetchall()
    return rows


def delete_expired_events() -> int:
    """
    Remove every row whose event_date is strictly before today.
    Called automatically by the morning reminder job before sending messages.
    :returns: number of rows deleted.
    """
    today = date.today().isoformat()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "DELETE FROM events WHERE event_date < ?",
            (today,),
        )
        conn.commit()
        return cursor.rowcount


def delete_event(event_id: int, chat_id: int) -> bool:
    """
    Delete a single event by its row ID, but only if it belongs to
    the requesting chat (prevents cross-user deletion).
    :returns: True if a row was deleted, False if not found / wrong chat.
    """
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "DELETE FROM events WHERE id = ? AND chat_id = ?",
            (event_id, chat_id),
        )
        conn.commit()
        return cursor.rowcount > 0

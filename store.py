#!/usr/bin/env python3
"""
Minimal, non-sensitive persistent store.

It keeps ONLY:
  tg_id, language, timestamps.

No passwords, no tokens, no session data, no PII beyond the Telegram id needed
to deliver announcements. Login sessions live in `sessions.py` (RAM only).
"""
import os
import sqlite3
import threading
import time

import config

_LOCK = threading.Lock()


def _conn():
    d = os.path.dirname(config.DB_PATH)
    if d and not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
    c = sqlite3.connect(config.DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def init():
    """Create the schema. If an older credential-bearing table exists, purge it."""
    dropped = False
    with _LOCK, _conn() as c:
        cols = [r["name"] for r in c.execute("PRAGMA table_info(users)")]
        if cols and any(k in cols for k in ("token", "uuid", "onou_token", "residence")):
            # Old schema stored credentials -> drop it entirely (no migration of secrets).
            c.execute("DROP TABLE users")
            dropped = True
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                tg_id      INTEGER PRIMARY KEY,
                lang       TEXT NOT NULL DEFAULT 'ar',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        c.commit()
    if dropped:
        # Rewrite the file so purged credential pages are not left in free space.
        try:
            with _LOCK, _conn() as c:
                c.execute("VACUUM")
        except Exception:
            pass


def touch(tg_id, lang=None):
    """Record a user (or refresh them); optionally set language."""
    tg = int(tg_id)
    now = _now()
    with _LOCK, _conn() as c:
        c.execute(
            """
            INSERT INTO users (tg_id, lang, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(tg_id) DO UPDATE SET
                lang = COALESCE(?, users.lang),
                updated_at = excluded.updated_at
            """,
            (tg, lang or config.DEFAULT_LANG, now, now, lang),
        )
        c.commit()


def get_lang(tg_id):
    with _LOCK, _conn() as c:
        row = c.execute("SELECT lang FROM users WHERE tg_id=?", (int(tg_id),)).fetchone()
    if row and row["lang"] in config.SUPPORTED_LANGS:
        return row["lang"]
    return config.DEFAULT_LANG


def set_lang(tg_id, lang):
    if lang not in config.SUPPORTED_LANGS:
        lang = config.DEFAULT_LANG
    touch(tg_id, lang)
    return lang


def all_ids():
    with _LOCK, _conn() as c:
        return [r["tg_id"] for r in c.execute("SELECT tg_id FROM users ORDER BY tg_id")]


def count():
    with _LOCK, _conn() as c:
        return c.execute("SELECT count(*) AS n FROM users").fetchone()["n"]

"""SQLite storage layer for sessions, scheduled posts, rate-limit tracking, and analytics cache."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Any, Generator

from linkedin_cli.utils import DB_PATH, ensure_config_dir

# ── Schema ──────────────────────────────────────────────────────────────────
_SCHEMA = """
CREATE TABLE IF NOT EXISTS actions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    action_type TEXT    NOT NULL,
    detail      TEXT,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS scheduled_posts (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    text         TEXT    NOT NULL,
    image_path   TEXT,
    scheduled_at TEXT    NOT NULL,
    status       TEXT    NOT NULL DEFAULT 'pending',
    created_at   TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS analytics_cache (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    post_url    TEXT,
    views       INTEGER DEFAULT 0,
    likes       INTEGER DEFAULT 0,
    comments    INTEGER DEFAULT 0,
    fetched_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS connections_cache (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    headline    TEXT,
    profile_url TEXT,
    fetched_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);
"""


class Storage:
    """Thin wrapper around a local SQLite database."""

    def __init__(self, db_path: Path = DB_PATH) -> None:
        ensure_config_dir()
        self._db_path = db_path
        self._init_db()

    # ── Connection management ───────────────────────────────────────────
    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self._db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    @contextmanager
    def _cursor(self) -> Generator[sqlite3.Cursor, None, None]:
        conn = self._connect()
        try:
            cur = conn.cursor()
            yield cur
            conn.commit()
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._cursor() as cur:
            cur.executescript(_SCHEMA)

    # ── Rate-limit tracking ─────────────────────────────────────────────
    def log_action(self, action_type: str, detail: str | None = None) -> None:
        """Record an action for rate-limit tracking."""
        with self._cursor() as cur:
            cur.execute(
                "INSERT INTO actions (action_type, detail) VALUES (?, ?)",
                (action_type, detail),
            )

    def actions_today(self) -> int:
        """Return the number of actions performed today."""
        today = date.today().isoformat()
        with self._cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) FROM actions WHERE date(created_at) = ?",
                (today,),
            )
            row = cur.fetchone()
            return row[0] if row else 0

    # ── Scheduled posts ─────────────────────────────────────────────────
    def add_scheduled_post(
        self, text: str, scheduled_at: datetime, image_path: str | None = None
    ) -> int:
        """Queue a post for future publication. Returns the row id."""
        with self._cursor() as cur:
            cur.execute(
                "INSERT INTO scheduled_posts (text, image_path, scheduled_at) VALUES (?, ?, ?)",
                (text, image_path, scheduled_at.isoformat()),
            )
            return cur.lastrowid  # type: ignore[return-value]

    def get_pending_posts(self) -> list[dict[str, Any]]:
        """Return all posts that are due and still pending."""
        now = datetime.now().isoformat()
        with self._cursor() as cur:
            cur.execute(
                "SELECT * FROM scheduled_posts WHERE status = 'pending' AND scheduled_at <= ?",
                (now,),
            )
            return [dict(row) for row in cur.fetchall()]

    def mark_post_done(self, post_id: int) -> None:
        with self._cursor() as cur:
            cur.execute(
                "UPDATE scheduled_posts SET status = 'done' WHERE id = ?",
                (post_id,),
            )

    def mark_post_failed(self, post_id: int) -> None:
        with self._cursor() as cur:
            cur.execute(
                "UPDATE scheduled_posts SET status = 'failed' WHERE id = ?",
                (post_id,),
            )

    def list_scheduled_posts(self) -> list[dict[str, Any]]:
        """Return all scheduled posts (any status), most recent first."""
        with self._cursor() as cur:
            cur.execute("SELECT * FROM scheduled_posts ORDER BY scheduled_at DESC")
            return [dict(row) for row in cur.fetchall()]

    # ── Analytics cache ─────────────────────────────────────────────────
    def cache_analytics(
        self,
        post_url: str,
        views: int = 0,
        likes: int = 0,
        comments: int = 0,
    ) -> None:
        with self._cursor() as cur:
            cur.execute(
                "INSERT INTO analytics_cache (post_url, views, likes, comments) "
                "VALUES (?, ?, ?, ?)",
                (post_url, views, likes, comments),
            )

    def get_cached_analytics(self, limit: int = 20) -> list[dict[str, Any]]:
        with self._cursor() as cur:
            cur.execute(
                "SELECT * FROM analytics_cache ORDER BY fetched_at DESC LIMIT ?",
                (limit,),
            )
            return [dict(row) for row in cur.fetchall()]

    # ── Connections cache ───────────────────────────────────────────────
    def cache_connection(self, name: str, headline: str, profile_url: str) -> None:
        with self._cursor() as cur:
            cur.execute(
                "INSERT INTO connections_cache (name, headline, profile_url) VALUES (?, ?, ?)",
                (name, headline, profile_url),
            )

    def get_cached_connections(self) -> list[dict[str, Any]]:
        with self._cursor() as cur:
            cur.execute("SELECT * FROM connections_cache ORDER BY name ASC")
            return [dict(row) for row in cur.fetchall()]

    def clear_connections_cache(self) -> None:
        with self._cursor() as cur:
            cur.execute("DELETE FROM connections_cache")

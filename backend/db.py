from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Iterator

from config import DATA_DIR, DB_PATH


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


@contextmanager
def get_db() -> Iterator[sqlite3.Connection]:
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with get_db() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS quote_cache (
                symbol TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS history_cache (
                symbol TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS news_items (
                id TEXT PRIMARY KEY,
                source TEXT NOT NULL,
                title TEXT NOT NULL,
                summary TEXT,
                title_zh TEXT,
                summary_zh TEXT,
                url TEXT,
                published_at TEXT,
                category TEXT NOT NULL,
                kind TEXT NOT NULL,
                tickers TEXT NOT NULL,
                related_themes TEXT NOT NULL,
                is_noise INTEGER NOT NULL DEFAULT 0,
                fetched_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS flow_cache (
                key TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS musk_posts (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                kind TEXT NOT NULL,
                text TEXT NOT NULL,
                text_zh TEXT,
                url TEXT,
                likes INTEGER,
                views INTEGER,
                replies INTEGER,
                reposts INTEGER,
                quote_handle TEXT,
                quote_text TEXT,
                themes TEXT NOT NULL,
                mentions TEXT NOT NULL,
                relevant INTEGER NOT NULL DEFAULT 0,
                promise INTEGER NOT NULL DEFAULT 0,
                fetched_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS musk_profile_snap (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                taken_at TEXT NOT NULL,
                followers INTEGER,
                following INTEGER,
                likes INTEGER,
                statuses INTEGER
            );
            """
        )
        cols = {row[1] for row in db.execute("PRAGMA table_info(news_items)").fetchall()}
        if "title_zh" not in cols:
            db.execute("ALTER TABLE news_items ADD COLUMN title_zh TEXT")
        if "summary_zh" not in cols:
            db.execute("ALTER TABLE news_items ADD COLUMN summary_zh TEXT")


def meta_get(key: str) -> str | None:
    with get_db() as db:
        row = db.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
        return None if row is None else row["value"]


def meta_set(key: str, value: str) -> None:
    with get_db() as db:
        db.execute(
            """
            INSERT INTO meta(key, value, updated_at) VALUES(?,?,?)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at
            """,
            (key, value, utcnow()),
        )


def cache_get(table: str, key: str) -> tuple[dict[str, Any], str] | None:
    with get_db() as db:
        row = db.execute(
            f"SELECT payload, updated_at FROM {table} WHERE symbol = ?",
            (key,),
        ).fetchone()
        if row is None:
            return None
        return json.loads(row["payload"]), row["updated_at"]


def cache_set(table: str, key: str, payload: dict[str, Any]) -> None:
    with get_db() as db:
        db.execute(
            f"""
            INSERT INTO {table}(symbol, payload, updated_at) VALUES(?,?,?)
            ON CONFLICT(symbol) DO UPDATE SET payload=excluded.payload, updated_at=excluded.updated_at
            """,
            (key, json.dumps(payload, ensure_ascii=False), utcnow()),
        )


def flow_get(key: str) -> tuple[dict[str, Any], str] | None:
    with get_db() as db:
        row = db.execute(
            "SELECT payload, updated_at FROM flow_cache WHERE key = ?",
            (key,),
        ).fetchone()
        if row is None:
            return None
        return json.loads(row["payload"]), row["updated_at"]


def flow_set(key: str, payload: dict[str, Any]) -> None:
    with get_db() as db:
        db.execute(
            """
            INSERT INTO flow_cache(key, payload, updated_at) VALUES(?,?,?)
            ON CONFLICT(key) DO UPDATE SET payload=excluded.payload, updated_at=excluded.updated_at
            """,
            (key, json.dumps(payload, ensure_ascii=False), utcnow()),
        )


def upsert_news(items: list[dict[str, Any]]) -> int:
    if not items:
        return 0
    now = utcnow()
    with get_db() as db:
        for item in items:
            db.execute(
                """
                INSERT INTO news_items(
                    id, source, title, summary, title_zh, summary_zh, url, published_at,
                    category, kind, tickers, related_themes, is_noise, fetched_at
                ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(id) DO UPDATE SET
                    title=excluded.title,
                    summary=excluded.summary,
                    title_zh=excluded.title_zh,
                    summary_zh=excluded.summary_zh,
                    category=excluded.category,
                    kind=excluded.kind,
                    tickers=excluded.tickers,
                    related_themes=excluded.related_themes,
                    is_noise=excluded.is_noise
                """,
                (
                    item["id"],
                    item["source"],
                    item["title"],
                    item.get("summary") or "",
                    item.get("title_zh") or "",
                    item.get("summary_zh") or "",
                    item.get("url") or "",
                    item.get("published_at") or "",
                    item["category"],
                    item["kind"],
                    json.dumps(item.get("tickers") or [], ensure_ascii=False),
                    json.dumps(item.get("related_themes") or [], ensure_ascii=False),
                    1 if item.get("is_noise") else 0,
                    now,
                ),
            )
    return len(items)


def list_news(limit: int = 80, include_noise: bool = True) -> list[dict[str, Any]]:
    sql = "SELECT * FROM news_items"
    if not include_noise:
        sql += " WHERE is_noise = 0"
    sql += " ORDER BY COALESCE(published_at, fetched_at) DESC LIMIT ?"
    with get_db() as db:
        rows = db.execute(sql, (limit,)).fetchall()
    out: list[dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        item["tickers"] = json.loads(item["tickers"] or "[]")
        item["related_themes"] = json.loads(item["related_themes"] or "[]")
        item["is_noise"] = bool(item["is_noise"])
        out.append(item)
    return out

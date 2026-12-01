from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from app.repository import save_work_payload

REAL_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "gallove.db"


def has_real_db() -> bool:
    """词库测试只在数据库确实含真实数据时运行。

    仅判断文件存在并不可靠：CI 环境可能只有初始化后的空库。
    """
    if not REAL_DB_PATH.exists():
        return False
    conn = sqlite3.connect(REAL_DB_PATH)
    try:
        tags = conn.execute("SELECT COUNT(*) FROM tags").fetchone()[0]
        works = conn.execute("SELECT COUNT(*) FROM works").fetchone()[0]
    except sqlite3.Error:
        return False
    finally:
        conn.close()
    return tags >= 280 and works >= 280


def add_work(
    conn: sqlite3.Connection,
    *,
    title: str,
    tags: list[str] | None = None,
    rating: float | None = 8.0,
    year: int = 2020,
    companies: list[str] | None = None,
    nsfw: bool = False,
    source: str = "manual",
    external_id: str | None = None,
) -> int:
    payload: dict[str, Any] = {
        "source": source,
        "external_id": external_id,
        "title": title,
        "description": f"{title} description",
        "release_date": f"{year}-01-01",
        "manual_rating": rating if source == "manual" else None,
        "vndb_rating": rating * 10 if source == "vndb" and rating is not None else None,
        "vndb_votecount": 100 if source == "vndb" else None,
        "bangumi_rating": rating if source == "bangumi" else None,
        "bangumi_votecount": 100 if source == "bangumi" else None,
        "nsfw": nsfw,
        "tags": [
            {"name": tag, "weight": 2.0, "spoiler": 0, "category": "cont"} for tag in tags or []
        ],
        "companies": [
            {"name": company, "role": "developer"} for company in companies or []
        ],
        "titles": [],
    }
    return save_work_payload(conn, payload)

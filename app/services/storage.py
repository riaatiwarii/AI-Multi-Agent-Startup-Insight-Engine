from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from app.models import RunListItem


class StorageService:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS pipeline_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    budget_usd REAL NOT NULL,
                    target_region TEXT NOT NULL,
                    result_json TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def save_run(
        self,
        created_at: str,
        topic: str,
        budget_usd: float,
        target_region: str,
        result: dict[str, Any],
    ) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO pipeline_runs (created_at, topic, budget_usd, target_region, result_json)
                VALUES (?, ?, ?, ?, ?)
                """,
                (created_at, topic, budget_usd, target_region, json.dumps(result)),
            )
            conn.commit()
            return int(cur.lastrowid)

    def list_runs(self, limit: int = 20) -> list[RunListItem]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, created_at, topic, budget_usd, target_region
                FROM pipeline_runs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            RunListItem(
                run_id=int(row["id"]),
                created_at=str(row["created_at"]),
                topic=str(row["topic"]),
                budget_usd=float(row["budget_usd"]),
                target_region=str(row["target_region"]),
            )
            for row in rows
        ]

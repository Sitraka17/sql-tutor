"""
progress.py
SQLite-based progress tracker. Persists exercise completions per student.
"""
from __future__ import annotations
import sqlite3
import logging
from datetime import datetime
from pathlib import Path

log = logging.getLogger(__name__)

DB_PATH = Path.home() / ".sql_tutor_progress.db"


class ProgressTracker:
    """Records and retrieves per-student exercise completion."""

    def __init__(self, student_name: str, db_path: str = str(DB_PATH)) -> None:
        self.student_name = student_name
        self._conn = sqlite3.connect(db_path)
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS attempts (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                student     TEXT    NOT NULL,
                exercise_id TEXT    NOT NULL,
                passed      INTEGER NOT NULL,
                hint_used   INTEGER NOT NULL DEFAULT 0,
                score       INTEGER NOT NULL DEFAULT 0,
                attempted_at TEXT   NOT NULL
            )
        """)
        self._conn.commit()

    def record(
        self,
        exercise_id: str,
        passed: bool,
        hint_level: int = 0,
    ) -> None:
        """Record an attempt. Score = 10 if passed with no hints, 6 with hint 1, 3 with hint 2."""
        score = 0
        if passed:
            score = {0: 10, 1: 6, 2: 3}.get(hint_level, 3)

        self._conn.execute(
            """
            INSERT INTO attempts (student, exercise_id, passed, hint_used, score, attempted_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                self.student_name,
                exercise_id,
                int(passed),
                hint_level,
                score,
                datetime.utcnow().isoformat(),
            ),
        )
        self._conn.commit()

    def is_completed(self, exercise_id: str) -> bool:
        cur = self._conn.execute(
            "SELECT 1 FROM attempts WHERE student=? AND exercise_id=? AND passed=1 LIMIT 1",
            (self.student_name, exercise_id),
        )
        return cur.fetchone() is not None

    def total_score(self) -> int:
        cur = self._conn.execute(
            "SELECT SUM(score) FROM attempts WHERE student=? AND passed=1",
            (self.student_name,),
        )
        result = cur.fetchone()[0]
        return int(result) if result else 0

    def completed_count(self) -> int:
        cur = self._conn.execute(
            """SELECT COUNT(DISTINCT exercise_id) FROM attempts
               WHERE student=? AND passed=1""",
            (self.student_name,),
        )
        return cur.fetchone()[0]

    def get_best_score(self, exercise_id: str) -> int | None:
        cur = self._conn.execute(
            "SELECT MAX(score) FROM attempts WHERE student=? AND exercise_id=? AND passed=1",
            (self.student_name, exercise_id),
        )
        result = cur.fetchone()[0]
        return int(result) if result else None

    def reset(self) -> None:
        self._conn.execute("DELETE FROM attempts WHERE student=?", (self.student_name,))
        self._conn.commit()
        log.info("Progress reset for '%s'.", self.student_name)

    def __del__(self) -> None:
        try:
            self._conn.close()
        except Exception:
            pass

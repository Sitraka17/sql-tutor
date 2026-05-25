"""
grader.py
Auto-grading engine: executes student SQL and compares to expected output.
"""
from __future__ import annotations
import logging
from dataclasses import dataclass
from typing import Literal
import duckdb
import pandas as pd

from sql_tutor.exercises import Exercise

log = logging.getLogger(__name__)


@dataclass
class GradeResult:
    passed: bool
    feedback: str
    student_df: pd.DataFrame | None = None
    expected_df: pd.DataFrame | None = None
    error: str | None = None


class Grader:
    """Executes student queries and validates against reference solutions."""

    TOLERANCE = 0.01  # 1% relative tolerance for floating-point comparisons

    def __init__(self, conn: duckdb.DuckDBPyConnection) -> None:
        self._conn = conn

    def grade(self, exercise: Exercise, student_query: str) -> GradeResult:
        """Grade a student's query against the exercise solution."""
        # Step 1: Execute student query
        try:
            student_df = self._conn.execute(student_query.strip()).df()
        except Exception as exc:
            return GradeResult(
                passed=False,
                feedback=f"SQL Error: {exc}",
                error=str(exc),
            )

        # Step 2: Execute reference solution
        try:
            expected_df = self._conn.execute(exercise.solution_query.strip()).df()
        except Exception as exc:
            log.error("Reference solution failed for %s: %s", exercise.id, exc)
            return GradeResult(
                passed=False,
                feedback="Internal error: reference solution failed. Report to instructor.",
                error=str(exc),
            )

        # Step 3: Validate based on mode
        mode = exercise.validation_mode

        if mode == "custom" and exercise.custom_validator:
            passed, msg = exercise.custom_validator(student_df, expected_df)
            return GradeResult(
                passed=passed,
                feedback=msg,
                student_df=student_df,
                expected_df=expected_df,
            )

        if mode == "row_count":
            return self._check_row_count(student_df, expected_df)

        if mode == "columns":
            return self._check_columns(student_df, expected_df)

        # Default: exact match
        return self._check_exact(student_df, expected_df)

    def _check_row_count(self, student: pd.DataFrame, expected: pd.DataFrame) -> GradeResult:
        if len(student) == len(expected):
            return GradeResult(
                passed=True,
                feedback=f"Correct! Your query returned {len(student)} rows.",
                student_df=student,
                expected_df=expected,
            )
        return GradeResult(
            passed=False,
            feedback=(
                f"Row count mismatch. Expected {len(expected)} rows, "
                f"got {len(student)}. Check your WHERE / HAVING conditions."
            ),
            student_df=student,
            expected_df=expected,
        )

    def _check_columns(self, student: pd.DataFrame, expected: pd.DataFrame) -> GradeResult:
        missing = set(expected.columns) - set(student.columns)
        extra   = set(student.columns)  - set(expected.columns)
        if missing:
            return GradeResult(
                passed=False,
                feedback=f"Missing columns: {missing}. Expected: {list(expected.columns)}",
                student_df=student,
                expected_df=expected,
            )
        if extra:
            return GradeResult(
                passed=False,
                feedback=f"Unexpected extra columns: {extra}",
                student_df=student,
                expected_df=expected,
            )
        return GradeResult(
            passed=True,
            feedback="Correct columns returned!",
            student_df=student,
            expected_df=expected,
        )

    def _check_exact(self, student: pd.DataFrame, expected: pd.DataFrame) -> GradeResult:
        # Shape check
        if student.shape != expected.shape:
            return GradeResult(
                passed=False,
                feedback=(
                    f"Shape mismatch. Expected {expected.shape}, got {student.shape}.\n"
                    f"   Check row count and column selection."
                ),
                student_df=student,
                expected_df=expected,
            )

        # Column name check (order-insensitive)
        if set(student.columns) != set(expected.columns):
            return GradeResult(
                passed=False,
                feedback=(
                    f"Column mismatch.\n"
                    f"   Expected: {sorted(expected.columns)}\n"
                    f"   Got:      {sorted(student.columns)}"
                ),
                student_df=student,
                expected_df=expected,
            )

        # Reorder student columns to match expected
        student  = student[expected.columns]

        # Reset indices for comparison
        student  = student.reset_index(drop=True)
        expected = expected.reset_index(drop=True)

        # Numeric columns: compare with tolerance
        numeric_cols = expected.select_dtypes(include="number").columns
        for col in numeric_cols:
            diff = (student[col] - expected[col]).abs()
            rel  = diff / (expected[col].abs().clip(lower=1e-8))
            if (rel > self.TOLERANCE).any():
                bad_rows = rel[rel > self.TOLERANCE].index[:3].tolist()
                return GradeResult(
                    passed=False,
                    feedback=(
                        f"Numeric mismatch in column '{col}' at rows {bad_rows}.\n"
                        f"   Check rounding or calculation formula."
                    ),
                    student_df=student,
                    expected_df=expected,
                )

        # String/date columns: exact
        str_cols = [c for c in expected.columns if c not in numeric_cols]
        for col in str_cols:
            if not (student[col].astype(str) == expected[col].astype(str)).all():
                return GradeResult(
                    passed=False,
                    feedback=f"Value mismatch in column '{col}'. Check filters or JOIN conditions.",
                    student_df=student,
                    expected_df=expected,
                )

        return GradeResult(
            passed=True,
            feedback="Perfect! Your query matches the expected output exactly.",
            student_df=student,
            expected_df=expected,
        )

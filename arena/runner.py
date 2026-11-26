"""Query execution, validation, and grading harness."""
import sqlite3
import time
import math
from typing import Dict, Any, List, Optional, Tuple
from arena.config import DEFAULT_DB_PATH
from arena.db import get_connection

class QueryResult:
    def __init__(
        self,
        columns: List[str],
        rows: List[List[Any]],
        execution_time_ms: float,
        error: Optional[str] = None
    ):
        self.columns = [c.lower() for c in columns]
        self.rows = rows
        self.execution_time_ms = execution_time_ms
        self.error = error

    def to_dict(self) -> Dict[str, Any]:
        return {
            "columns": self.columns,
            "rows": self.rows,
            "row_count": len(self.rows),
            "execution_time_ms": round(self.execution_time_ms, 2),
            "error": self.error
        }

def execute_query(conn: sqlite3.Connection, query: str, max_steps: int = 1_000_000, max_rows: int = 5000) -> QueryResult:
    """Executes a SQL query safely, guarding against hangs and measuring latency."""
    t0 = time.perf_counter()
    try:
        # Progress handler aborts runaway queries / infinite loops
        conn.set_progress_handler(lambda: 1, max_steps)
        cursor = conn.cursor()
        cursor.execute(query)
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        rows = [list(row) for row in cursor.fetchmany(max_rows)]
        conn.set_progress_handler(None, 0)
        duration = (time.perf_counter() - t0) * 1000
        return QueryResult(columns=columns, rows=rows, execution_time_ms=duration)
    except Exception as e:
        conn.set_progress_handler(None, 0)
        duration = (time.perf_counter() - t0) * 1000
        return QueryResult(columns=[], rows=[], execution_time_ms=duration, error=str(e))

def _values_match(v1: Any, v2: Any, float_tol: float = 1e-3) -> bool:
    """Robustly compares two scalar SQL values handling floats, booleans, and nulls."""
    if v1 is None and v2 is None:
        return True
    if v1 is None or v2 is None:
        return False
    if isinstance(v1, bool) or isinstance(v2, bool):
        return bool(v1) == bool(v2)
    try:
        f1, f2 = float(v1), float(v2)
        return math.isclose(f1, f2, rel_tol=float_tol, abs_tol=float_tol)
    except (ValueError, TypeError):
        pass
    return str(v1).strip().lower() == str(v2).strip().lower()

def compare_results(
    candidate: QueryResult,
    reference: QueryResult,
    enforce_row_order: bool = True,
    enforce_column_names: bool = False
) -> Dict[str, Any]:
    """Compares candidate output with ground-truth reference output."""
    if candidate.error:
        return {
            "passed": False,
            "error_type": "SQL_EXECUTION_ERROR",
            "message": f"Query execution failed: {candidate.error}",
            "candidate": candidate.to_dict(),
            "reference": reference.to_dict(),
            "diff": None
        }

    # Column count check
    if len(candidate.columns) != len(reference.columns):
        return {
            "passed": False,
            "error_type": "COLUMN_COUNT_MISMATCH",
            "message": f"Expected {len(reference.columns)} columns ({', '.join(reference.columns)}), but got {len(candidate.columns)} columns ({', '.join(candidate.columns)}).",
            "candidate": candidate.to_dict(),
            "reference": reference.to_dict(),
            "diff": None
        }

    # Column name check (if strictly required)
    if enforce_column_names and candidate.columns != reference.columns:
        return {
            "passed": False,
            "error_type": "COLUMN_NAME_MISMATCH",
            "message": f"Column names differ. Expected {reference.columns}, got {candidate.columns}.",
            "candidate": candidate.to_dict(),
            "reference": reference.to_dict(),
            "diff": None
        }

    # Row count check
    if len(candidate.rows) != len(reference.rows):
        return {
            "passed": False,
            "error_type": "ROW_COUNT_MISMATCH",
            "message": f"Row count mismatch: expected {len(reference.rows)} rows, but your query returned {len(candidate.rows)} rows.",
            "candidate": candidate.to_dict(),
            "reference": reference.to_dict(),
            "diff": {
                "expected_rows": len(reference.rows),
                "actual_rows": len(candidate.rows)
            }
        }

    # Compare row content
    if enforce_row_order:
        cand_rows = candidate.rows
        ref_rows = reference.rows
        for idx, (c_row, r_row) in enumerate(zip(cand_rows, ref_rows)):
            for col_idx, (c_val, r_val) in enumerate(zip(c_row, r_row)):
                if not _values_match(c_val, r_val):
                    col_name = reference.columns[col_idx]
                    return {
                        "passed": False,
                        "error_type": "ROW_VALUE_MISMATCH",
                        "message": f"Mismatch at row {idx + 1}, column '{col_name}'. Expected '{r_val}', but query returned '{c_val}'.",
                        "candidate": candidate.to_dict(),
                        "reference": reference.to_dict(),
                        "diff": {
                            "row_index": idx + 1,
                            "column": col_name,
                            "expected": r_val,
                            "actual": c_val
                        }
                    }
    else:
        # Sort-insensitive comparison
        matched_indices = set()
        for c_idx, c_row in enumerate(candidate.rows):
            found_match = False
            for r_idx, r_row in enumerate(reference.rows):
                if r_idx in matched_indices:
                    continue
                if all(_values_match(cv, rv) for cv, rv in zip(c_row, r_row)):
                    matched_indices.add(r_idx)
                    found_match = True
                    break
            if not found_match:
                return {
                    "passed": False,
                    "error_type": "UNMATCHED_ROW",
                    "message": f"Row in result {c_row} does not match any expected row in reference output.",
                    "candidate": candidate.to_dict(),
                    "reference": reference.to_dict(),
                    "diff": {"unmatched_row": c_row}
                }

    return {
        "passed": True,
        "error_type": None,
        "message": "All test assertions passed successfully! Excellent work.",
        "candidate": candidate.to_dict(),
        "reference": reference.to_dict(),
        "diff": None
    }

def grade_problem(
    problem_obj: Any,
    user_sql: str,
    db_path: Optional[str] = None
) -> Dict[str, Any]:
    """Grades a candidate's SQL against a Problem specification with read-only isolation."""
    conn = get_connection(db_path or str(DEFAULT_DB_PATH), read_only=True)
    try:
        ref_result = execute_query(conn, problem_obj.reference_sql)
        cand_result = execute_query(conn, user_sql)
        return compare_results(
            cand_result,
            ref_result,
            enforce_row_order=problem_obj.enforce_row_order,
            enforce_column_names=problem_obj.enforce_column_names
        )
    finally:
        conn.close()

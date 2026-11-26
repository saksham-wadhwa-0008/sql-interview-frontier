"""Database engine with cross-dialect support and custom SQL functions."""
import sqlite3
import re
import calendar
from datetime import datetime, timedelta
from typing import Optional, Tuple, List, Dict, Any

def _parse_date(val: Optional[str]) -> Optional[datetime]:
    if not val:
        return None
    val = str(val).strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y/%m/%d"):
        try:
            return datetime.strptime(val, fmt)
        except ValueError:
            continue
    return None

def _add_months(d: datetime, months: int) -> datetime:
    """Accurate calendar month arithmetic with day-clamping."""
    month_idx = d.month - 1 + months
    year = d.year + month_idx // 12
    month = month_idx % 12 + 1
    max_day = calendar.monthrange(year, month)[1]
    day = min(d.day, max_day)
    return d.replace(year=year, month=month, day=day)

def _add_years(d: datetime, years: int) -> datetime:
    """Accurate calendar year arithmetic with Feb 29 leap-day protection."""
    target_year = d.year + years
    max_day = calendar.monthrange(target_year, d.month)[1]
    day = min(d.day, max_day)
    return d.replace(year=target_year, day=day)

def sql_dateadd(part: str, number: int, date_str: str) -> Optional[str]:
    """T-SQL DATEADD(day, 5, '2026-01-01') implementation."""
    d = _parse_date(date_str)
    if not d:
        return None
    part = (part or "").lower()
    if part in ("day", "d", "dd"):
        res = d + timedelta(days=int(number))
    elif part in ("month", "m", "mm"):
        res = _add_months(d, int(number))
    elif part in ("year", "y", "yy", "yyyy"):
        res = _add_years(d, int(number))
    elif part in ("hour", "hh"):
        res = d + timedelta(hours=int(number))
    elif part in ("minute", "mi", "n"):
        res = d + timedelta(minutes=int(number))
    elif part in ("second", "s", "ss"):
        res = d + timedelta(seconds=int(number))
    else:
        res = d + timedelta(days=int(number))
    return res.strftime("%Y-%m-%d %H:%M:%S" if " " in date_str else "%Y-%m-%d")

def sql_datediff(part: str, start_str: str, end_str: str) -> Optional[int]:
    """T-SQL DATEDIFF(day, start, end) with truncation towards zero."""
    d1 = _parse_date(start_str)
    d2 = _parse_date(end_str)
    if not d1 or not d2:
        return None
    part = (part or "").lower()
    delta = d2 - d1
    total_seconds = delta.total_seconds()
    
    if part in ("day", "d", "dd"):
        return delta.days
    elif part in ("hour", "hh"):
        return int(total_seconds / 3600)
    elif part in ("minute", "mi", "n"):
        return int(total_seconds / 60)
    elif part in ("second", "s", "ss"):
        return int(total_seconds)
    elif part in ("month", "m", "mm"):
        return (d2.year - d1.year) * 12 + (d2.month - d1.month)
    elif part in ("year", "y", "yy", "yyyy"):
        return d2.year - d1.year
    return delta.days

def sql_date_diff(end_str: str, start_str: str, part: str = "DAY") -> Optional[int]:
    """BigQuery DATE_DIFF(end, start, DAY)."""
    return sql_datediff(part, start_str, end_str)

def sql_date_sub(date_str: str, days: int) -> Optional[str]:
    """Helper for BigQuery DATE_SUB(date, INTERVAL n DAY)."""
    return sql_dateadd("day", -int(days), date_str)

def sql_regexp_like(text: Optional[str], pattern: Optional[str]) -> int:
    if text is None or pattern is None:
        return 0
    return 1 if re.search(pattern, str(text)) else 0

def get_connection(db_path: Optional[str] = None, read_only: bool = False) -> sqlite3.Connection:
    """Creates a configured connection with custom functions and row factory."""
    if read_only and db_path and db_path != ":memory:":
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    else:
        conn = sqlite3.connect(db_path or ":memory:")
    
    conn.row_factory = sqlite3.Row
    conn.create_function("DATEADD", 3, sql_dateadd)
    conn.create_function("DATEDIFF", 3, sql_datediff)
    conn.create_function("DATE_DIFF", 3, sql_date_diff)
    conn.create_function("DATE_SUB", 2, sql_date_sub)
    conn.create_function("REGEXP_LIKE", 2, sql_regexp_like)
    return conn

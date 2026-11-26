"""Data model representing an interview problem in the Arena."""
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class Problem:
    id: str
    title: str
    track: str
    difficulty: str  # "Easy", "Medium", "Hard", "Elite"
    category: str    # "SQL", "Product Analytics", "ETL", "Data Modeling", "Governance"
    description: str
    schema_tables: List[str]
    hints: List[str]
    starter_sql: str
    reference_sql: str
    bigquery_notes: Optional[str] = None
    tsql_notes: Optional[str] = None
    analytical_breakdown: Optional[str] = None
    enforce_row_order: bool = True
    enforce_column_names: bool = False

# SQL & Analytics Interview Frontier - Specification

## 1. Overview & Objective
An open-source, self-contained SQL analytics practice platform and grading engine built with Python and SQLite. It tests production data engineering, analytical reasoning, and cross-dialect SQL skills across **22 curated problems in 6 industry tracks**:

1. **Hyperlocal & Food-Tech Analytics (9 challenges)**: Ranking, utilization, surge diagnostics, delivery latency decomposition, partner scorecards, cart funnel drop-off, churn feature engineering, dynamic pricing elasticity, and unit economics.
2. **Healthcare & Enterprise Claims Reconciliation (4 challenges)**: Latest revision deduplication, Gaps & Islands enrollment consolidation, source-to-target reconciliation parity, and provider outlier detection.
3. **Core Advanced SQL Patterns (3 challenges)**: 30-minute sessionization, monthly cohort retention, and recursive management hierarchies.
4. **Kimball Dimensional Modeling & Star Schema (1 challenge)**: SCD Type 2 point-in-time historical lookup and grain design.
5. **ETL / ELT Pipeline Governance (2 challenges)**: Statistical anomaly thresholds and marketing lead SLA attribution.
6. **Corporate Relations & Partnership ROI (3 challenges)**: Multi-touch partnership attribution, Tier 1 engagement stagnation, and C-suite penetration KPIs.

## 2. Architecture & Design Principles
- **Engine**: SQLite 3 augmented with deterministic Python SQL functions (`DATE_SUB`, `DATEADD`, `DATEDIFF`, `DATE_DIFF`, `REGEXP_LIKE`) so BigQuery and T-SQL idioms execute locally alongside ANSI SQL.
- **Dual Interface**:
  1. **Interactive Web Arena (`arena.server`)**: Browser workspace with live SQL runner, expected output preview, diagnostic diff table, and schema inspector.
  2. **Headless Terminal CLI (`arena.cli`)**: Command-line practice and grading interface (`list`, `show`, `schema`, `test`, `solution`).
- **Deterministic Grading Protocol**:
  - Compares candidate query results against ground-truth reference outputs.
  - Normalizes column counts, numeric precision tolerances, NULL representations, and explicit vs invariant row ordering.
  - Reports structured mismatch diagnostics (`ROW_VALUE_MISMATCH`, `COLUMN_COUNT_MISMATCH`, `ROW_COUNT_MISMATCH`).

## 3. Quality Standards
- Zero third-party Python dependencies required (runs cleanly on Python 3 standard library).
- Automated unit test suite covering dialect helpers, grading edge cases, and all 22 reference solutions.

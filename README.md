# SQL Interview Frontier - Practice Arena & Grading Engine

Interactive, zero-dependency SQL analytics practice arena featuring **22 production-grade challenges across 6 tracks** covering hyperlocal food-tech analytics, healthcare claims reconciliation, window patterns, Kimball dimensional modeling, ETL data governance, and enterprise corporate relations ROI.

Built on Python standard library + SQLite 3 with custom dialect helpers (`DATE_SUB`, `DATEADD`, `DATEDIFF`, `REGEXP_LIKE`) so BigQuery and T-SQL analytical idioms run locally alongside ANSI SQL.

---

## Quick Launch

### Option 1: Web Interface
```bash
./run_arena.sh web 8080
```
Open **[http://localhost:8080](http://localhost:8080)** for the interactive SQL workspace, live schema inspector, reference comparison, and diagnostic diff viewer.

### Option 2: Headless Terminal CLI
```bash
# List all 22 challenges across 6 tracks
./run_arena.sh cli list

# Inspect problem description and starter template
./run_arena.sh cli show SWIGGY-01

# Inspect table schema and sample rows
./run_arena.sh cli schema orders

# Test a SQL query against reference assertions
./run_arena.sh cli test SWIGGY-01 "SELECT ..."
./run_arena.sh cli test SWIGGY-01 --file solution.sql

# Reveal reference solution, BigQuery / T-SQL notes, and analytical breakdown
./run_arena.sh cli solution SWIGGY-01
```

### Option 3: Automated Verification Suite
```bash
./run_arena.sh test
```

---

## Curriculum Tracks & Problem Catalog (22 Challenges)

### Track 1: Hyperlocal & Food-Tech Analytics (9 Challenges)
- **[SWIGGY-01]** Top 5 Restaurants by Order Value in Each City (Last 30 Days) - *Dense Rank, Window Partition*
- **[SWIGGY-02]** Delivery Partner Efficiency Deep Dive (8 in 2h vs 3 in 45m) - *Route Density, Active Utilization*
- **[SWIGGY-03]** Sunday 7-9 PM 300% Spike: Demand Surge vs Data Anomaly - *Diagnostic SQL, Anomaly Detection*
- **[SWIGGY-04]** Delivery Time Jump (28m to 35m) Root Cause Decomposition - *MECE Funnel Breakdown, Prep vs Transit*
- **[SWIGGY-05]** Restaurant Partner Health Scorecard (Top 5 Core Metrics) - *SLA Variance, Cancellations, CSAT*
- **[SWIGGY-06]** 40% Cart Abandonment Funnel Drop-off Analysis - *Micro-funnel Attribution*
- **[SWIGGY-07]** Restaurant 30-Day Churn Feature Engineering Dataset - *Feature Store, Leading Churn Signals*
- **[SWIGGY-08]** Rain Demand Surge (60% Increase) & Dynamic Pricing Elasticity - *Supply Crunch, Surge Simulation*
- **[SWIGGY-09]** Two Cities with Equal Volumes but Divergent Revenue Breakdown - *AOV Decomposition, Take-Rate Economics*

### Track 2: Healthcare & Enterprise Claims Analytics (4 Challenges)
- **[HEALTHCARE-01]** Claims Deduplication & Latest Revision Extraction ($2B+ Claims Audit-Ready)
- **[HEALTHCARE-02]** Continuous Member Enrollment Consolidation (Gaps & Islands)
- **[HEALTHCARE-03]** Source-to-Target Row-Level Reconciliation (99.9% Parity Check)
- **[HEALTHCARE-04]** Provider Billing Anomaly Detection & Outlier Flagging

### Track 3: Core Advanced SQL Interview Patterns (3 Challenges)
- **[CORE-01]** App Event Sessionization (30-Minute Inactivity Window)
- **[CORE-02]** Monthly User Cohort Retention Analysis
- **[CORE-03]** Recursive Organizational Hierarchy (Management Tree & Depth)

### Track 4: Dimensional Modeling & Star Schema (1 Challenge)
- **[MODEL-01]** SCD Type 2 Point-in-Time Historical Lookup

### Track 5: ETL / ELT & Data Governance (2 Challenges)
- **[GOV-01]** Automated Data Quality Threshold & Anomaly Alert Monitor
- **[GOV-02]** Marketing Attribution & Lead Conversion SLA

### Track 6: Corporate Relations & Partnership Intelligence (3 Challenges)
- **[BAIN-01]** Strategic Partnership ROI: WEF & WSJ Commercial Impact
- **[BAIN-02]** Priority Account Relationship Stagnation (Tier 1 Engagement Gaps)
- **[BAIN-03]** C-Suite Relationship Penetration & Partner Portfolio Ranking

---

## Reference Playbooks (`playbooks/`)
1. `playbooks/swiggy_interview_master_guide.md` - Structured walkthroughs and SQL solutions for hyperlocal delivery analytics.
2. `playbooks/data_modeling_star_schema_bible.md` - Kimball dimensional architecture, SCD types, bus matrix, and grain declaration.
3. `playbooks/etl_pipeline_governance_guide.md` - Idempotency, merge/upsert, BigQuery partitioning/clustering, and reconciliation controls.
4. `playbooks/sql_patterns_cheat_sheet.md` - High-yield patterns (Gaps & Islands, Sessionization, Cohort retention, Window frames).
5. `playbooks/corporate_relations_analytics_guide.md` - Partnership ROI attribution, entity resolution, and executive relationship KPIs.

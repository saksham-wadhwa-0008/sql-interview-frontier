"""Track 2: Healthcare & Enterprise Claims Analytics Suite."""
from arena.problems.model import Problem

TRACK_NAME = "Track 2: Healthcare Claims & Enterprise Reconciliation"

PROBLEMS = [
    Problem(
        id="HEALTHCARE-01",
        title="Claims Deduplication & Latest Revision Extraction ($2B+ Claims Audit-Ready)",
        track=TRACK_NAME,
        difficulty="Medium",
        category="SQL",
        description=(
            "In large health insurance warehouses ($2B+ in claims), claims are frequently resubmitted "
            "with updated adjudication amounts. Write a query over `claims` to extract only the latest revision "
            "for each `claim_number` (based on latest `submission_date` and highest `claim_id` on ties).\n\n"
            "Return: `claim_number`, `member_id`, `provider_id`, `service_date`, `claim_amount`, `paid_amount`, `claim_status`.\n"
            "Order by `claim_number` ASC."
        ),
        schema_tables=["claims"],
        hints=[
            "Use `ROW_NUMBER() OVER (PARTITION BY claim_number ORDER BY submission_date DESC, claim_id DESC)`.",
            "Filter `WHERE rn = 1` in an outer CTE."
        ],
        starter_sql=(
            "WITH ranked_claims AS (\n"
            "    -- Assign row number per claim_number\n"
            ")\n"
            "SELECT claim_number, member_id, provider_id, service_date, claim_amount, paid_amount, claim_status\n"
            "FROM ranked_claims\n"
            "WHERE rn = 1\n"
            "ORDER BY claim_number;"
        ),
        reference_sql=(
            "WITH ranked_claims AS (\n"
            "    SELECT\n"
            "        claim_number,\n"
            "        member_id,\n"
            "        provider_id,\n"
            "        service_date,\n"
            "        claim_amount,\n"
            "        paid_amount,\n"
            "        claim_status,\n"
            "        ROW_NUMBER() OVER (\n"
            "            PARTITION BY claim_number\n"
            "            ORDER BY submission_date DESC, claim_id DESC\n"
            "        ) AS rn\n"
            "    FROM claims\n"
            ")\n"
            "SELECT\n"
            "    claim_number,\n"
            "    member_id,\n"
            "    provider_id,\n"
            "    service_date,\n"
            "    claim_amount,\n"
            "    paid_amount,\n"
            "    claim_status\n"
            "FROM ranked_claims\n"
            "WHERE rn = 1\n"
            "ORDER BY claim_number ASC;"
        ),
        bigquery_notes=(
            "In BigQuery, deduplication can be written elegantly using:\n"
            "```sql\n"
            "SELECT * EXCEPT(rn) FROM (\n"
            "  SELECT *, ROW_NUMBER() OVER(PARTITION BY claim_number ORDER BY submission_date DESC) rn\n"
            "  FROM claims\n"
            ") WHERE rn = 1;\n"
            "```\n"
            "Or with `QUALIFY ROW_NUMBER() OVER(PARTITION BY claim_number ORDER BY submission_date DESC) = 1`."
        ),
        analytical_breakdown=(
            "**Enterprise Standard**: Auditing bodies (CMS, Milliman, internal actuarial teams) "
            "strictly forbid double-counting claims. A resilient deduplication key must always account for "
            "versioning and revision timestamps."
        )
    ),
    Problem(
        id="HEALTHCARE-02",
        title="Continuous Member Enrollment Consolidation (Gaps & Islands)",
        track=TRACK_NAME,
        difficulty="Elite",
        category="SQL",
        description=(
            "Actuarial models require computing continuous spans of health insurance coverage. "
            "In `member_enrollment`, members may have adjacent or overlapping coverage periods. "
            "Write a SQL query that merges contiguous/overlapping enrollment periods for each `member_id` "
            "into unified coverage islands.\n\n"
            "Return: `member_id`, `coverage_start_date`, `coverage_end_date`.\n"
            "Order by `member_id` ASC, `coverage_start_date` ASC."
        ),
        schema_tables=["member_enrollment"],
        hints=[
            "Find if a new island starts: A new island begins if `start_date` > `MAX(end_date)` of all prior records for that member.",
            "Use `LAG` or a cumulative `MAX` over prior rows.",
            "Sum the new-island flags as a running total to create an `island_id` group.",
            "Finally, group by `member_id, island_id` and take `MIN(start_date)` and `MAX(end_date)`."
        ],
        starter_sql=(
            "-- Solve the Gaps and Islands problem for member enrollment\n"
            "WITH lagged AS (\n"
            "    SELECT\n"
            "        member_id,\n"
            "        start_date,\n"
            "        end_date,\n"
            "        MAX(end_date) OVER (\n"
            "            PARTITION BY member_id\n"
            "            ORDER BY start_date\n"
            "            ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING\n"
            "        ) AS prev_max_end\n"
            "    FROM member_enrollment\n"
            ")\n"
            "-- Finish query here\n"
        ),
        reference_sql=(
            "WITH flagged AS (\n"
            "    SELECT\n"
            "        member_id,\n"
            "        start_date,\n"
            "        end_date,\n"
            "        CASE\n"
            "            WHEN start_date <= MAX(end_date) OVER (\n"
            "                PARTITION BY member_id\n"
            "                ORDER BY start_date\n"
            "                ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING\n"
            "            ) THEN 0\n"
            "            ELSE 1\n"
            "        END AS is_new_island\n"
            "    FROM member_enrollment\n"
            "),\n"
            "island_groups AS (\n"
            "    SELECT\n"
            "        member_id,\n"
            "        start_date,\n"
            "        end_date,\n"
            "        SUM(is_new_island) OVER (\n"
            "            PARTITION BY member_id\n"
            "            ORDER BY start_date\n"
            "            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW\n"
            "        ) AS island_id\n"
            "    FROM flagged\n"
            ")\n"
            "SELECT\n"
            "    member_id,\n"
            "    MIN(start_date) AS coverage_start_date,\n"
            "    MAX(end_date) AS coverage_end_date\n"
            "FROM island_groups\n"
            "GROUP BY member_id, island_id\n"
            "ORDER BY member_id ASC, coverage_start_date ASC;"
        ),
        analytical_breakdown=(
            "**Classic Advanced Problem**: The Gaps and Islands pattern tests whether a candidate can think "
            "in window frames (`ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING`) and running accumulators. "
            "This pattern is universally tested at Google, Meta, Snowflake, and healthcare analytics firms."
        )
    ),
    Problem(
        id="HEALTHCARE-03",
        title="Source-to-Target Row-Level Reconciliation (99.9% Parity Check)",
        track=TRACK_NAME,
        difficulty="Hard",
        category="Governance",
        description=(
            "To maintain a 99.9% data reliability standard, write an automated reconciliation query "
            "comparing legacy SSIS source claims (`source_claims_ssis`) against modern BigQuery target warehouse "
            "(`target_claims_bigquery`).\n\n"
            "Detect:\n"
            "1. Missing in target\n"
            "2. Missing in source\n"
            "3. Amount discrepancies (where `billed_amount` or `paid_amount` mismatch)\n\n"
            "Return:\n"
            "- `claim_number`\n"
            "- `src_paid_amount`\n"
            "- `tgt_paid_amount`\n"
            "- `discrepancy_type` ('PAID_AMOUNT_MISMATCH', 'MISSING_IN_TARGET', 'MISSING_IN_SOURCE')\n"
            "Order by `claim_number` ASC."
        ),
        schema_tables=["source_claims_ssis", "target_claims_bigquery"],
        hints=[
            "Use a `FULL OUTER JOIN` on `claim_number`.",
            "In SQLite, simulate FULL OUTER JOIN with LEFT JOIN and UNION ALL, or query unmatched/mismatched rows directly.",
            "Since all test keys exist on both or either side, check for amount mismatch or null keys."
        ],
        starter_sql=(
            "SELECT\n"
            "    COALESCE(s.claim_number, t.claim_number) AS claim_number,\n"
            "    s.paid_amount AS src_paid_amount,\n"
            "    t.paid_amount AS tgt_paid_amount,\n"
            "    -- Classify discrepancy_type\n"
            "FROM source_claims_ssis s\n"
            "LEFT JOIN target_claims_bigquery t ON s.claim_number = t.claim_number\n"
            "WHERE s.paid_amount != t.paid_amount OR t.claim_number IS NULL;"
        ),
        reference_sql=(
            "WITH matched_and_target_missing AS (\n"
            "    SELECT\n"
            "        s.claim_number,\n"
            "        s.paid_amount AS src_paid_amount,\n"
            "        t.paid_amount AS tgt_paid_amount,\n"
            "        CASE\n"
            "            WHEN t.claim_number IS NULL THEN 'MISSING_IN_TARGET'\n"
            "            WHEN s.paid_amount != t.paid_amount THEN 'PAID_AMOUNT_MISMATCH'\n"
            "            ELSE 'MATCH'\n"
            "        END AS discrepancy_type\n"
            "    FROM source_claims_ssis s\n"
            "    LEFT JOIN target_claims_bigquery t ON s.claim_number = t.claim_number\n"
            "    WHERE t.claim_number IS NULL OR s.paid_amount != t.paid_amount\n"
            "),\n"
            "source_missing AS (\n"
            "    SELECT\n"
            "        t.claim_number,\n"
            "        NULL AS src_paid_amount,\n"
            "        t.paid_amount AS tgt_paid_amount,\n"
            "        'MISSING_IN_SOURCE' AS discrepancy_type\n"
            "    FROM target_claims_bigquery t\n"
            "    LEFT JOIN source_claims_ssis s ON t.claim_number = s.claim_number\n"
            "    WHERE s.claim_number IS NULL\n"
            ")\n"
            "SELECT claim_number, src_paid_amount, tgt_paid_amount, discrepancy_type\n"
            "FROM (\n"
            "    SELECT * FROM matched_and_target_missing\n"
            "    UNION ALL\n"
            "    SELECT * FROM source_missing\n"
            ")\n"
            "ORDER BY claim_number ASC;"
        ),
        analytical_breakdown=(
            "**Data Reconciliation Framework**: Automated pipelines should execute this query as a post-load "
            "dbt test or Airflow DQ operator. If `discrepancy_count > 0`, the DAG triggers a Slack alert "
            "and halts downstream reporting mart refresh."
        )
    ),
    Problem(
        id="HEALTHCARE-04",
        title="Provider Billing Anomaly Detection & Outlier Flagging",
        track=TRACK_NAME,
        difficulty="Medium",
        category="Product Analytics",
        description=(
            "Identify anomalous high-dollar claims for fraud, waste, and abuse (FWA) detection.\n"
            "Write a query over `claims` and `providers` that computes the average paid amount for each "
            "claim type (`claim_type`) across all paid claims (`claim_status = 'PAID'`).\n"
            "Flag any claim where `paid_amount` exceeds 1.5x the average for that claim type.\n\n"
            "Return:\n"
            "- `c.claim_id`\n"
            "- `p.provider_name`\n"
            "- `c.claim_type`\n"
            "- `c.paid_amount`\n"
            "- `type_avg_paid` (ROUND(AVG(paid_amount) OVER (PARTITION BY claim_type), 2))\n"
            "- `ratio_to_avg` (ROUND(paid_amount / AVG(paid_amount) OVER (PARTITION BY claim_type), 2))\n"
            "Filter for claims where `paid_amount > 1.5 * type_avg_paid`.\n"
            "Order by `c.claim_id` ASC."
        ),
        schema_tables=["claims", "providers"],
        hints=[
            "Compute the partition average using `AVG(paid_amount) OVER (PARTITION BY claim_type)` in a CTE.",
            "Filter `ratio_to_avg > 1.5` in the outer query."
        ],
        starter_sql=(
            "WITH claim_stats AS (\n"
            "    -- Join claims and providers, compute window average\n"
            ")\n"
            "SELECT * FROM claim_stats\n"
            "WHERE paid_amount > 1.5 * type_avg_paid\n"
            "ORDER BY claim_id;"
        ),
        reference_sql=(
            "WITH claim_stats AS (\n"
            "    SELECT\n"
            "        c.claim_id,\n"
            "        p.provider_name,\n"
            "        c.claim_type,\n"
            "        c.paid_amount,\n"
            "        ROUND(AVG(c.paid_amount) OVER (PARTITION BY c.claim_type), 2) AS type_avg_paid,\n"
            "        ROUND(c.paid_amount / AVG(c.paid_amount) OVER (PARTITION BY c.claim_type), 2) AS ratio_to_avg\n"
            "    FROM claims c\n"
            "    JOIN providers p ON c.provider_id = p.provider_id\n"
            "    WHERE c.claim_status = 'PAID'\n"
            ")\n"
            "SELECT\n"
            "    claim_id,\n"
            "    provider_name,\n"
            "    claim_type,\n"
            "    paid_amount,\n"
            "    type_avg_paid,\n"
            "    ratio_to_avg\n"
            "FROM claim_stats\n"
            "WHERE paid_amount > 1.5 * type_avg_paid\n"
            "ORDER BY claim_id ASC;"
        ),
        analytical_breakdown=(
            "**Fraud & Anomaly Analytics**: In healthcare operations, claims exceeding standard peer benchmarks "
            "trigger automated pre-payment audits or clinical documentation requests."
        )
    )
]

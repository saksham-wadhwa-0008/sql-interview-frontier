"""Track 3: Core Advanced SQL Patterns (Window Functions, Sessionization, Cohorts, Recursion)."""
from arena.problems.model import Problem

TRACK_NAME = "Track 3: Advanced SQL Interview Patterns"

PROBLEMS = [
    Problem(
        id="CORE-01",
        title="App Event Sessionization (30-Minute Inactivity Window)",
        track=TRACK_NAME,
        difficulty="Elite",
        category="SQL",
        description=(
            "A session is defined as a series of events by the same user where no two consecutive events "
            "are separated by more than 30 minutes of inactivity. If more than 30 minutes pass, a new session begins.\n\n"
            "Write a SQL query over `app_events` to assign a unique session ID (`session_id`) to each event.\n"
            "Format the session ID as `<user_id>_S<session_seq>` (e.g. '801_S1', '801_S2').\n\n"
            "Return: `event_id`, `user_id`, `event_name`, `event_timestamp`, `session_id`.\n"
            "Order by `user_id` ASC, `event_timestamp` ASC."
        ),
        schema_tables=["app_events"],
        hints=[
            "Use `LAG(event_timestamp) OVER (PARTITION BY user_id ORDER BY event_timestamp)` to find previous event timestamp.",
            "Use custom function `DATEDIFF('minute', prev_ts, event_timestamp)` or Julian day subtraction.",
            "Flag 1 if `prev_ts IS NULL OR diff_minutes > 30` else 0.",
            "Take the running `SUM(flag) OVER (PARTITION BY user_id ORDER BY event_timestamp)` to form session number.",
            "Concatenate `user_id || '_S' || session_seq`."
        ],
        starter_sql=(
            "-- App Event Sessionization with 30-minute inactivity threshold\n"
            "WITH event_lags AS (\n"
            "    -- Compute previous event timestamp\n"
            ")\n"
            "-- Finish query here\n"
        ),
        reference_sql=(
            "WITH event_lags AS (\n"
            "    SELECT\n"
            "        event_id,\n"
            "        user_id,\n"
            "        event_name,\n"
            "        event_timestamp,\n"
            "        LAG(event_timestamp) OVER (\n"
            "            PARTITION BY user_id\n"
            "            ORDER BY event_timestamp\n"
            "        ) AS prev_ts\n"
            "    FROM app_events\n"
            "),\n"
            "session_flags AS (\n"
            "    SELECT\n"
            "        event_id,\n"
            "        user_id,\n"
            "        event_name,\n"
            "        event_timestamp,\n"
            "        CASE\n"
            "            WHEN prev_ts IS NULL THEN 1\n"
            "            WHEN DATEDIFF('minute', prev_ts, event_timestamp) > 30 THEN 1\n"
            "            ELSE 0\n"
            "        END AS is_new_session\n"
            "    FROM event_lags\n"
            "),\n"
            "session_numbered AS (\n"
            "    SELECT\n"
            "        event_id,\n"
            "        user_id,\n"
            "        event_name,\n"
            "        event_timestamp,\n"
            "        SUM(is_new_session) OVER (\n"
            "            PARTITION BY user_id\n"
            "            ORDER BY event_timestamp\n"
            "            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW\n"
            "        ) AS session_num\n"
            "    FROM session_flags\n"
            ")\n"
            "SELECT\n"
            "    event_id,\n"
            "    user_id,\n"
            "    event_name,\n"
            "    event_timestamp,\n"
            "    user_id || '_S' || session_num AS session_id\n"
            "FROM session_numbered\n"
            "ORDER BY user_id ASC, event_timestamp ASC;"
        ),
        bigquery_notes=(
            "In BigQuery, use `TIMESTAMP_DIFF(event_timestamp, prev_ts, MINUTE) > 30`.\n"
            "This query is standard practice for Google Analytics 4 (GA4) raw export sessionization."
        ),
        analytical_breakdown=(
            "**Sessionization Significance**: Standard web tracking often drops session IDs due to cookie blocking. "
            "Reconstructing sessions analytically in the warehouse ensures accurate bounce rate, funnel drop-off, "
            "and attribution modeling."
        )
    ),
    Problem(
        id="CORE-02",
        title="Monthly User Cohort Retention Analysis",
        track=TRACK_NAME,
        difficulty="Hard",
        category="Product Analytics",
        description=(
            "Track customer retention across monthly cohorts. Using `user_transactions`:\n"
            "1. Determine each user's cohort month (month of their first transaction, e.g. '2026-08').\n"
            "2. For each cohort, calculate the total initial distinct users in Month 0 (`cohort_size`).\n"
            "3. Calculate the number of those users who were active in Month 1 ('2026-09') and compute the retention percentage.\n\n"
            "Return: `cohort_month`, `cohort_size`, `retained_month_1_users`, `retention_rate_pct` (rounded to 1 decimal place).\n"
            "Order by `cohort_month` ASC."
        ),
        schema_tables=["user_transactions"],
        hints=[
            "Find first transaction date per user using `MIN(txn_date)` or `strftime('%Y-%m', MIN(txn_date))`.",
            "Join back with user transactions to find activity in subsequent months.",
            "Use `COUNT(DISTINCT user_id)`."
        ],
        starter_sql=(
            "-- Cohort retention analysis\n"
            "WITH user_first_txn AS (\n"
            "    SELECT user_id, strftime('%Y-%m', MIN(txn_date)) AS cohort_month\n"
            "    FROM user_transactions\n"
            "    GROUP BY user_id\n"
            ")\n"
            "-- Finish query here\n"
        ),
        reference_sql=(
            "WITH user_first_txn AS (\n"
            "    SELECT\n"
            "        user_id,\n"
            "        strftime('%Y-%m', MIN(txn_date)) AS cohort_month\n"
            "        FROM user_transactions\n"
            "        GROUP BY user_id\n"
            "),\n"
            "cohort_activity AS (\n"
            "    SELECT\n"
            "        uf.cohort_month,\n"
            "        uf.user_id,\n"
            "        MAX(CASE WHEN strftime('%Y-%m', t.txn_date) = '2026-09' THEN 1 ELSE 0 END) AS active_in_month_1\n"
            "    FROM user_first_txn uf\n"
            "    JOIN user_transactions t ON uf.user_id = t.user_id\n"
            "    GROUP BY uf.cohort_month, uf.user_id\n"
            ")\n"
            "SELECT\n"
            "    cohort_month,\n"
            "    COUNT(DISTINCT user_id) AS cohort_size,\n"
            "    SUM(active_in_month_1) AS retained_month_1_users,\n"
            "    ROUND(SUM(active_in_month_1) * 100.0 / COUNT(DISTINCT user_id), 1) AS retention_rate_pct\n"
            "FROM cohort_activity\n"
            "GROUP BY cohort_month\n"
            "ORDER BY cohort_month ASC;"
        ),
        analytical_breakdown=(
            "**Cohort Curve Interpretation**: A flat cohort retention curve (e.g. Month 1 -> Month 3 stabilizing > 40%) "
            "proves product-market fit. A decaying curve indicates churn leaky bucket syndrome."
        )
    ),
    Problem(
        id="CORE-03",
        title="Recursive Organizational Hierarchy (Management Tree & Depth)",
        track=TRACK_NAME,
        difficulty="Hard",
        category="SQL",
        description=(
            "Traverse an organizational hierarchy using a Recursive Common Table Expression (CTE).\n"
            "Using `employee_hierarchy`:\n"
            "- Start with the top executive (`manager_id IS NULL`), setting `hierarchy_level = 1` and `path = name`.\n"
            "- Recursively traverse down to all direct and indirect reports, incrementing `hierarchy_level` "
            "and appending `path || ' -> ' || child.name`.\n\n"
            "Return: `emp_id`, `name`, `department`, `hierarchy_level`, `path`.\n"
            "Order by `hierarchy_level` ASC, `emp_id` ASC."
        ),
        schema_tables=["employee_hierarchy"],
        hints=[
            "Define a recursive CTE with base case `WHERE manager_id IS NULL`.",
            "UNION ALL with `employee_hierarchy` joined on `e.manager_id = r.emp_id`."
        ],
        starter_sql=(
            "WITH RECURSIVE org_tree AS (\n"
            "    -- Base case: Top executive\n"
            "    SELECT\n"
            "        emp_id,\n"
            "        name,\n"
            "        department,\n"
            "        1 AS hierarchy_level,\n"
            "        CAST(name AS TEXT) AS path\n"
            "    FROM employee_hierarchy\n"
            "    WHERE manager_id IS NULL\n"
            "\n"
            "    UNION ALL\n"
            "\n"
            "    -- Recursive step\n"
            "    SELECT\n"
            "        -- Finish recursive step\n"
            ")\n"
            "SELECT * FROM org_tree ORDER BY hierarchy_level, emp_id;"
        ),
        reference_sql=(
            "WITH RECURSIVE org_tree AS (\n"
            "    SELECT\n"
            "        emp_id,\n"
            "        name,\n"
            "        department,\n"
            "        1 AS hierarchy_level,\n"
            "        CAST(name AS TEXT) AS path\n"
            "    FROM employee_hierarchy\n"
            "    WHERE manager_id IS NULL\n"
            "\n"
            "    UNION ALL\n"
            "\n"
            "    SELECT\n"
            "        e.emp_id,\n"
            "        e.name,\n"
            "        e.department,\n"
            "        r.hierarchy_level + 1 AS hierarchy_level,\n"
            "        r.path || ' -> ' || e.name AS path\n"
            "    FROM employee_hierarchy e\n"
            "    JOIN org_tree r ON e.manager_id = r.emp_id\n"
            ")\n"
            "SELECT\n"
            "    emp_id,\n"
            "    name,\n"
            "    department,\n"
            "    hierarchy_level,\n"
            "    path\n"
            "FROM org_tree\n"
            "ORDER BY hierarchy_level ASC, emp_id ASC;"
        ),
        analytical_breakdown=(
            "**Use Cases for Recursive CTEs**: Essential for category taxonomy rollups, bill of materials (BOM), "
            "lineage graph traversal, and organizational approval workflows."
        )
    )
]

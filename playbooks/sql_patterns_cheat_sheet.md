# High-Yield SQL Interview Patterns & Cheat Sheet

> *Quick-recall SQL formulas and window patterns for analytics engineering screenings.*

---

## 1. Window Functions Cheat Sheet

| Function | Behavior on Ties | Example Output for [100, 100, 80] | Typical Use Case |
|---|---|---|---|
| `ROW_NUMBER()` | Arbitrary sequential integer | `1, 2, 3` | Deduplication (`WHERE rn = 1`) |
| `RANK()` | Same rank for ties, skips subsequent | `1, 1, 3` | Competitions, Olympic medals |
| `DENSE_RANK()` | Same rank for ties, NO gap | `1, 1, 2` | Top N by revenue/order value |
| `NTILE(n)` | Divides into $n$ balanced buckets | `1, 1, 2, 2` | Percentiles, Quartiles (IQR) |

### Window Frames: Physical (`ROWS`) vs Logical (`RANGE`)
```sql
-- Rolling 7-day average (including today + past 6 records)
AVG(amount) OVER (
    PARTITION BY user_id
    ORDER BY txn_date
    ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
) AS rolling_7d_avg

-- Running total from beginning of time to current row
SUM(amount) OVER (
    PARTITION BY user_id
    ORDER BY txn_date
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
) AS running_cumulative_total
```

---

## 2. Gaps and Islands (The #1 Advanced SQL Interview Problem)

### Problem Statement:
Find contiguous periods (islands) or missing intervals (gaps) in sequential data (e.g. daily logins, insurance enrollment).

### Method 1: The Row Number Difference Trick (For Discrete Daily Sequences)
If dates are consecutive, `date - row_number()` produces a constant group key!
```sql
WITH numbered AS (
    SELECT
        user_id,
        login_date,
        ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) AS rn
    FROM user_logins
),
grouped AS (
    SELECT
        user_id,
        login_date,
        -- Subtract rn days from login_date
        DATEADD(day, -rn, login_date) AS island_id
    FROM numbered
)
SELECT
    user_id,
    MIN(login_date) AS streak_start,
    MAX(login_date) AS streak_end,
    COUNT(*) AS streak_length_days
FROM grouped
GROUP BY user_id, island_id
ORDER BY streak_length_days DESC;
```

### Method 2: The Running Flag Accumulator (For Overlapping Date Spans)
```sql
WITH marked_starts AS (
    SELECT
        member_id,
        start_date,
        end_date,
        CASE
            WHEN start_date <= MAX(end_date) OVER (
                PARTITION BY member_id
                ORDER BY start_date
                ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
            ) THEN 0
            ELSE 1
        END AS is_new_island
    FROM member_enrollment
),
island_numbered AS (
    SELECT
        member_id,
        start_date,
        end_date,
        SUM(is_new_island) OVER (
            PARTITION BY member_id
            ORDER BY start_date
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS island_id
    FROM marked_starts
)
SELECT
    member_id,
    MIN(start_date) AS coverage_start,
    MAX(end_date) AS coverage_end
FROM island_numbered
GROUP BY member_id, island_id;
```

---

## 3. Sessionization Pattern (30-Min Inactivity Window)

```sql
WITH event_intervals AS (
    SELECT
        user_id,
        event_name,
        event_timestamp,
        CASE
            WHEN TIMESTAMP_DIFF(
                event_timestamp,
                LAG(event_timestamp) OVER (PARTITION BY user_id ORDER BY event_timestamp),
                MINUTE
            ) > 30 OR LAG(event_timestamp) OVER (PARTITION BY user_id ORDER BY event_timestamp) IS NULL
            THEN 1
            ELSE 0
        END AS is_new_session
    FROM events
)
SELECT
    user_id,
    event_name,
    event_timestamp,
    SUM(is_new_session) OVER (
        PARTITION BY user_id 
        ORDER BY event_timestamp 
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS session_id
FROM event_intervals;
```

---

## 4. Monthly Cohort Retention Matrix Template

```sql
WITH user_first_month AS (
    SELECT
        user_id,
        DATE_TRUNC(MIN(order_date), MONTH) AS cohort_month
    FROM orders
    GROUP BY user_id
),
monthly_activities AS (
    SELECT DISTINCT
        user_id,
        DATE_TRUNC(order_date, MONTH) AS activity_month
    FROM orders
),
cohort_size AS (
    SELECT cohort_month, COUNT(DISTINCT user_id) AS total_users
    FROM user_first_month
    GROUP BY 1
)
SELECT
    f.cohort_month,
    c.total_users AS cohort_size,
    DATE_DIFF(a.activity_month, f.cohort_month, MONTH) AS month_number,
    COUNT(DISTINCT a.user_id) AS active_users,
    ROUND(COUNT(DISTINCT a.user_id) * 100.0 / c.total_users, 1) AS retention_rate_pct
FROM user_first_month f
JOIN monthly_activities a ON f.user_id = a.user_id
JOIN cohort_size c ON f.cohort_month = c.cohort_month
GROUP BY 1, 2, 3
ORDER BY cohort_month, month_number;
```

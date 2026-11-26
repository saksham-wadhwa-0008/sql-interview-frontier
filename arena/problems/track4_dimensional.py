"""Track 4: Dimensional Modeling & Star Schema (Kimball Methodology)."""
from arena.problems.model import Problem

TRACK_NAME = "Track 4: Dimensional Modeling & Star Schema"

PROBLEMS = [
    Problem(
        id="MODEL-01",
        title="SCD Type 2 Point-in-Time Historical Lookup",
        track=TRACK_NAME,
        difficulty="Medium",
        category="Data Modeling",
        description=(
            "In Slowly Changing Dimension Type 2 (SCD2), changes in dimensional attributes create new version rows "
            "with `effective_start_date` and `effective_end_date`.\n\n"
            "Given `dim_customer_scd2` and a lookup request for customer `5001` on two specific historical dates:\n"
            "- '2024-06-15' (Order 1)\n"
            "- '2025-10-01' (Order 2)\n\n"
            "Write a query that determines the historical `city` and `tier` of customer `5001` at each point in time.\n"
            "Return: `lookup_date`, `customer_id`, `city`, `tier`.\n"
            "Order by `lookup_date` ASC."
        ),
        schema_tables=["dim_customer_scd2"],
        hints=[
            "Use a CTE or UNION to create the two target lookup dates.",
            "Join with `dim_customer_scd2` on `c.customer_id = 5001` and `l.lookup_date BETWEEN c.effective_start_date AND c.effective_end_date`."
        ],
        starter_sql=(
            "WITH dates (lookup_date) AS (\n"
            "    VALUES ('2024-06-15'), ('2025-10-01')\n"
            ")\n"
            "SELECT\n"
            "    d.lookup_date,\n"
            "    c.customer_id,\n"
            "    c.city,\n"
            "    c.tier\n"
            "FROM dates d\n"
            "-- Complete join condition\n"
        ),
        reference_sql=(
            "WITH dates (lookup_date) AS (\n"
            "    VALUES ('2024-06-15'), ('2025-10-01')\n"
            ")\n"
            "SELECT\n"
            "    d.lookup_date,\n"
            "    c.customer_id,\n"
            "    c.city,\n"
            "    c.tier\n"
            "FROM dates d\n"
            "JOIN dim_customer_scd2 c\n"
            "  ON c.customer_id = 5001\n"
            " AND d.lookup_date >= c.effective_start_date\n"
            " AND d.lookup_date <= c.effective_end_date\n"
            "ORDER BY d.lookup_date ASC;"
        ),
        analytical_breakdown=(
            "**SCD Type 2 vs Type 1 in BI Reporting**:\n"
            "- **Type 1 (Overwrite)**: Loses history. If a user moved from Bangalore to Gurgaon in 2025, a Type 1 model will attribute their 2024 revenue to Gurgaon (distorting city GMV).\n"
            "- **Type 2 (Versioned)**: Preserves historical accuracy. The fact table joins to the dimension using surrogate keys or point-in-time timestamp windows."
        )
    )
]

"""Track 5: ETL / ELT Architecture, Data Quality & Governance."""
from arena.problems.model import Problem

TRACK_NAME = "Track 5: ETL / ELT & Data Governance"

PROBLEMS = [
    Problem(
        id="GOV-01",
        title="Automated Data Quality Threshold & Anomaly Alert Monitor",
        track=TRACK_NAME,
        difficulty="Medium",
        category="Governance",
        description=(
            "In production BI engineering, automated data quality monitors run post-ingestion to halt reporting pipelines.\n"
            "Write a data quality audit query over `orders` validating the following assertions:\n"
            "1. `total_rows`: Count of all orders.\n"
            "2. `null_partner_count`: Count of delivered orders (`order_status = 'DELIVERED'`) where `partner_id` is NULL.\n"
            "3. `negative_amount_count`: Count of orders where `total_order_value < 0`.\n"
            "4. `excessive_delivery_time_count`: Count of delivered orders where `delivery_time_mins > 120`.\n"
            "5. `pipeline_status`: Return 'FAIL_ALERT' if any test fails (null_partner_count > 0 OR negative_amount_count > 0 OR excessive_delivery_time_count > 0), else 'PASS_CLEAN'."
        ),
        schema_tables=["orders"],
        hints=[
            "Use conditional aggregation with `COUNT(CASE WHEN ... THEN 1 END)`.",
            "Use a `CASE WHEN` statement for the final pipeline status."
        ],
        starter_sql=(
            "SELECT\n"
            "    COUNT(*) AS total_rows,\n"
            "    -- Calculate check counts\n"
            "    -- Determine pipeline_status\n"
            "FROM orders;"
        ),
        reference_sql=(
            "SELECT\n"
            "    COUNT(*) AS total_rows,\n"
            "    COUNT(CASE WHEN order_status = 'DELIVERED' AND partner_id IS NULL THEN 1 END) AS null_partner_count,\n"
            "    COUNT(CASE WHEN total_order_value < 0 THEN 1 END) AS negative_amount_count,\n"
            "    COUNT(CASE WHEN order_status = 'DELIVERED' AND delivery_time_mins > 120 THEN 1 END) AS excessive_delivery_time_count,\n"
            "    CASE\n"
            "        WHEN COUNT(CASE WHEN order_status = 'DELIVERED' AND partner_id IS NULL THEN 1 END) > 0\n"
            "          OR COUNT(CASE WHEN total_order_value < 0 THEN 1 END) > 0\n"
            "          OR COUNT(CASE WHEN order_status = 'DELIVERED' AND delivery_time_mins > 120 THEN 1 END) > 0\n"
            "        THEN 'FAIL_ALERT'\n"
            "        ELSE 'PASS_CLEAN'\n"
            "    END AS pipeline_status\n"
            "FROM orders;"
        ),
        analytical_breakdown=(
            "**Data Contracts & Production Resilience**: Rather than allowing corrupted data to flow into executive "
            "dashboards, modern data platforms enforce automated circuit breakers (dbt test / Great Expectations / Soda SQL). "
            "If circuit breakers trip, DAGs alert on-call data engineers before stakeholders open morning reports."
        )
    ),
    Problem(
        id="GOV-02",
        title="Marketing Attribution & Lead Conversion SLA (Salesforce Marketing Cloud)",
        track=TRACK_NAME,
        difficulty="Medium",
        category="ETL",
        description=(
            "Analyze lead conversion velocity across marketing campaigns. Using `marketing_leads` and `campaigns`:\n"
            "Compute for each campaign:\n"
            "- `campaign_name`\n"
            "- `total_leads`\n"
            "- `converted_leads` (COUNT of leads with status 'CONVERTED')\n"
            "- `conversion_rate_pct` (ROUND(converted_leads * 100.0 / total_leads, 1))\n"
            "- `avg_conversion_hours`:\n"
            "  `ROUND(AVG(DATEDIFF('hour', created_at, converted_at)), 1)` for converted leads.\n"
            "Group by `c.campaign_name` and order by `conversion_rate_pct` DESC."
        ),
        schema_tables=["marketing_leads", "campaigns"],
        hints=[
            "Join `campaigns` and `marketing_leads` on `campaign_id`.",
            "Use custom function `DATEDIFF('hour', created_at, converted_at)`."
        ],
        starter_sql=(
            "SELECT\n"
            "    c.campaign_name,\n"
            "    COUNT(l.lead_id) AS total_leads,\n"
            "    -- Compute converted_leads, conversion_rate_pct, and avg_conversion_hours\n"
            "FROM campaigns c\n"
            "JOIN marketing_leads l ON c.campaign_id = l.campaign_id\n"
            "GROUP BY c.campaign_name\n"
            "ORDER BY conversion_rate_pct DESC;"
        ),
        reference_sql=(
            "SELECT\n"
            "    c.campaign_name,\n"
            "    COUNT(l.lead_id) AS total_leads,\n"
            "    COUNT(CASE WHEN l.status = 'CONVERTED' THEN 1 END) AS converted_leads,\n"
            "    ROUND(COUNT(CASE WHEN l.status = 'CONVERTED' THEN 1 END) * 100.0 / COUNT(l.lead_id), 1) AS conversion_rate_pct,\n"
            "    ROUND(AVG(CASE WHEN l.status = 'CONVERTED' THEN DATEDIFF('hour', l.created_at, l.converted_at) END), 1) AS avg_conversion_hours\n"
            "FROM campaigns c\n"
            "JOIN marketing_leads l ON c.campaign_id = l.campaign_id\n"
            "GROUP BY c.campaign_name\n"
            "ORDER BY conversion_rate_pct DESC;"
        ),
        analytical_breakdown=(
            "**Attribution & Lead SLA**: Marketing teams need both lead volume and lead velocity. "
            "A campaign generating high leads but taking > 72 hours to convert indicates unqualified traffic "
            "or sales SDR bottlenecks."
        )
    )
]

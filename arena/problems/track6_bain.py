"""Track 6: Enterprise Corporate Relations & Partnership ROI Suite."""
from arena.problems.model import Problem

TRACK_NAME = "Track 6: Corporate Relations & Partnership ROI"

PROBLEMS = [
    Problem(
        id="BAIN-01",
        title="Strategic Partnership ROI: WEF & WSJ Commercial Impact",
        track=TRACK_NAME,
        difficulty="Hard",
        category="Commercial Strategy",
        description=(
            "Enterprise leadership invests $3.7M annually across strategic partnership platforms like the World Economic Forum (WEF) "
            "and Wall Street Journal (WSJ). The Corporate Relations team needs to assess the commercial ROI of each partnership.\n\n"
            "An opportunity is considered 'Partnership-Influenced' if the account had at least one executive engagement "
            "and the opportunity was created after the engagement date.\n\n"
            "Write a query calculating for each strategic partnership platform:\n"
            "- `platform_name`\n"
            "- `annual_sponsorship_usd`\n"
            "- `total_engagements` (count of distinct `engagement_id`)\n"
            "- `c_suite_participants` (count of distinct `c.contact_id` where `c.c_suite_flag = 1`)\n"
            "- `closed_won_revenue_usd` (SUM of `o.contract_value_usd` where `o.pipeline_stage = 'Closed Won'`)\n"
            "- `roi_multiple` (ROUND(closed_won_revenue_usd / annual_sponsorship_usd, 2))\n\n"
            "Order by `closed_won_revenue_usd` DESC."
        ),
        schema_tables=["strategic_partnerships", "partner_engagements", "bain_contacts", "commercial_opportunities"],
        hints=[
            "Join `strategic_partnerships` with `partner_engagements` on `partnership_id`.",
            "Join `partner_engagements` with `bain_contacts` on `contact_id`.",
            "Join with `commercial_opportunities` on `e.account_id = o.account_id` where `o.created_date >= e.engagement_date` and `o.pipeline_stage = 'Closed Won'`.",
            "Use distinct counts to avoid cartesian inflation if contacts had multiple meetings."
        ],
        starter_sql=(
            "-- Corporate Relations: Strategic Partnership ROI\n"
            "SELECT\n"
            "    sp.platform_name,\n"
            "    sp.annual_sponsorship_usd,\n"
            "    COUNT(DISTINCT pe.engagement_id) AS total_engagements,\n"
            "    -- Calculate c_suite_participants, closed_won_revenue_usd, and roi_multiple\n"
            "FROM strategic_partnerships sp\n"
            "LEFT JOIN partner_engagements pe ON sp.partnership_id = pe.partnership_id\n"
            "-- Finish joins and grouping\n"
            "ORDER BY closed_won_revenue_usd DESC;"
        ),
        reference_sql=(
            "WITH partner_opps AS (\n"
            "    SELECT DISTINCT\n"
            "        pe.partnership_id,\n"
            "        o.opp_id,\n"
            "        o.contract_value_usd\n"
            "    FROM partner_engagements pe\n"
            "    JOIN commercial_opportunities o \n"
            "      ON pe.account_id = o.account_id \n"
            "     AND o.created_date >= pe.engagement_date\n"
            "    WHERE o.pipeline_stage = 'Closed Won'\n"
            "),\n"
            "revenue_summary AS (\n"
            "    SELECT\n"
            "        partnership_id,\n"
            "        SUM(contract_value_usd) AS closed_won_revenue_usd\n"
            "    FROM partner_opps\n"
            "    GROUP BY partnership_id\n"
            ")\n"
            "SELECT\n"
            "    sp.platform_name,\n"
            "    sp.annual_sponsorship_usd,\n"
            "    COUNT(DISTINCT pe.engagement_id) AS total_engagements,\n"
            "    COUNT(DISTINCT CASE WHEN c.c_suite_flag = 1 THEN c.contact_id END) AS c_suite_participants,\n"
            "    COALESCE(rs.closed_won_revenue_usd, 0.0) AS closed_won_revenue_usd,\n"
            "    ROUND(COALESCE(rs.closed_won_revenue_usd, 0.0) / sp.annual_sponsorship_usd, 2) AS roi_multiple\n"
            "FROM strategic_partnerships sp\n"
            "LEFT JOIN partner_engagements pe ON sp.partnership_id = pe.partnership_id\n"
            "LEFT JOIN bain_contacts c ON pe.contact_id = c.contact_id\n"
            "LEFT JOIN revenue_summary rs ON sp.partnership_id = rs.partnership_id\n"
            "GROUP BY sp.partnership_id, sp.platform_name, sp.annual_sponsorship_usd, rs.closed_won_revenue_usd\n"
            "ORDER BY closed_won_revenue_usd DESC;"
        ),
        analytical_breakdown=(
            "**Executive Leadership Talking Points**:\n"
            "1. **Attribution Nuance (Influenced vs Sourced)**: Strategic partnerships like Davos rarely *originate* cold contracts; "
            "their true value is *pipeline acceleration* and *relationship fortification* for high-stake C-Suite mandates.\n"
            "2. **Avoiding Cartesian Duplication**: Multiple contacts from Novartis attending Davos sessions must not multiply the contract value. "
            "Always aggregate opportunities at the distinct `(partnership_id, opp_id)` grain before summing."
        )
    ),
    Problem(
        id="BAIN-02",
        title="Priority Account Relationship Stagnation (Tier 1 Engagement Gaps)",
        track=TRACK_NAME,
        difficulty="Medium",
        category="Client Intelligence",
        description=(
            "The Global Operating Committee needs to detect Tier 1 Priority client accounts that are at risk of relationship stagnation.\n"
            "Find all 'Tier 1 Priority' accounts (`bain_accounts.tier = 'Tier 1 Priority'`) that have active pipeline opportunities "
            "or won contracts (`commercial_opportunities`), but have had **zero partner engagements** logged in the first half of 2026.\n\n"
            "Return:\n"
            "- `account_id`\n"
            "- `company_name`\n"
            "- `industry`\n"
            "- `relationship_partner`\n"
            "- `active_pipeline_value_usd` (SUM of contracts with pipeline_stage IN ('Proposal', 'Negotiation', 'Closed Won'))\n"
            "Order by `active_pipeline_value_usd` DESC."
        ),
        schema_tables=["bain_accounts", "partner_engagements", "commercial_opportunities"],
        hints=[
            "Filter `tier = 'Tier 1 Priority'`.",
            "Use `NOT EXISTS` or `LEFT JOIN ... WHERE engagement_id IS NULL` to find accounts with zero engagements in 2026.",
            "Join `commercial_opportunities` and sum contract values."
        ],
        starter_sql=(
            "-- Identify unengaged Tier 1 priority accounts\n"
            "SELECT\n"
            "    a.account_id,\n"
            "    a.company_name,\n"
            "    a.industry,\n"
            "    a.relationship_partner,\n"
            "    SUM(o.contract_value_usd) AS active_pipeline_value_usd\n"
            "FROM bain_accounts a\n"
            "JOIN commercial_opportunities o ON a.account_id = o.account_id\n"
            "-- Complete filter for Tier 1 and zero engagements\n"
            "GROUP BY a.account_id, a.company_name, a.industry, a.relationship_partner\n"
            "ORDER BY active_pipeline_value_usd DESC;"
        ),
        reference_sql=(
            "SELECT\n"
            "    a.account_id,\n"
            "    a.company_name,\n"
            "    a.industry,\n"
            "    a.relationship_partner,\n"
            "    SUM(o.contract_value_usd) AS active_pipeline_value_usd\n"
            "FROM bain_accounts a\n"
            "JOIN commercial_opportunities o ON a.account_id = o.account_id\n"
            "WHERE a.tier = 'Tier 1 Priority'\n"
            "  AND o.pipeline_stage IN ('Proposal', 'Negotiation', 'Closed Won')\n"
            "  AND NOT EXISTS (\n"
            "      SELECT 1 FROM partner_engagements pe\n"
            "      WHERE pe.account_id = a.account_id\n"
            "        AND pe.engagement_date >= '2026-01-01'\n"
            "        AND pe.engagement_date <= '2026-06-30'\n"
            "  )\n"
            "GROUP BY a.account_id, a.company_name, a.industry, a.relationship_partner\n"
            "ORDER BY active_pipeline_value_usd DESC;"
        ),
        analytical_breakdown=(
            "**Consulting Context**: In relationship management, silence is churn risk. If a Tier 1 account has $5M in open proposals "
            "but no partner touchpoints at key forums (Davos/WSJ/bilaterals), the Relationship Lead Partner must receive an automated "
            "trigger to schedule an executive dinner or CEO briefing."
        )
    ),
    Problem(
        id="BAIN-03",
        title="C-Suite Relationship Penetration & Partner Portfolio Ranking",
        track=TRACK_NAME,
        difficulty="Medium",
        category="KPI Design",
        description=(
            "Design an Executive Relationship Depth KPI for Senior Relationship Partners.\n"
            "For each `relationship_partner` across all client accounts (`is_client = 1`):\n"
            "Calculate:\n"
            "- `relationship_partner`\n"
            "- `total_managed_accounts` (count of distinct accounts)\n"
            "- `total_contacts` (count of distinct contacts)\n"
            "- `c_suite_contacts` (count of contacts where `c_suite_flag = 1`)\n"
            "- `c_suite_penetration_pct`:\n"
            "  `ROUND(c_suite_contacts * 100.0 / NULLIF(total_contacts, 0), 1)`\n"
            "- `total_portfolio_revenue_usd`:\n"
            "  `ROUND(COALESCE(SUM(o.contract_value_usd), 0), 2)` for 'Closed Won' opportunities.\n\n"
            "Order by `total_portfolio_revenue_usd` DESC, `c_suite_penetration_pct` DESC."
        ),
        schema_tables=["bain_accounts", "bain_contacts", "commercial_opportunities"],
        hints=[
            "Join `bain_accounts` with `bain_contacts` and `commercial_opportunities`.",
            "Watch out for row duplication between contacts and opportunities: compute contact counts and opportunity revenues in separate CTEs or distinct keys."
        ],
        starter_sql=(
            "WITH contact_stats AS (\n"
            "    -- Aggregate accounts and contacts per relationship_partner\n"
            "),\n"
            "revenue_stats AS (\n"
            "    -- Aggregate Closed Won revenue per relationship_partner\n"
            ")\n"
            "SELECT * FROM contact_stats\n"
            "-- Finish join\n"
            "ORDER BY total_portfolio_revenue_usd DESC;"
        ),
        reference_sql=(
            "WITH contact_stats AS (\n"
            "    SELECT\n"
            "        a.relationship_partner,\n"
            "        COUNT(DISTINCT a.account_id) AS total_managed_accounts,\n"
            "        COUNT(DISTINCT c.contact_id) AS total_contacts,\n"
            "        COUNT(DISTINCT CASE WHEN c.c_suite_flag = 1 THEN c.contact_id END) AS c_suite_contacts\n"
            "    FROM bain_accounts a\n"
            "    LEFT JOIN bain_contacts c ON a.account_id = c.account_id\n"
            "    WHERE a.is_client = 1\n"
            "    GROUP BY a.relationship_partner\n"
            "),\n"
            "revenue_stats AS (\n"
            "    SELECT\n"
            "        a.relationship_partner,\n"
            "        ROUND(COALESCE(SUM(o.contract_value_usd), 0), 2) AS total_portfolio_revenue_usd\n"
            "    FROM bain_accounts a\n"
            "    LEFT JOIN commercial_opportunities o \n"
            "      ON a.account_id = o.account_id \n"
            "     AND o.pipeline_stage = 'Closed Won'\n"
            "    WHERE a.is_client = 1\n"
            "    GROUP BY a.relationship_partner\n"
            ")\n"
            "SELECT\n"
            "    cs.relationship_partner,\n"
            "    cs.total_managed_accounts,\n"
            "    cs.total_contacts,\n"
            "    cs.c_suite_contacts,\n"
            "    ROUND(cs.c_suite_contacts * 100.0 / NULLIF(cs.total_contacts, 0), 1) AS c_suite_penetration_pct,\n"
            "    rs.total_portfolio_revenue_usd\n"
            "FROM contact_stats cs\n"
            "JOIN revenue_stats rs ON cs.relationship_partner = rs.relationship_partner\n"
            "ORDER BY rs.total_portfolio_revenue_usd DESC, c_suite_penetration_pct DESC;"
        ),
        analytical_breakdown=(
            "**Commercial Insight**: A partner with high revenue but low C-Suite penetration (e.g. only working with procurement or VP level) "
            "represents relationship vulnerability if that VP leaves. High C-Suite penetration secures boardroom advocacy."
        )
    )
]

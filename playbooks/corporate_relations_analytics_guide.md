# Corporate Relations & Partnership Analytics Guide

> *Reference framework for measuring strategic partnership ROI, multi-source CRM entity resolution, and executive relationship depth.*

---

## 1. Measuring Strategic Partnership Commercial ROI

Executive partnership forums (such as WEF Davos or CEO councils) rarely originate cold enterprise deals on their own; they primarily function as **pipeline accelerators** and **relationship retention multipliers**.

### Two-Tier Attribution Model
1. **Directly Sourced**: Opportunities created within a defined attribution window (e.g., 180 days) following an initial executive touchpoint at the forum.
2. **Partnership-Influenced**: Active pipeline opportunities where C-suite engagement at the forum occurred prior to stage progression or deal closure.

### Preventing Cartesian Duplication (`BAIN-01`)
When multiple executives from the same account attend the same forum, joining `partner_engagements` directly to `commercial_opportunities` multiplies contract values. Always deduplicate at the `(partnership_id, opp_id)` grain before aggregating revenue:

```sql
WITH partner_opps AS (
    SELECT DISTINCT
        pe.partnership_id,
        o.opp_id,
        o.contract_value_usd
    FROM partner_engagements pe
    JOIN commercial_opportunities o
      ON pe.account_id = o.account_id
     AND o.created_date >= pe.engagement_date
    WHERE o.pipeline_stage = 'Closed Won'
),
revenue_summary AS (
    SELECT
        partnership_id,
        SUM(contract_value_usd) AS closed_won_revenue_usd
    FROM partner_opps
    GROUP BY partnership_id
)
SELECT
    sp.platform_name,
    sp.annual_sponsorship_usd,
    COUNT(DISTINCT pe.engagement_id) AS total_engagements,
    COUNT(DISTINCT CASE WHEN c.c_suite_flag = 1 THEN c.contact_id END) AS c_suite_participants,
    COALESCE(rs.closed_won_revenue_usd, 0.0) AS closed_won_revenue_usd,
    ROUND(COALESCE(rs.closed_won_revenue_usd, 0.0) / sp.annual_sponsorship_usd, 2) AS roi_multiple
FROM strategic_partnerships sp
LEFT JOIN partner_engagements pe ON sp.partnership_id = pe.partnership_id
LEFT JOIN bain_contacts c ON pe.contact_id = c.contact_id
LEFT JOIN revenue_summary rs ON sp.partnership_id = rs.partnership_id
GROUP BY sp.partnership_id, sp.platform_name, sp.annual_sponsorship_usd, rs.closed_won_revenue_usd
ORDER BY closed_won_revenue_usd DESC;
```

---

## 2. Four-Stage Data Governance & Entity Resolution Protocol

When reconciling external attendee spreadsheets against an internal CRM:

1. **Stage 1 - Ingestion Contracts**: Assert non-null required attributes (`company_name`, `attendee_email`, `session_date`) and validate email/ISO-date formatting.
2. **Stage 2 - Company Normalization & Fuzzy Matching**: Strip legal suffixes (`LLC`, `SE`, `GmbH`, `Inc`) and apply Jaro-Winkler / Levenshtein similarity plus corporate email domain fallback (`@domain.com`) to resolve orphaned contacts to master Account IDs.
3. **Stage 3 - Row-Level Parity Reconciliation**: Track raw ingested rows vs matched CRM accounts, flagging orphan rates above threshold.
4. **Stage 4 - Audit Lineage**: Log batch IDs and confidence bands (`>= 90%` auto-matched, `70-89%` manual review, `< 70%` quarantined).

---

## 3. Relationship Health & Prioritization (`BAIN-02` & `BAIN-03`)

- **High-Stakes Proposal Acceleration**: Active `Proposal` / `Negotiation` accounts benefiting from senior executive briefings.
- **Tier 1 Stagnation Alerts**: Priority accounts carrying active pipeline but zero partner engagements inside the trailing 180-day window.
- **C-Suite Penetration KPI**: Ratio of C-suite contacts to total mapped contacts per Relationship Lead Partner to surface concentration risk early.

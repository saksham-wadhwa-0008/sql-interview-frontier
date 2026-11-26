# ETL / ELT Pipeline Architecture & Data Governance Master Guide

> *Reference guide for Cloud Data Engineering, Idempotent Pipelines, and Data Governance.*

---

## 1. Pipeline Idempotency & Exactly-Once Semantics

### What is Idempotency?
A pipeline is **idempotent** if running it multiple times with the exact same input produces the exact same output without side effects, duplicate records, or corrupt state:
$$f(f(x)) = f(x)$$

### The 3 Production Patterns for Idempotency:

#### A. Staged Partition Overwrite (Truncate & Replace Partition)
- **Use Case**: Daily batch pipelines.
- In BigQuery / Snowflake / Databricks:
```sql
-- BigQuery atomic partition replacement
INSERT OVERWRITE `analytics.fact_daily_orders`
PARTITION (order_date = '2026-10-01')
SELECT ...
FROM `staging.raw_orders`
WHERE DATE(order_timestamp) = '2026-10-01';
```

#### B. The Atomic MERGE / UPSERT Statement
- **Use Case**: CDC (Change Data Capture) feeds with inserts, updates, and deletes.
```sql
MERGE INTO `warehouse.dim_restaurant` AS tgt
USING (
    -- Deduplicate CDC stream to get latest revision per key
    SELECT * EXCEPT(rn) FROM (
        SELECT *, ROW_NUMBER() OVER (
            PARTITION BY restaurant_id 
            ORDER BY cdc_timestamp DESC
        ) AS rn
        FROM `staging.stg_restaurant_cdc`
    ) WHERE rn = 1
) AS src
ON tgt.restaurant_id = src.restaurant_id
WHEN MATCHED AND src.cdc_op = 'DELETE' THEN
    DELETE
WHEN MATCHED AND src.cdc_timestamp > tgt.last_updated_at THEN
    UPDATE SET 
        tgt.name = src.name,
        tgt.cuisine = src.cuisine,
        tgt.is_active = src.is_active,
        tgt.last_updated_at = src.cdc_timestamp
WHEN NOT MATCHED AND src.cdc_op != 'DELETE' THEN
    INSERT (restaurant_id, name, cuisine, is_active, last_updated_at)
    VALUES (src.restaurant_id, src.name, src.cuisine, src.is_active, src.cdc_timestamp);
```

#### C. High-Watermark Incremental Ingestion
- Maintain an `etl_control_table`:
```sql
SELECT COALESCE(MAX(last_modified_timestamp), '1970-01-01') 
FROM `warehouse.etl_watermarks` 
WHERE pipeline_name = 'orders_ingestion';
```
- Ingest records where `source.updated_at > watermark_timestamp`.
- Update watermark inside the transaction boundary only upon successful load.

---

## 2. Google BigQuery Optimization: Partitioning & Clustering

### Partitioning
- **Mechanism**: Physically segments large tables into date, timestamp, or integer range blocks.
- **Benefits**: Queries filtering by partition column scan only relevant partitions, drastically slashing query cost and latency.
- **Rule of thumb**: Partition on the primary query filter date (e.g. `order_date`, `claim_service_date`). BigQuery supports up to 4,000 partitions per table.

### Clustering
- **Mechanism**: Automatically sorts data within each partition based on the contents of up to 4 columns.
- **Benefits**: Fine-grained pruning for high-cardinality filters and joins (e.g. `city`, `restaurant_id`, `member_id`).
- **Best Practice Example**:
```sql
CREATE OR REPLACE TABLE `analytics.fact_orders`
PARTITION BY DATE(order_timestamp)
CLUSTER BY city, restaurant_id, partner_id
AS SELECT ...
```

---

## 3. Data Governance: 99.9% Accuracy Reconciliation Protocol

Deloitte and enterprise financial reporting requires bulletproof source-to-target reconciliation:

```mermaid
flowchart LR
    Source["OLTP Source (SSIS / Postgres)"] --> Pipeline["ETL / Airflow Pipeline"]
    Pipeline --> Target["Cloud DWH (BigQuery / Snowflake)"]

    Source -.-> ReconEngine["Reconciliation Control Engine"]
    Target -.-> ReconEngine

    ReconEngine --> Check1["1. Row Count Parity"]
    ReconEngine --> Check2["2. Checksum / Hash Parity"]
    ReconEngine --> Check3["3. Financial Sum Parity"]

    ReconEngine --> Threshold{"Variance > 0.1%?"}
    Threshold -->|Yes| Alert["Trigger P1 Slack/PagerDuty Alert & Freeze BI Mart"]
    Threshold -->|No| SignOff["Log Audit Signature & Refresh Dashboards"]
```

### The 4 Reconciliation Tests:
1. **Volumetric Parity**: Source count vs Target count.
2. **Key Uniqueness & Null Integrity**: Zero duplicate primary keys in target.
3. **Financial Metric Parity**: Absolute difference in `SUM(paid_amount)` must be exactly 0.00.
4. **MD5 / SHA256 Checksum Reconciliation**: Compute hash of sorted concatenated columns across batches to detect silent column truncation or encoding corruptions.

---

## 4. Event Governance (Gulaq & Startup Experience)

Event tracking in high-traffic apps often rots over time due to frontend developer code updates:

1. **Central Tracking Plan (Data Contract)**:
   - Define event schema in JSON Schema / YAML (Event Name, Required Properties, Data Types, Allowed Values).
2. **Schema Registry Validation**:
   - Ingest events via Cloud Pub/Sub or Kafka through an event validation gateway.
   - Non-compliant events are diverted to a Dead Letter Queue (DLQ) rather than polluting core BigQuery fact tables.
3. **Automated Schema Drift Alerts**:
   - Daily job monitors percentage of traffic landing in DLQ. If DLQ rate exceeds 1.5%, alert data team immediately.

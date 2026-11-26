# Kimball Dimensional Modeling & Star Schema Master Guide

> *Reference guide for Data Warehouse Architecture, Kimball Dimensional Modeling, and BI Engineering.*

---

## 1. The 4-Step Kimball Dimensional Design Process

Every dimensional modeling interview question begins with this 4-step framework:

1. **Select the Business Process**: The operational activity of the business (e.g. Orders, Healthcare Claims Processing, Lead Conversion, Invoicing).
2. **Declare the Grain**: What does a single row in the fact table represent?
   - *Golden Rule*: Always prefer the lowest possible atomic grain (e.g. single item in a customer order, single adjudicated claim line). You can always aggregate up, but you can never drill down if you summarize early.
3. **Identify the Dimensions**: The "who, what, where, when, why, and how" context describing the measurement event (Customer, Restaurant, Delivery Partner, Date, Plan, Provider, Geohash).
4. **Identify the Facts / Metrics**: The numeric measurements resulting from the business event (Quantity, Total Amount, Discount, Adjudicated Paid Amount, Prep Duration).

---

## 2. Fact Table Taxonomy

```mermaid
classDiagram
    class TransactionFact {
        +One row per discrete event
        +Instantaneous occurrence
        +Additive measures
        +e.g. Orders, Payments, Claim Transactions
    }
    class PeriodicSnapshotFact {
        +One row per period
        +Fixed intervals (Daily, Monthly)
        +Semi-additive measures
        +e.g. Daily Account Balance, Monthly Restaurant Sales
    }
    class AccumulatingSnapshotFact {
        +One row per lifecycle entity
        +Multiple milestone dates updated over time
        +Duration / lag measures
        +e.g. Order-to-Delivery Pipeline, Claim Adjudication
    }
```

### A. Transaction Fact Table
- **Grain**: One row per transaction event (e.g. 1 order placed).
- **Properties**: Most common, append-only, high volume.
- **Measures**: Fully additive (can sum across any dimension, including date).

### B. Periodic Snapshot Fact Table
- **Grain**: One row per entity per time period (e.g. Daily inventory per store-SKU, Monthly sales per restaurant).
- **Measures**: Semi-additive (can sum across stores or restaurants, but CANNOT sum across time — must average).

### C. Accumulating Snapshot Fact Table
- **Grain**: One row per complete lifecycle entity from start to finish.
- **Example**: Food Delivery Order Lifecycle:
  - Columns: `order_key`, `placed_date_key`, `placed_time`, `accepted_time`, `kitchen_ready_time`, `picked_up_time`, `delivered_time`, `prep_duration_mins`, `transit_duration_mins`.
- **Properties**: Rows are updated as the entity passes through milestone stages. Crucial for SLA funnel measurement.

---

## 3. Slowly Changing Dimensions (SCD) Types

| SCD Type | Mechanism | When to Use | Tradeoff |
|---|---|---|---|
| **Type 0** | Retain original (Never update) | Date of birth, original signup geohash | Fixed historical facts |
| **Type 1** | Overwrite existing value | Fixing typos, phone number updates | No history preserved. Distorts past reporting! |
| **Type 2** | Insert new row with validity dates | Address change, tier upgrade, territory realignment | **Industry Gold Standard**. Preserves complete point-in-time accuracy. Requires surrogate keys. |
| **Type 3** | Add `previous_value` and `current_value` columns | Minor tracking (e.g. previous title) | Only tracks one level of history. |
| **Type 4** | Separate Mini-Dimension | Rapidly changing attributes (e.g. user credit score, balance) | Prevents bloat in main dimension table. |
| **Type 6** | Hybrid (1 + 2 + 3) | Track row versions, plus keep current value column | Allows slicing both historically and by current status. |

---

## 4. Conformed Dimensions & The Enterprise Bus Matrix

- **Conformed Dimension**: A dimension table that has the exact same meaning and consistent surrogate keys across multiple fact tables in the enterprise data warehouse.
  - *Example*: `dim_date` and `dim_customer` are shared across `fact_orders`, `fact_app_sessions`, and `fact_customer_support_tickets`.
- **The Bus Matrix**: A grid mapping business processes (rows) to conformed dimensions (columns). It enables decoupled agile mart development while guaranteeing cross-process enterprise drill-across capability.

---

## 5. Healthcare Claims Dimensional Model ($2B+ Claims)

```mermaid
erDiagram
    dim_member ||--o{ fact_claims : "incurs"
    dim_provider ||--o{ fact_claims : "renders service"
    dim_diagnosis ||--o{ fact_claims : "codes"
    dim_date ||--o{ fact_claims : "service date"
    dim_adjudication_status ||--o{ fact_claims : "status"

    fact_claims {
        int claim_key PK
        int member_key FK
        int provider_key FK
        int diagnosis_key FK
        int service_date_key FK
        int adjudication_date_key FK
        float billed_amount
        float allowed_amount
        float paid_amount
        float member_coinsurance
        float copay_amount
    }
```

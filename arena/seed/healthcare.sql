-- ====================================================================
-- HEALTHCARE & CLAIMS ANALYTICS SEED SCHEMA (DELOITTE CONTEXT)
-- ====================================================================

DROP TABLE IF EXISTS claims;
DROP TABLE IF EXISTS members;
DROP TABLE IF EXISTS member_enrollment;
DROP TABLE IF EXISTS providers;
DROP TABLE IF EXISTS source_claims_ssis;
DROP TABLE IF EXISTS target_claims_bigquery;

CREATE TABLE members (
    member_id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    dob TEXT NOT NULL,
    gender TEXT NOT NULL,
    state TEXT NOT NULL,
    risk_score REAL NOT NULL
);

CREATE TABLE providers (
    provider_id INTEGER PRIMARY KEY,
    provider_name TEXT NOT NULL,
    specialty TEXT NOT NULL,
    state TEXT NOT NULL,
    npi TEXT NOT NULL,
    in_network INTEGER DEFAULT 1
);

CREATE TABLE claims (
    claim_id INTEGER PRIMARY KEY,
    claim_number TEXT NOT NULL,
    member_id INTEGER NOT NULL,
    provider_id INTEGER NOT NULL,
    service_date TEXT NOT NULL,
    submission_date TEXT NOT NULL,
    adjudication_date TEXT,
    claim_amount REAL NOT NULL,
    allowed_amount REAL NOT NULL,
    paid_amount REAL NOT NULL,
    member_liability REAL NOT NULL,
    claim_status TEXT NOT NULL, -- 'PAID', 'DENIED', 'PENDING', 'ADJUSTED'
    claim_type TEXT NOT NULL,   -- 'INPATIENT', 'OUTPATIENT', 'PHARMACY'
    diagnosis_code TEXT NOT NULL
);

-- Member enrollment periods (for continuous coverage / gaps and islands problems)
CREATE TABLE member_enrollment (
    enrollment_id INTEGER PRIMARY KEY,
    member_id INTEGER NOT NULL,
    plan_code TEXT NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL
);

-- Source vs Target reconciliation tables (for 99.9% row-level and aggregate reconciliation)
CREATE TABLE source_claims_ssis (
    src_claim_id INTEGER PRIMARY KEY,
    claim_number TEXT NOT NULL,
    member_id INTEGER NOT NULL,
    billed_amount REAL NOT NULL,
    paid_amount REAL NOT NULL,
    status TEXT NOT NULL,
    etl_load_timestamp TEXT NOT NULL
);

CREATE TABLE target_claims_bigquery (
    tgt_claim_id INTEGER PRIMARY KEY,
    claim_number TEXT NOT NULL,
    member_id INTEGER NOT NULL,
    billed_amount REAL NOT NULL,
    paid_amount REAL NOT NULL,
    status TEXT NOT NULL,
    dwh_insert_timestamp TEXT NOT NULL
);

-- ====================================================================
-- SEED DATA
-- ====================================================================

INSERT INTO members VALUES
(1001, 'John', 'Doe', '1985-04-12', 'M', 'IL', 1.25),
(1002, 'Jane', 'Smith', '1990-09-20', 'F', 'TX', 0.85),
(1003, 'Robert', 'Taylor', '1972-11-03', 'M', 'CA', 2.40),
(1004, 'Emily', 'Davis', '1998-01-15', 'F', 'NY', 0.65),
(1005, 'Michael', 'Brown', '1965-07-28', 'M', 'FL', 3.10);

INSERT INTO providers VALUES
(201, 'Northwestern Memorial', 'Cardiology', 'IL', '1234567890', 1),
(202, 'Houston Methodist', 'Oncology', 'TX', '2345678901', 1),
(203, 'Cedars-Sinai', 'Orthopedics', 'CA', '3456789012', 1),
(204, 'Mount Sinai', 'Pediatrics', 'NY', '4567890123', 1),
(205, 'Baptist Health', 'General Practice', 'FL', '5678901234', 0);

INSERT INTO claims VALUES
(1, 'CLM-001', 1001, 201, '2026-08-01', '2026-08-05', '2026-08-10', 4500.0, 3800.0, 3200.0, 600.0, 'PAID', 'OUTPATIENT', 'I10'),
(2, 'CLM-002', 1001, 201, '2026-08-15', '2026-08-18', '2026-08-22', 12000.0, 10500.0, 9200.0, 1300.0, 'PAID', 'INPATIENT', 'I25.1'),
(3, 'CLM-003', 1002, 202, '2026-08-10', '2026-08-12', '2026-08-15', 850.0, 700.0, 600.0, 100.0, 'PAID', 'OUTPATIENT', 'C50.9'),
(4, 'CLM-004', 1003, 203, '2026-08-20', '2026-08-25', '2026-08-30', 25000.0, 22000.0, 19500.0, 2500.0, 'PAID', 'INPATIENT', 'M17.1'),
(5, 'CLM-005', 1003, 203, '2026-08-28', '2026-09-02', '2026-09-05', 1500.0, 0.0, 0.0, 0.0, 'DENIED', 'OUTPATIENT', 'M25.5'),
(6, 'CLM-006', 1004, 204, '2026-09-01', '2026-09-03', '2026-09-06', 420.0, 350.0, 300.0, 50.0, 'PAID', 'OUTPATIENT', 'J02.9'),
(7, 'CLM-007', 1005, 205, '2026-09-05', '2026-09-10', NULL, 6500.0, 0.0, 0.0, 0.0, 'PENDING', 'OUTPATIENT', 'E11.9');

-- Overlapping / contiguous enrollment spans for member coverage consolidation (Gaps & Islands)
-- Member 1001: Contiguous coverage Jan 1 to Jun 30, and Jul 1 to Dec 31 -> single island Jan 1 to Dec 31
-- Member 1002: Overlapping coverage (Plan A Jan 1 - Aug 31, Plan B Jun 1 - Dec 31) -> single island Jan 1 to Dec 31
-- Member 1003: Gap between coverage (Jan 1 - Apr 30, then Jul 1 - Dec 31) -> two distinct islands
INSERT INTO member_enrollment VALUES
(1, 1001, 'HMO_SILVER', '2025-01-01', '2025-06-30'),
(2, 1001, 'HMO_SILVER', '2025-07-01', '2025-12-31'),
(3, 1002, 'PPO_GOLD',   '2025-01-01', '2025-08-31'),
(4, 1002, 'PPO_PLAT',   '2025-06-01', '2025-12-31'),
(5, 1003, 'HMO_BRONZE', '2025-01-01', '2025-04-30'),
(6, 1003, 'HMO_BRONZE', '2025-07-01', '2025-12-31');

-- Reconciliation test records (matching vs discrepant row)
INSERT INTO source_claims_ssis VALUES
(1, 'CLM-001', 1001, 4500.0, 3200.0, 'PAID', '2026-08-10 04:00:00'),
(2, 'CLM-002', 1001, 12000.0, 9200.0, 'PAID', '2026-08-22 04:00:00'),
(3, 'CLM-003', 1002, 850.0, 600.0, 'PAID', '2026-08-15 04:00:00'),
(4, 'CLM-004', 1003, 25000.0, 19500.0, 'PAID', '2026-08-30 04:00:00'),
(5, 'CLM-DISCREPANT', 1005, 9900.0, 8500.0, 'PAID', '2026-09-01 04:00:00');

INSERT INTO target_claims_bigquery VALUES
(1, 'CLM-001', 1001, 4500.0, 3200.0, 'PAID', '2026-08-10 06:15:00'),
(2, 'CLM-002', 1001, 12000.0, 9200.0, 'PAID', '2026-08-22 06:15:00'),
(3, 'CLM-003', 1002, 850.0, 600.0, 'PAID', '2026-08-15 06:15:00'),
(4, 'CLM-004', 1003, 25000.0, 19500.0, 'PAID', '2026-08-30 06:15:00'),
(5, 'CLM-DISCREPANT', 1005, 9900.0, 8000.0, 'PAID', '2026-09-01 06:15:00'); -- Paid amount mismatch!

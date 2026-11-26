-- ====================================================================
-- MARKETING, CRM & SESSIONIZATION SEED SCHEMA (GULAQ / E-COMMERCE CONTEXT)
-- ====================================================================

DROP TABLE IF EXISTS marketing_leads;
DROP TABLE IF EXISTS campaigns;
DROP TABLE IF EXISTS app_events;
DROP TABLE IF EXISTS user_transactions;
DROP TABLE IF EXISTS employee_hierarchy;
DROP TABLE IF EXISTS dim_customer_scd2;

CREATE TABLE campaigns (
    campaign_id INTEGER PRIMARY KEY,
    campaign_name TEXT NOT NULL,
    channel TEXT NOT NULL, -- 'META', 'GOOGLE_ADS', 'EMAIL', 'ORGANIC'
    budget REAL NOT NULL
);

CREATE TABLE marketing_leads (
    lead_id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    campaign_id INTEGER,
    lead_source TEXT NOT NULL,
    status TEXT NOT NULL, -- 'NEW', 'QUALIFIED', 'CONVERTED', 'LOST'
    created_at TEXT NOT NULL,
    converted_at TEXT
);

CREATE TABLE app_events (
    event_id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    event_name TEXT NOT NULL,
    event_timestamp TEXT NOT NULL
);

CREATE TABLE user_transactions (
    txn_id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    txn_date TEXT NOT NULL
);

-- Recursive CTE practice: Employee / Manager Hierarchy
CREATE TABLE employee_hierarchy (
    emp_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    manager_id INTEGER,
    department TEXT NOT NULL,
    salary REAL NOT NULL
);

-- Slowly Changing Dimension Type 2 (SCD2)
CREATE TABLE dim_customer_scd2 (
    customer_key INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    city TEXT NOT NULL,
    tier TEXT NOT NULL,
    effective_start_date TEXT NOT NULL,
    effective_end_date TEXT NOT NULL,
    is_current INTEGER NOT NULL
);

-- ====================================================================
-- SEED DATA
-- ====================================================================

INSERT INTO campaigns VALUES
(1, 'IPL_Cricket_Surge_2026', 'META', 500000.0),
(2, 'Monsoon_Comfort_Feast', 'GOOGLE_ADS', 350000.0),
(3, 'Corporate_Gourmet_Email', 'EMAIL', 100000.0);

INSERT INTO marketing_leads VALUES
(1, 801, 1, 'Facebook_Ad', 'CONVERTED', '2026-09-01 10:00:00', '2026-09-02 14:00:00'),
(2, 802, 1, 'Instagram_Reels', 'QUALIFIED', '2026-09-01 12:30:00', NULL),
(3, 803, 2, 'Google_Search', 'CONVERTED', '2026-09-03 09:15:00', '2026-09-03 11:45:00'),
(4, 804, 3, 'Newsletter', 'LOST', '2026-09-04 16:20:00', NULL),
(5, 805, 1, 'Facebook_Ad', 'CONVERTED', '2026-09-05 18:00:00', '2026-09-08 20:00:00');

-- App events for Sessionization (30 min inactivity window)
INSERT INTO app_events VALUES
-- User 801: Session 1 (events within 10 mins)
(1, 801, 'app_open', '2026-09-10 10:00:00'),
(2, 801, 'view_item', '2026-09-10 10:05:00'),
(3, 801, 'add_to_cart', '2026-09-10 10:08:00'),
-- User 801: Session 2 (45 mins later -> new session!)
(4, 801, 'app_open', '2026-09-10 10:53:00'),
(5, 801, 'checkout', '2026-09-10 10:56:00'),
(6, 801, 'payment_success', '2026-09-10 11:00:00'),
-- User 802: Single session
(7, 802, 'app_open', '2026-09-10 14:00:00'),
(8, 802, 'browse_category', '2026-09-10 14:12:00'),
(9, 802, 'app_close', '2026-09-10 14:15:00');

-- User transactions for Cohort Retention Matrix
INSERT INTO user_transactions VALUES
(1, 901, 500.0, '2026-08-01'),
(2, 901, 350.0, '2026-08-15'),
(3, 901, 700.0, '2026-09-02'),
(4, 902, 1200.0, '2026-08-05'),
(5, 902, 800.0, '2026-09-10'),
(6, 903, 400.0, '2026-08-12'),
(7, 904, 950.0, '2026-09-01'),
(8, 904, 600.0, '2026-09-20'),
(9, 905, 300.0, '2026-09-05');

-- Org Hierarchy for Recursive CTE
INSERT INTO employee_hierarchy VALUES
(1, 'Sundar Pichai (CEO)', NULL, 'Executive', 2500000.0),
(2, 'Thomas Kurian (GCP Head)', 1, 'Cloud', 1800000.0),
(3, 'Prabhakar Raghavan', 1, 'Search & Ads', 1700000.0),
(4, 'Engineering VP', 2, 'Cloud Eng', 900000.0),
(5, 'Senior Director BI', 4, 'Cloud BI', 550000.0),
(6, 'Staff Data Engineer', 5, 'Cloud Data', 320000.0);

-- SCD Type 2 Customer Dimension
INSERT INTO dim_customer_scd2 (customer_id, city, tier, effective_start_date, effective_end_date, is_current) VALUES
(5001, 'Bangalore', 'Silver', '2024-01-01', '2025-06-30', 0),
(5001, 'Gurgaon', 'Gold', '2025-07-01', '9999-12-31', 1),
(5002, 'Mumbai', 'Platinum', '2024-05-01', '9999-12-31', 1);

-- ====================================================================
-- HYPERLOCAL & FOOD-TECH SEED SCHEMA (SWIGGY INTERVIEW DOMAIN)
-- ====================================================================

DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS restaurants;
DROP TABLE IF EXISTS delivery_partners;
DROP TABLE IF EXISTS delivery_trips;
DROP TABLE IF EXISTS cart_events;
DROP TABLE IF EXISTS hourly_order_traffic;
DROP TABLE IF EXISTS restaurant_churn_metrics;
DROP TABLE IF EXISTS city_economics;

CREATE TABLE restaurants (
    restaurant_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT NOT NULL,
    zone TEXT NOT NULL,
    cuisine TEXT NOT NULL,
    avg_rating REAL NOT NULL,
    commission_pct REAL NOT NULL,
    is_active INTEGER DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE delivery_partners (
    partner_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT NOT NULL,
    zone TEXT NOT NULL,
    vehicle_type TEXT NOT NULL,
    joined_date TEXT NOT NULL,
    is_active INTEGER DEFAULT 1
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    restaurant_id INTEGER NOT NULL,
    partner_id INTEGER,
    city TEXT NOT NULL,
    zone TEXT NOT NULL,
    order_timestamp TEXT NOT NULL,
    order_status TEXT NOT NULL, -- 'DELIVERED', 'CANCELLED', 'REFUNDED'
    food_amount REAL NOT NULL,
    discount_amount REAL NOT NULL,
    delivery_fee REAL NOT NULL,
    total_order_value REAL NOT NULL, -- food_amount - discount_amount + delivery_fee
    prep_time_mins INTEGER,
    delivery_time_mins INTEGER,
    is_rain_affected INTEGER DEFAULT 0
);

CREATE TABLE delivery_trips (
    trip_id INTEGER PRIMARY KEY,
    partner_id INTEGER NOT NULL,
    orders_delivered INTEGER NOT NULL,
    duration_minutes INTEGER NOT NULL,
    distance_km REAL NOT NULL,
    shift_date TEXT NOT NULL,
    active_working_minutes INTEGER NOT NULL,
    transit_minutes INTEGER NOT NULL,
    idle_minutes INTEGER NOT NULL
);

CREATE TABLE cart_events (
    event_id INTEGER PRIMARY KEY,
    session_id TEXT NOT NULL,
    user_id INTEGER NOT NULL,
    restaurant_id INTEGER NOT NULL,
    step_name TEXT NOT NULL, -- 'VIEW_MENU', 'ADD_TO_CART', 'CHECKOUT_PAGE', 'PAYMENT_CLICKED', 'ORDER_PLACED'
    event_timestamp TEXT NOT NULL,
    cart_value REAL,
    dropoff_reason TEXT -- NULL if proceeded, or 'DELIVERY_FEE_HIGH', 'ITEM_OUT_OF_STOCK', 'PAYMENT_FAILED', 'ETA_TOO_LONG'
);

CREATE TABLE hourly_order_traffic (
    id INTEGER PRIMARY KEY,
    log_date TEXT NOT NULL,
    hour_window TEXT NOT NULL, -- e.g. '19:00-21:00'
    day_of_week TEXT NOT NULL, -- 'Sunday', 'Monday'
    orders_count INTEGER NOT NULL,
    unique_users INTEGER NOT NULL,
    app_api_requests INTEGER NOT NULL,
    payment_gateway_success_pct REAL NOT NULL,
    is_anomaly_flagged INTEGER DEFAULT 0
);

CREATE TABLE restaurant_churn_metrics (
    restaurant_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT NOT NULL,
    days_since_last_order INTEGER NOT NULL,
    orders_last_30d INTEGER NOT NULL,
    orders_prev_30d INTEGER NOT NULL,
    sla_breach_rate_pct REAL NOT NULL,
    cancellation_rate_pct REAL NOT NULL,
    rating_last_30d REAL NOT NULL,
    churned INTEGER NOT NULL
);

CREATE TABLE city_economics (
    city TEXT PRIMARY KEY,
    order_volume INTEGER NOT NULL,
    total_revenue REAL NOT NULL,
    average_order_value REAL NOT NULL,
    take_rate_pct REAL NOT NULL,
    avg_discount_per_order REAL NOT NULL,
    avg_delivery_fee REAL NOT NULL,
    dominant_category TEXT NOT NULL
);

-- ====================================================================
-- SEED DATA
-- ====================================================================

-- Restaurants across cities
INSERT INTO restaurants VALUES
(1, 'Meghana Foods', 'Bangalore', 'Koramangala', 'Biryani', 4.6, 0.22, 1, '2023-01-15'),
(2, 'Truffles', 'Bangalore', 'Indiranagar', 'Burgers/Cafe', 4.5, 0.20, 1, '2023-02-10'),
(3, 'Nagarjuna', 'Bangalore', 'Residency Road', 'Andhra', 4.4, 0.22, 1, '2023-03-01'),
(4, 'Corner House', 'Bangalore', 'Jayanagar', 'Desserts', 4.7, 0.18, 1, '2023-01-20'),
(5, 'Toit Brewpub', 'Bangalore', 'Indiranagar', 'Continental', 4.6, 0.25, 1, '2023-04-05'),
(6, 'Rameshwaram Cafe', 'Bangalore', 'Indiranagar', 'South Indian', 4.3, 0.18, 1, '2023-05-12'),
(7, 'Haldirams', 'Gurgaon', 'Cyber Hub', 'North Indian', 4.2, 0.20, 1, '2023-01-10'),
(8, 'Bikanervala', 'Gurgaon', 'Sector 29', 'Sweets/Snacks', 4.1, 0.18, 1, '2023-02-15'),
(9, 'SodaBottleOpenerWala', 'Gurgaon', 'Cyber Hub', 'Parsi', 4.4, 0.24, 1, '2023-03-20'),
(10, 'Prankster', 'Gurgaon', 'Sector 29', 'Modern Indian', 4.3, 0.25, 1, '2023-04-18'),
(11, 'Karims', 'Gurgaon', 'DLF Phase 4', 'Mughlai', 4.3, 0.22, 1, '2023-05-01'),
(12, 'Chili''s Grill & Bar', 'Gurgaon', 'Ambience Mall', 'Mexican', 4.2, 0.25, 1, '2023-06-10'),
(13, 'Bademiya', 'Mumbai', 'Colaba', 'Kebabs', 4.0, 0.22, 1, '2023-01-12'),
(14, 'Britannia & Co', 'Mumbai', 'Fort', 'Parsi', 4.5, 0.20, 1, '2023-02-14'),
(15, 'Gajalee', 'Mumbai', 'Vile Parle', 'Seafood', 4.6, 0.24, 1, '2023-03-10'),
(16, 'Mahesh Lunch Home', 'Mumbai', 'Fort', 'Mangalorean', 4.3, 0.22, 1, '2023-04-11'),
(17, 'The Bombay Canteen', 'Mumbai', 'Lower Parel', 'Fusion', 4.7, 0.28, 1, '2023-05-05'),
(18, 'Kyani & Co', 'Mumbai', 'Marine Lines', 'Bakery/Cafe', 4.2, 0.16, 1, '2023-06-01');

-- Delivery Partners
INSERT INTO delivery_partners VALUES
(101, 'Ramesh Kumar', 'Bangalore', 'Koramangala', 'Bike', '2024-01-10', 1),
(102, 'Suresh Patel', 'Bangalore', 'Indiranagar', 'EV', '2024-02-15', 1),
(103, 'Vikas Singh', 'Gurgaon', 'Cyber Hub', 'Bike', '2024-03-01', 1),
(104, 'Amit Verma', 'Mumbai', 'Colaba', 'EV', '2024-04-12', 1);

-- Delivery Trips for Question 2
-- Partner 101: 8 orders in 120 mins (2 hours)
-- Partner 102: 3 orders in 45 mins
INSERT INTO delivery_trips VALUES
(1, 101, 8, 120, 24.5, '2026-09-15', 105, 75, 15),
(2, 102, 3, 45, 11.2, '2026-09-15', 40, 32, 5),
(3, 103, 7, 110, 22.0, '2026-09-15', 95, 70, 15),
(4, 104, 4, 60, 12.0, '2026-09-15', 55, 42, 5);

-- Orders for Top 5 restaurants by order value in each city for last 30 days
-- Assume base date is '2026-10-01'
INSERT INTO orders VALUES
-- Bangalore
(1001, 501, 1, 101, 'Bangalore', 'Koramangala', '2026-09-20 12:30:00', 'DELIVERED', 1200, 100, 40, 1140, 20, 25, 0),
(1002, 502, 1, 101, 'Bangalore', 'Koramangala', '2026-09-22 19:40:00', 'DELIVERED', 2400, 200, 50, 2250, 25, 30, 1),
(1003, 503, 2, 102, 'Bangalore', 'Indiranagar', '2026-09-21 13:10:00', 'DELIVERED', 1800, 150, 40, 1690, 18, 22, 0),
(1004, 504, 2, 102, 'Bangalore', 'Indiranagar', '2026-09-25 20:15:00', 'DELIVERED', 1500, 100, 40, 1440, 15, 20, 0),
(1005, 505, 3, 101, 'Bangalore', 'Residency Road', '2026-09-18 14:00:00', 'DELIVERED', 2100, 200, 50, 1950, 22, 28, 0),
(1006, 506, 4, 101, 'Bangalore', 'Jayanagar', '2026-09-19 21:00:00', 'DELIVERED', 900, 50, 30, 880, 10, 18, 0),
(1007, 507, 5, 102, 'Bangalore', 'Indiranagar', '2026-09-24 20:30:00', 'DELIVERED', 3200, 300, 60, 2960, 30, 32, 1),
(1008, 508, 6, 102, 'Bangalore', 'Indiranagar', '2026-09-26 09:30:00', 'DELIVERED', 650, 50, 30, 630, 12, 15, 0),

-- Gurgaon
(2001, 601, 7, 103, 'Gurgaon', 'Cyber Hub', '2026-09-15 13:00:00', 'DELIVERED', 1400, 100, 40, 1340, 15, 25, 0),
(2002, 602, 7, 103, 'Gurgaon', 'Cyber Hub', '2026-09-20 19:30:00', 'DELIVERED', 1800, 150, 50, 1700, 20, 30, 0),
(2003, 603, 8, 103, 'Gurgaon', 'Sector 29', '2026-09-18 18:00:00', 'DELIVERED', 1100, 100, 35, 1035, 15, 22, 0),
(2004, 604, 9, 103, 'Gurgaon', 'Cyber Hub', '2026-09-22 20:00:00', 'DELIVERED', 2500, 200, 50, 2350, 25, 30, 1),
(2005, 605, 10, 103, 'Gurgaon', 'Sector 29', '2026-09-23 21:00:00', 'DELIVERED', 2800, 250, 60, 2610, 28, 35, 1),
(2006, 606, 11, 103, 'Gurgaon', 'DLF Phase 4', '2026-09-24 14:00:00', 'DELIVERED', 2200, 180, 45, 2065, 22, 26, 0),
(2007, 607, 12, 103, 'Gurgaon', 'Ambience Mall', '2026-09-25 19:00:00', 'DELIVERED', 1900, 150, 40, 1790, 20, 28, 0),

-- Mumbai
(3001, 701, 13, 104, 'Mumbai', 'Colaba', '2026-09-16 22:00:00', 'DELIVERED', 1600, 100, 40, 1540, 18, 24, 0),
(3002, 702, 14, 104, 'Mumbai', 'Fort', '2026-09-17 13:30:00', 'DELIVERED', 2100, 150, 45, 1995, 20, 26, 0),
(3003, 703, 15, 104, 'Mumbai', 'Vile Parle', '2026-09-19 20:30:00', 'DELIVERED', 3500, 300, 60, 3260, 25, 32, 1),
(3004, 704, 16, 104, 'Mumbai', 'Fort', '2026-09-21 14:00:00', 'DELIVERED', 2700, 200, 50, 2550, 22, 30, 0),
(3005, 705, 17, 104, 'Mumbai', 'Lower Parel', '2026-09-23 21:30:00', 'DELIVERED', 4200, 400, 70, 3870, 30, 35, 1),
(3006, 706, 18, 104, 'Mumbai', 'Marine Lines', '2026-09-24 10:00:00', 'DELIVERED', 800, 50, 30, 780, 10, 18, 0);

-- Cart Events for Funnel Drop-off Analysis (40% cart abandonment)
INSERT INTO cart_events VALUES
(1, 'SESS_101', 501, 1, 'ADD_TO_CART', '2026-09-20 12:15:00', 1200, NULL),
(2, 'SESS_101', 501, 1, 'CHECKOUT_PAGE', '2026-09-20 12:18:00', 1200, NULL),
(3, 'SESS_101', 501, 1, 'ORDER_PLACED', '2026-09-20 12:20:00', 1200, NULL),

(4, 'SESS_102', 502, 2, 'ADD_TO_CART', '2026-09-20 12:22:00', 850, NULL),
(5, 'SESS_102', 502, 2, 'CHECKOUT_PAGE', '2026-09-20 12:25:00', 850, 'DELIVERY_FEE_HIGH'),

(6, 'SESS_103', 503, 1, 'ADD_TO_CART', '2026-09-20 13:00:00', 600, NULL),
(7, 'SESS_103', 503, 1, 'CHECKOUT_PAGE', '2026-09-20 13:05:00', 600, 'PAYMENT_FAILED'),

(8, 'SESS_104', 504, 3, 'ADD_TO_CART', '2026-09-20 13:10:00', 1500, NULL),
(9, 'SESS_104', 504, 3, 'CHECKOUT_PAGE', '2026-09-20 13:12:00', 1500, 'ETA_TOO_LONG'),

(10, 'SESS_105', 505, 5, 'ADD_TO_CART', '2026-09-20 13:30:00', 2100, NULL),
(11, 'SESS_105', 505, 5, 'ORDER_PLACED', '2026-09-20 13:35:00', 2100, NULL);

-- Hourly Order Traffic for Sunday Spike Investigation
INSERT INTO hourly_order_traffic VALUES
(1, '2026-09-13', '19:00-21:00', 'Sunday', 12000, 11200, 180000, 97.5, 0),
(2, '2026-09-20', '19:00-21:00', 'Sunday', 12500, 11800, 185000, 98.0, 0),
(3, '2026-09-27', '19:00-21:00', 'Sunday', 49000, 14200, 950000, 48.2, 1); -- 300% spike, but users didn't spike 300% and payment success tanked (Bot / coupon loop anomaly!)

-- Restaurant Churn Metrics for Question 7
INSERT INTO restaurant_churn_metrics VALUES
(1, 'Meghana Foods', 'Bangalore', 0, 450, 420, 1.2, 0.8, 4.6, 0),
(2, 'Truffles', 'Bangalore', 1, 380, 390, 2.1, 1.1, 4.5, 0),
(7, 'Haldirams', 'Gurgaon', 0, 290, 310, 3.4, 2.0, 4.2, 0),
(18, 'Kyani & Co', 'Mumbai', 24, 18, 95, 14.5, 8.2, 3.8, 1),
(99, 'Spice Route Cloud Kitchen', 'Bangalore', 28, 4, 140, 22.0, 15.0, 2.9, 1);

-- City Economics for Question 9 (Identical order volume, different revenue)
INSERT INTO city_economics VALUES
('Chandigarh', 100000, 35000000, 350.0, 0.16, 45.0, 30.0, 'Fast Food / QSR'),
('Pune', 100000, 52000000, 520.0, 0.22, 25.0, 45.0, 'Multi-Cuisine / Casual Dining');

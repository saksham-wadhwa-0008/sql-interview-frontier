"""Track 1: Swiggy Hyperlocal & Food-Tech Analytics Practice Suite."""
from arena.problems.model import Problem

TRACK_NAME = "Track 1: Swiggy Hyperlocal & Food-Tech Analytics"

PROBLEMS = [
    Problem(
        id="SWIGGY-01",
        title="Top 5 Restaurants by Order Value in Each City (Last 30 Days)",
        track=TRACK_NAME,
        difficulty="Medium",
        category="SQL",
        description=(
            "Write a SQL query to identify the top 5 restaurants by total order value in each city "
            "for the last 30 days (filtering for orders placed between '2026-09-01' and '2026-09-30' "
            "with status 'DELIVERED').\n\n"
            "Return columns: `city`, `restaurant_name`, `total_order_value`, and `city_rank`. "
            "Sort the results by `city` ASC and `city_rank` ASC."
        ),
        schema_tables=["orders", "restaurants"],
        hints=[
            "Join `orders` and `restaurants` on `restaurant_id`.",
            "Filter `order_status = 'DELIVERED'` and `order_timestamp >= '2026-09-01'`.",
            "Aggregate with `SUM(total_order_value)` grouped by city, restaurant_id, and name.",
            "Use `DENSE_RANK() OVER (PARTITION BY city ORDER BY SUM(total_order_value) DESC)` in a CTE.",
            "Filter `city_rank <= 5` in the outer query."
        ],
        starter_sql=(
            "-- Write a query to find the top 5 restaurants by order value in each city for last 30 days\n"
            "WITH city_sales AS (\n"
            "    -- Your code here\n"
            ")\n"
            "SELECT * FROM city_sales WHERE city_rank <= 5\n"
            "ORDER BY city, city_rank;"
        ),
        reference_sql=(
            "WITH ranked_restaurants AS (\n"
            "    SELECT\n"
            "        r.city,\n"
            "        r.name AS restaurant_name,\n"
            "        ROUND(SUM(o.total_order_value), 2) AS total_order_value,\n"
            "        DENSE_RANK() OVER (\n"
            "            PARTITION BY r.city\n"
            "            ORDER BY SUM(o.total_order_value) DESC\n"
            "        ) AS city_rank\n"
            "    FROM orders o\n"
            "    JOIN restaurants r ON o.restaurant_id = r.restaurant_id\n"
            "    WHERE o.order_status = 'DELIVERED'\n"
            "      AND o.order_timestamp >= '2026-09-01'\n"
            "      AND o.order_timestamp <= '2026-09-30 23:59:59'\n"
            "    GROUP BY r.city, r.restaurant_id, r.name\n"
            ")\n"
            "SELECT city, restaurant_name, total_order_value, city_rank\n"
            "FROM ranked_restaurants\n"
            "WHERE city_rank <= 5\n"
            "ORDER BY city ASC, city_rank ASC;"
        ),
        bigquery_notes=(
            "In Google BigQuery, you can use the `QUALIFY` clause to filter window functions directly "
            "without needing an outer CTE:\n"
            "```sql\n"
            "SELECT r.city, r.name AS restaurant_name, ROUND(SUM(o.total_order_value), 2) AS total_order_value,\n"
            "       DENSE_RANK() OVER(PARTITION BY r.city ORDER BY SUM(o.total_order_value) DESC) as city_rank\n"
            "FROM `orders` o JOIN `restaurants` r ON o.restaurant_id = r.restaurant_id\n"
            "WHERE o.order_status = 'DELIVERED' AND o.order_timestamp >= '2026-09-01'\n"
            "GROUP BY 1, 2\n"
            "QUALIFY city_rank <= 5\n"
            "ORDER BY city, city_rank;\n"
            "```"
        ),
        tsql_notes=(
            "In T-SQL (SQL Server), use a Common Table Expression (CTE) or derived table since QUALIFY "
            "is not supported. Partition by `r.city` using `DENSE_RANK()`."
        ),
        analytical_breakdown=(
            "**Key Interview Nuance**:\n"
            "1. Why `DENSE_RANK()` over `ROW_NUMBER()`? If two top restaurants generate identical sales, "
            "business logic requires both to be recognized without arbitrarily dropping one.\n"
            "2. Date Windowing: Ensure filtering on `DELIVERED` status only; cancelled or refunded orders "
            "must not inflate gross merchandise value (GMV)."
        )
    ),
    Problem(
        id="SWIGGY-02",
        title="Delivery Partner Efficiency Deep Dive (8 in 2h vs 3 in 45m)",
        track=TRACK_NAME,
        difficulty="Medium",
        category="Product Analytics",
        description=(
            "A delivery partner completes 8 orders in 2 hours (120 mins). Another completes 3 orders in 45 mins.\n"
            "Write a query over `delivery_trips` for partners 101 and 102 to compute:\n"
            "- `partner_id`\n"
            "- `orders_delivered`\n"
            "- `duration_minutes`\n"
            "- `minutes_per_order` (rounded to 2 decimal places)\n"
            "- `km_per_order` (distance_km / orders_delivered, rounded to 2 decimal places)\n"
            "- `utilization_pct` (active_working_minutes / duration_minutes * 100, rounded to 1 decimal place)\n"
            "Order results by `partner_id` ASC."
        ),
        schema_tables=["delivery_trips"],
        hints=[
            "Filter for `partner_id IN (101, 102)`.",
            "Cast integers to float when calculating division to prevent integer truncation.",
            "Use `ROUND(..., 2)`."
        ],
        starter_sql=(
            "SELECT\n"
            "    partner_id,\n"
            "    orders_delivered,\n"
            "    duration_minutes,\n"
            "    -- Calculate minutes_per_order, km_per_order, and utilization_pct\n"
            "FROM delivery_trips\n"
            "WHERE partner_id IN (101, 102)\n"
            "ORDER BY partner_id;"
        ),
        reference_sql=(
            "SELECT\n"
            "    partner_id,\n"
            "    orders_delivered,\n"
            "    duration_minutes,\n"
            "    ROUND(CAST(duration_minutes AS REAL) / orders_delivered, 2) AS minutes_per_order,\n"
            "    ROUND(distance_km / orders_delivered, 2) AS km_per_order,\n"
            "    ROUND((CAST(active_working_minutes AS REAL) / duration_minutes) * 100.0, 1) AS utilization_pct\n"
            "FROM delivery_trips\n"
            "WHERE partner_id IN (101, 102)\n"
            "ORDER BY partner_id ASC;"
        ),
        analytical_breakdown=(
            "**The Definitive Answer to the Interviewer**:\n"
            "1. **Superficial metric**: Both complete orders at the exact same rate: 8/120 = 0.0667 orders/min (15.0 mins/order, or 4.0 orders/hour).\n"
            "2. **The Deeper Truth**: Partner 101 is significantly more operationally efficient because:\n"
            "   - **Route Density**: Partner 101 covered 3.06 km per order vs Partner 102's 3.73 km per order (higher delivery clustering / batching).\n"
            "   - **Endurance & Fatigue Resistance**: Maintaining 4.0 orders/hr over 2 full continuous hours (with 87.5% active utilization) is significantly harder than a 45-minute sprint.\n"
            "   - **Cost per Order**: The platform incurs lower idle compensation per delivered order when utilization stays high across standard shift durations."
        )
    ),
    Problem(
        id="SWIGGY-03",
        title="Sunday 7-9 PM 300% Spike: Demand Surge vs Data Anomaly Investigation",
        track=TRACK_NAME,
        difficulty="Hard",
        category="Product Analytics",
        description=(
            "Orders spiked 300% on Sunday between 7-9 PM. Write a diagnostic query over `hourly_order_traffic` "
            "comparing the latest Sunday record against normal Sundays.\n"
            "Calculate: `log_date`, `orders_count`, `unique_users`,\n"
            "`orders_per_user` (ROUND(orders_count * 1.0 / unique_users, 2)),\n"
            "`requests_per_order` (ROUND(app_api_requests * 1.0 / orders_count, 1)),\n"
            "`payment_gateway_success_pct`, and `verdict`:\n"
            "  If `orders_per_user > 2.0 OR payment_gateway_success_pct < 60.0`, label as 'ANOMALY_BOT_OR_LOOP', "
            "else 'GENUINE_SURGE'.\n"
            "Order by `log_date` ASC."
        ),
        schema_tables=["hourly_order_traffic"],
        hints=[
            "Use `CASE WHEN` to evaluate anomaly criteria.",
            "Cast or multiply by 1.0 to ensure floating point division."
        ],
        starter_sql=(
            "SELECT\n"
            "    log_date,\n"
            "    orders_count,\n"
            "    unique_users,\n"
            "    -- compute orders_per_user, requests_per_order, payment_gateway_success_pct, verdict\n"
            "FROM hourly_order_traffic\n"
            "ORDER BY log_date;"
        ),
        reference_sql=(
            "SELECT\n"
            "    log_date,\n"
            "    orders_count,\n"
            "    unique_users,\n"
            "    ROUND(orders_count * 1.0 / unique_users, 2) AS orders_per_user,\n"
            "    ROUND(app_api_requests * 1.0 / orders_count, 1) AS requests_per_order,\n"
            "    payment_gateway_success_pct,\n"
            "    CASE\n"
            "        WHEN (orders_count * 1.0 / unique_users) > 2.0 OR payment_gateway_success_pct < 60.0\n"
            "        THEN 'ANOMALY_BOT_OR_LOOP'\n"
            "        ELSE 'GENUINE_SURGE'\n"
            "    END AS verdict\n"
            "FROM hourly_order_traffic\n"
            "ORDER BY log_date ASC;"
        ),
        analytical_breakdown=(
            "**Forensic Investigation Framework (Deliver this in the interview)**:\n"
            "1. **Hypothesis Tree**: Is it Macro Demand, Technical Glitch, or Malicious Loop?\n"
            "   - **Macro Demand**: Major event (IPL Final, Ind vs Pak match, sudden torrential rain, massive marketing push notification blast). If true: Unique Users should scale proportionately with orders (~1:1 ratio), and payment success stays stable.\n"
            "   - **Data Duplication / Pipeline Anomaly**: Kafka message replay, ETL retry job duplicating ingestion batches. Check `COUNT(DISTINCT order_id) vs COUNT(*)` and backend transaction logs.\n"
            "   - **Bot / Fraud / Gateway Glitch**: Infinite retry loop on failed checkouts, or promo code vulnerability being exploited by automated scripts. Clues: Order-to-user ratio spikes to 3.45x, API request volume explodes, payment success rate collapses."
        )
    ),
    Problem(
        id="SWIGGY-04",
        title="Delivery Time Jump (28m to 35m) Root Cause Decomposition",
        track=TRACK_NAME,
        difficulty="Medium",
        category="Product Analytics",
        description=(
            "Swiggy's average delivery time increased from 28 to 35 minutes this week.\n"
            "Deconstruct total delivery time into Kitchen Prep Time vs Rider Transit Time across normal vs rain-affected orders.\n"
            "Write a query over `orders` returning:\n"
            "- `is_rain_affected`\n"
            "- `order_count`\n"
            "- `avg_prep_time_mins` (ROUND(AVG(prep_time_mins), 1))\n"
            "- `avg_transit_time_mins` (ROUND(AVG(delivery_time_mins - prep_time_mins), 1))\n"
            "- `avg_total_delivery_mins` (ROUND(AVG(delivery_time_mins), 1))\n"
            "Filter for status 'DELIVERED' and group by `is_rain_affected` ORDER BY `is_rain_affected` ASC."
        ),
        schema_tables=["orders"],
        hints=[
            "Subtract `prep_time_mins` from `delivery_time_mins` to isolate rider transit time.",
            "Group by `is_rain_affected`."
        ],
        starter_sql=(
            "SELECT\n"
            "    is_rain_affected,\n"
            "    COUNT(*) AS order_count,\n"
            "    -- Calculate prep, transit, and total averages\n"
            "FROM orders\n"
            "WHERE order_status = 'DELIVERED'\n"
            "GROUP BY is_rain_affected\n"
            "ORDER BY is_rain_affected;"
        ),
        reference_sql=(
            "SELECT\n"
            "    is_rain_affected,\n"
            "    COUNT(*) AS order_count,\n"
            "    ROUND(AVG(prep_time_mins), 1) AS avg_prep_time_mins,\n"
            "    ROUND(AVG(delivery_time_mins - prep_time_mins), 1) AS avg_transit_time_mins,\n"
            "    ROUND(AVG(delivery_time_mins), 1) AS avg_total_delivery_mins\n"
            "FROM orders\n"
            "WHERE order_status = 'DELIVERED'\n"
            "GROUP BY is_rain_affected\n"
            "ORDER BY is_rain_affected ASC;"
        ),
        analytical_breakdown=(
            "**Investigation Playbook (MECE Root Cause Tree)**:\n"
            "Deconstruct the funnel into 4 distinct phases:\n"
            "1. **Rider Assignment SLA**: Time from customer payment to rider accept (Supply crunch? Low rider logins?)\n"
            "2. **First-Mile Transit**: Rider accept to arrival at restaurant (Traffic? Geohash dispatch radius expanded?)\n"
            "3. **Kitchen Prep Delay (KPT)**: Arrival to Food Marked Ready (Merchant backlog? High offline walk-in rush?)\n"
            "4. **Last-Mile Delivery**: Food Picked Up to Customer Doorstep (Rain? Waterlogging? Apartment entry bottlenecks?)\n"
            "Look for shift in mix: Did long-distance orders (distance > 7km) increase in proportion?"
        )
    ),
    Problem(
        id="SWIGGY-05",
        title="Restaurant Partner Health Scorecard (Top 5 Core Metrics)",
        track=TRACK_NAME,
        difficulty="Medium",
        category="Product Analytics",
        description=(
            "Design the restaurant health scorecard. Write a query summarizing performance for each restaurant:\n"
            "Return:\n"
            "- `restaurant_id`\n"
            "- `name`\n"
            "- `total_orders`\n"
            "- `cancellation_rate_pct` (ROUND(COUNT(CASE WHEN order_status = 'CANCELLED' THEN 1 END) * 100.0 / COUNT(*), 1))\n"
            "- `avg_prep_time_mins` (ROUND(AVG(prep_time_mins), 1))\n"
            "- `avg_rating` (from `restaurants` table)\n"
            "- `gross_revenue` (ROUND(SUM(CASE WHEN order_status = 'DELIVERED' THEN total_order_value ELSE 0 END), 2))\n"
            "Join `restaurants` and `orders`. Group by `r.restaurant_id, r.name, r.avg_rating`.\n"
            "Filter to restaurants with at least 1 order, and order by `gross_revenue` DESC."
        ),
        schema_tables=["restaurants", "orders"],
        hints=[
            "Use conditional aggregation `COUNT(CASE WHEN ... THEN 1 END)`.",
            "Sum revenue only for `DELIVERED` orders."
        ],
        starter_sql=(
            "SELECT\n"
            "    r.restaurant_id,\n"
            "    r.name,\n"
            "    COUNT(o.order_id) AS total_orders,\n"
            "    -- Calculate cancellation_rate_pct, avg_prep_time_mins, avg_rating, gross_revenue\n"
            "FROM restaurants r\n"
            "JOIN orders o ON r.restaurant_id = o.restaurant_id\n"
            "GROUP BY r.restaurant_id, r.name, r.avg_rating\n"
            "ORDER BY gross_revenue DESC;"
        ),
        reference_sql=(
            "SELECT\n"
            "    r.restaurant_id,\n"
            "    r.name,\n"
            "    COUNT(o.order_id) AS total_orders,\n"
            "    ROUND(COUNT(CASE WHEN o.order_status = 'CANCELLED' THEN 1 END) * 100.0 / COUNT(o.order_id), 1) AS cancellation_rate_pct,\n"
            "    ROUND(AVG(o.prep_time_mins), 1) AS avg_prep_time_mins,\n"
            "    r.avg_rating,\n"
            "    ROUND(SUM(CASE WHEN o.order_status = 'DELIVERED' THEN o.total_order_value ELSE 0 END), 2) AS gross_revenue\n"
            "FROM restaurants r\n"
            "JOIN orders o ON r.restaurant_id = o.restaurant_id\n"
            "GROUP BY r.restaurant_id, r.name, r.avg_rating\n"
            "ORDER BY gross_revenue DESC;"
        ),
        analytical_breakdown=(
            "**The Top 5 Health Metrics to defend in the interview**:\n"
            "1. **Merchant-Induced Cancellation Rate**: (Leading indicator of operational friction / kitchen chaos).\n"
            "2. **Kitchen Prep Time (KPT) vs Promised SLA**: (High prep time traps delivery partners, causing network delays).\n"
            "3. **Menu Item Availability / OOS (Out of Stock) Rate**: (High OOS destroys conversion & search ranking).\n"
            "4. **Net Food Quality Rating (NPS/CSAT)**: (Threshold < 3.8 indicates imminent merchant churn).\n"
            "5. **30-Day Repeat Customer Rate**: (Measures long-term organic retention vs one-off discount seekers)."
        )
    ),
    Problem(
        id="SWIGGY-06",
        title="40% Cart Abandonment Funnel Drop-off Analysis",
        track=TRACK_NAME,
        difficulty="Medium",
        category="Product Analytics",
        description=(
            "40% of users who add items to cart never place the order. Write a query over `cart_events` "
            "to analyze the drop-off reasons for sessions that added items to cart but did NOT complete an order.\n"
            "Return:\n"
            "- `dropoff_reason` (filter for non-null reasons)\n"
            "- `dropoff_count`\n"
            "- `pct_of_total_dropoffs` (ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM cart_events WHERE dropoff_reason IS NOT NULL), 1))\n"
            "Order by `dropoff_count` DESC, `dropoff_reason` ASC."
        ),
        schema_tables=["cart_events"],
        hints=[
            "Filter `WHERE dropoff_reason IS NOT NULL`.",
            "Use a subquery to compute the total denominator count."
        ],
        starter_sql=(
            "SELECT\n"
            "    dropoff_reason,\n"
            "    COUNT(*) AS dropoff_count,\n"
            "    -- Calculate pct_of_total_dropoffs\n"
            "FROM cart_events\n"
            "WHERE dropoff_reason IS NOT NULL\n"
            "GROUP BY dropoff_reason\n"
            "ORDER BY dropoff_count DESC;"
        ),
        reference_sql=(
            "SELECT\n"
            "    dropoff_reason,\n"
            "    COUNT(*) AS dropoff_count,\n"
            "    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM cart_events WHERE dropoff_reason IS NOT NULL), 1) AS pct_of_total_dropoffs\n"
            "FROM cart_events\n"
            "WHERE dropoff_reason IS NOT NULL\n"
            "GROUP BY dropoff_reason\n"
            "ORDER BY dropoff_count DESC, dropoff_reason ASC;"
        ),
        analytical_breakdown=(
            "**Product Funnel Diagnostic Steps**:\n"
            "1. **Price Shock Analysis**: Compare items total vs checkout final total (Packaging fee + Delivery surge + Platform fee + GST). High drop-offs on small carts (AOV < ₹200) signify delivery fee sensitivity.\n"
            "2. **ETA Sensitivity**: Did ETA jump from 25m to 55m when delivery address was finalized?\n"
            "3. **Coupon Friction**: User attempted coupon code, saw error 'Coupon invalid on this merchant', and abandoned cart.\n"
            "4. **Payment Gateway Latency**: Check drop-offs at OTP/payment screen."
        )
    ),
    Problem(
        id="SWIGGY-07",
        title="Restaurant 30-Day Churn Feature Engineering Dataset",
        track=TRACK_NAME,
        difficulty="Hard",
        category="Data Modeling",
        description=(
            "Swiggy wants to predict which restaurant partners will churn in the next 30 days.\n"
            "Write a feature engineering query over `restaurant_churn_metrics` that constructs standard ML features:\n"
            "- `restaurant_id`\n"
            "- `name`\n"
            "- `city`\n"
            "- `days_since_last_order`\n"
            "- `order_growth_ratio` (ROUND(orders_last_30d * 1.0 / NULLIF(orders_prev_30d, 0), 2))\n"
            "- `cancellation_rate_pct`\n"
            "- `sla_breach_rate_pct`\n"
            "- `churn_risk_flag` (1 if days_since_last_order >= 15 OR order_growth_ratio < 0.50 OR rating_last_30d < 3.5 ELSE 0)\n"
            "Order by `churn_risk_flag` DESC, `days_since_last_order` DESC."
        ),
        schema_tables=["restaurant_churn_metrics"],
        hints=[
            "Use `NULLIF(orders_prev_30d, 0)` to avoid division by zero errors.",
            "Use `CASE WHEN` to evaluate `churn_risk_flag`."
        ],
        starter_sql=(
            "SELECT\n"
            "    restaurant_id,\n"
            "    name,\n"
            "    city,\n"
            "    days_since_last_order,\n"
            "    -- Calculate order_growth_ratio, cancellation_rate_pct, sla_breach_rate_pct, churn_risk_flag\n"
            "FROM restaurant_churn_metrics\n"
            "ORDER BY churn_risk_flag DESC;"
        ),
        reference_sql=(
            "SELECT\n"
            "    restaurant_id,\n"
            "    name,\n"
            "    city,\n"
            "    days_since_last_order,\n"
            "    ROUND(orders_last_30d * 1.0 / NULLIF(orders_prev_30d, 0), 2) AS order_growth_ratio,\n"
            "    cancellation_rate_pct,\n"
            "    sla_breach_rate_pct,\n"
            "    CASE\n"
            "        WHEN days_since_last_order >= 15\n"
            "          OR (orders_last_30d * 1.0 / NULLIF(orders_prev_30d, 0)) < 0.50\n"
            "          OR rating_last_30d < 3.5\n"
            "        THEN 1\n"
            "        ELSE 0\n"
            "    END AS churn_risk_flag\n"
            "FROM restaurant_churn_metrics\n"
            "ORDER BY churn_risk_flag DESC, days_since_last_order DESC;"
        ),
        analytical_breakdown=(
            "**Leading vs Lagging Indicators for Churn**:\n"
            "- **Leading**: Increased out-of-stock frequency, slow kitchen response time, app login frequency dropping, merchant lowering discount participation, rating dropping below 3.8.\n"
            "- **Lagging**: Zero orders for 14 days, POS device turned off, contract cancellation notice."
        )
    ),
    Problem(
        id="SWIGGY-08",
        title="Rain Demand Surge (60% Increase) & Dynamic Pricing Elasticity",
        track=TRACK_NAME,
        difficulty="Hard",
        category="Product Analytics",
        description=(
            "Historical data shows rain increases demand by 60%, while rider availability drops by 35%.\n"
            "Write a simulation query over `orders` comparing normal orders vs rain-affected orders to calculate:\n"
            "- `is_rain_affected`\n"
            "- `order_count`\n"
            "- `avg_food_amount` (ROUND(AVG(food_amount), 2))\n"
            "- `avg_delivery_fee` (ROUND(AVG(delivery_fee), 2))\n"
            "- `avg_total_value` (ROUND(AVG(total_order_value), 2))\n"
            "Filter for status 'DELIVERED', group by `is_rain_affected` ORDER BY `is_rain_affected` ASC."
        ),
        schema_tables=["orders"],
        hints=[
            "Filter `order_status = 'DELIVERED'`.",
            "Group by `is_rain_affected`."
        ],
        starter_sql=(
            "SELECT\n"
            "    is_rain_affected,\n"
            "    COUNT(*) AS order_count,\n"
            "    -- Calculate average food amount, delivery fee, and total value\n"
            "FROM orders\n"
            "WHERE order_status = 'DELIVERED'\n"
            "GROUP BY is_rain_affected\n"
            "ORDER BY is_rain_affected;"
        ),
        reference_sql=(
            "SELECT\n"
            "    is_rain_affected,\n"
            "    COUNT(*) AS order_count,\n"
            "    ROUND(AVG(food_amount), 2) AS avg_food_amount,\n"
            "    ROUND(AVG(delivery_fee), 2) AS avg_delivery_fee,\n"
            "    ROUND(AVG(total_order_value), 2) AS avg_total_value\n"
            "FROM orders\n"
            "WHERE order_status = 'DELIVERED'\n"
            "GROUP BY is_rain_affected\n"
            "ORDER BY is_rain_affected ASC;"
        ),
        analytical_breakdown=(
            "**Dynamic Pricing Strategy Without Churning Customers**:\n"
            "1. **Elasticity Windowing**: Demand during rain is relatively price-inelastic on food, but highly sensitive to perceived 'unfairness' / gouging.\n"
            "2. **Transparent Badging**: Label the fee explicitly as 'Monsoon Rider Incentive (100% passed to delivery partner)' rather than generic 'Surge Fee'.\n"
            "3. **Geohash Throttling**: Rather than surging universally across the city, restrict surge dynamically to waterlogged geohashes and high-prep restaurant clusters.\n"
            "4. **Minimum Order Thresholds**: Waive surge fees for high-value carts (AOV > ₹1,000) where platform take-rate margin absorbs rider incentive costs."
        )
    ),
    Problem(
        id="SWIGGY-09",
        title="Two Cities with Equal Volumes but Divergent Revenue Breakdown",
        track=TRACK_NAME,
        difficulty="Medium",
        category="Product Analytics",
        description=(
            "Chandigarh and Pune both report exactly 100,000 orders, but Pune generates ₹5.2 Cr revenue "
            "while Chandigarh generates ₹3.5 Cr.\n"
            "Write a diagnostic query over `city_economics` to compute:\n"
            "- `city`\n"
            "- `order_volume`\n"
            "- `average_order_value`\n"
            "- `take_rate_pct`\n"
            "- `net_platform_take_per_order`:\n"
            "  `ROUND((average_order_value * take_rate_pct) + avg_delivery_fee - avg_discount_per_order, 2)`\n"
            "- `total_revenue`\n"
            "Order by `total_revenue` DESC."
        ),
        schema_tables=["city_economics"],
        hints=[
            "Compute net take per order by multiplying AOV by take rate, adding delivery fee, and subtracting discounts."
        ],
        starter_sql=(
            "SELECT\n"
            "    city,\n"
            "    order_volume,\n"
            "    average_order_value,\n"
            "    take_rate_pct,\n"
            "    -- Calculate net_platform_take_per_order and total_revenue\n"
            "FROM city_economics\n"
            "ORDER BY total_revenue DESC;"
        ),
        reference_sql=(
            "SELECT\n"
            "    city,\n"
            "    order_volume,\n"
            "    average_order_value,\n"
            "    take_rate_pct,\n"
            "    ROUND((average_order_value * take_rate_pct) + avg_delivery_fee - avg_discount_per_order, 2) AS net_platform_take_per_order,\n"
            "    total_revenue\n"
            "FROM city_economics\n"
            "ORDER BY total_revenue DESC;"
        ),
        analytical_breakdown=(
            "**Key Investigation Factors for Discrepancy**:\n"
            "1. **Basket Size & AOV**: Pune AOV is ₹520 vs Chandigarh ₹350 (+48.5% larger baskets in Pune due to multi-item corporate/family dinner orders vs single quick-bites).\n"
            "2. **Merchant Take-Rate Mix**: Pune has higher casual/fine-dining penetration (22% commission) vs Chandigarh high QSR/fast-food penetration (16% commission).\n"
            "3. **Discount Subsidization**: Chandigarh market is more discount-dependent (₹45 discount burned per order vs ₹25 in Pune).\n"
            "4. **Logistics Cost / Delivery Fee**: Average delivery distance in Pune is higher, enabling ₹45 delivery fee collection vs ₹30 in Chandigarh."
        )
    )
]

# Swiggy / Hyperlocal Food-Tech Interview Master Guide

> *Structured SQL solutions, BigQuery dialects, and analytical breakdowns for hyperlocal marketplace interviews.*

---

## Round 1: SQL & Analytics (60 mins)

### Question 1: Top 5 Restaurants by Order Value in Each City (Last 30 Days)
**Problem Statement**: Write a query to find the top 5 restaurants by order value in each city for the last 30 days.

#### SQL Solution (Standard ANSI / SQLite / PostgreSQL):
```sql
WITH city_restaurant_sales AS (
    SELECT
        r.city,
        r.name AS restaurant_name,
        ROUND(SUM(o.total_order_value), 2) AS total_order_value,
        DENSE_RANK() OVER (
            PARTITION BY r.city 
            ORDER BY SUM(o.total_order_value) DESC
        ) AS city_rank
    FROM orders o
    JOIN restaurants r ON o.restaurant_id = r.restaurant_id
    WHERE o.order_status = 'DELIVERED'
      AND o.order_timestamp >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
    GROUP BY r.city, r.restaurant_id, r.name
)
SELECT city, restaurant_name, total_order_value, city_rank
FROM city_restaurant_sales
WHERE city_rank <= 5
ORDER BY city ASC, city_rank ASC;
```

#### Google BigQuery Dialect (Using `QUALIFY`):
```sql
SELECT
    r.city,
    r.name AS restaurant_name,
    ROUND(SUM(o.total_order_value), 2) AS total_order_value,
    DENSE_RANK() OVER (PARTITION BY r.city ORDER BY SUM(o.total_order_value) DESC) AS city_rank
FROM `orders` o
JOIN `restaurants` r ON o.restaurant_id = r.restaurant_id
WHERE o.order_status = 'DELIVERED'
  AND o.order_timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY 1, 2, r.restaurant_id
QUALIFY city_rank <= 5
ORDER BY city, city_rank;
```

#### Key Interview Defense:
1. **Why `DENSE_RANK()` vs `ROW_NUMBER()`?**
   - If two restaurants tie at Rank 5 with identical GMV, `ROW_NUMBER()` arbitrarily drops one based on internal row ordering, creating unfair commercial bias. `DENSE_RANK()` includes both and doesn't skip subsequent ranks.
2. **Filtering on Status**:
   - Only include `DELIVERED` orders. Cancelled, refunded, or abandoned carts must never inflate gross sales.

---

### Question 2: Delivery Partner Efficiency Breakdown
**Problem Statement**: A delivery partner completes 8 orders in 2 hours. Another completes 3 orders in 45 mins. Who is more efficient and why?

#### Mathematical / Rate Reality:
- **Partner A**: 8 orders / 120 mins = **0.0667 orders/min** (15.0 mins/order = **4.0 orders/hour**).
- **Partner B**: 3 orders / 45 mins = **0.0667 orders/min** (15.0 mins/order = **4.0 orders/hour**).
- *Surface answer*: They have the exact same raw throughput (4.0 orders/hr).

#### Deep Hyperlocal Operational Breakdown (What Interviewers Want to Hear):
**Partner A is significantly more efficient.** Here is why:
1. **Endurance & Shift Fatigue Curve**: Sustaining 4 orders/hour over 2 continuous hours in peak traffic is significantly harder than a 45-minute sprint. Delivery efficiency decays over longer shift durations.
2. **Batching & Route Density**: To deliver 8 orders in 120 minutes, Partner A likely utilized multi-order batching (picking up 2 orders from the same cluster/mall and delivering along a shared corridor), maximizing distance efficiency (e.g. 3.0 km/order vs 3.7 km/order).
3. **Fixed Overhead Amortization**: Every shift has fixed setup time (logging in, getting into the high-demand geohash, initial dispatch latency). Partner A amortized this fixed setup across 8 orders rather than 3.
4. **Platform Unit Economics**: The platform pays minimum hourly guarantees or login incentives. An active partner delivering 8 orders in 2 hours maximizes fleet utilization (85%+ active time vs idle waiting).

---

### Question 3: Sunday 7-9 PM 300% Spike: Genuine Demand vs Data Anomaly
**Problem Statement**: Orders spiked 300% on Sunday between 7-9 PM. How do you investigate if it's genuine demand or a data anomaly?

#### Forensic Investigation Framework:
```mermaid
flowchart TD
    Spike["Orders Spiked 300% on Sunday 7-9 PM"] --> CheckUsers["1. User & Device Ratio Check"]
    CheckUsers --> BotCheck{"Orders vs Unique Users?"}
    BotCheck -->|Ratio ~ 1:1| GenuineUserTraffic["User traffic grew 300%"]
    BotCheck -->|Ratio > 3:1| BotOrLoop["Bot attack or infinite retry loop!"]

    Spike --> CheckPipeline["2. Data Pipeline / Ingestion Audit"]
    CheckPipeline --> PipelineCheck{"Duplicate IDs or Replay?"}
    PipelineCheck -->|Duplicates present| KafkaReplay["Kafka consumer offset replay error"]
    PipelineCheck -->|IDs unique| CleanPipeline["Pipeline healthy"]

    Spike --> CheckBusiness["3. Business & Macro Signals"]
    CheckBusiness --> RainCricket["Rain in top 5 cities? IPL / World Cup Final?"]
    CheckBusiness --> PushNotification["Marketing blast / Glitched coupon code?"]

    Spike --> CheckPayment["4. Payment Gateway & Fulfillment"]
    CheckPayment --> SuccessRate{"Payment Success %"}
    SuccessRate -->|Normal ~95%+| Actual Paid Demand
    SuccessRate -->|Crashed <50%| Timeout Retries / Payment Loop
```

#### Investigation Steps:
1. **Count Distinct vs Total**: Run `SELECT COUNT(*), COUNT(DISTINCT order_id), COUNT(DISTINCT user_id)`. If `COUNT(*)` >> `COUNT(DISTINCT order_id)`, an ETL ingestion/streaming consumer replayed messages.
2. **User Concentration**: If unique users only grew 10% but orders grew 300%, investigate automated bot scripts exploiting a pricing loophole or a frontend bug resubmitting orders on tap.
3. **Payment Gateway Correlation**: Check bank gateway webhooks. If orders were created in `PENDING` state and payment success collapsed from 95% to 40%, users were spamming the submit button during a payment gateway outage.
4. **External Context**: Check rain sensor telemetry across Bangalore/Delhi/Mumbai and major live sporting broadcasts.

---

## Round 2: Product Analytics (45 mins)

### Question 4: Delivery Time Jump (28m to 35m) Investigation
**Problem Statement**: Swiggy's average delivery time increased from 28 to 35 minutes this week. Walk us through your complete investigation.

#### MECE Funnel Decomposition:
Total Delivery Time consists of 4 additive milestones:
$$\text{Total Delivery Time} = T_{\text{assignment}} + T_{\text{first\_mile}} + T_{\text{prep}} + T_{\text{last\_mile}}$$

1. **Rider Assignment SLA ($T_{\text{assignment}}$)**: Order placed to Rider Accepted.
   - *If up*: Supply-demand crunch. Insufficient active delivery partners logged in.
2. **First-Mile Transit ($T_{\text{first\_mile}}$)**: Rider Accepted to Rider Reached Restaurant.
   - *If up*: Dispatch radius widened (sending riders from 4km away instead of 1.5km) or road traffic.
3. **Kitchen Prep Time / KPT ($T_{\text{prep}}$)**: Rider Reached Restaurant to Order Picked Up.
   - *If up*: Restaurant kitchen bottleneck, understaffing, or merchant marked food ready late.
4. **Last-Mile Transit ($T_{\text{last\_mile}}$)**: Order Picked Up to Customer Doorstep.
   - *If up*: Rain/waterlogging, high-rise apartment security gate delays, or longer delivery distance.

#### Dimensional Drill-Down:
- **Geographic slice**: Did the jump occur nationwide, in one city, or within 3 specific geohashes?
- **Distance slice**: Did average delivery distance increase (e.g. users ordering from gourmet restaurants further away)?
- **Mix Shift (Simpson's Paradox)**: Did the proportion of multi-order batched deliveries or rain orders increase from 5% to 30%?

---

### Question 5: Restaurant Partner Health Dashboard Top 5 Metrics
**Problem Statement**: Design a dashboard to track restaurant partner health. What are your top 5 metrics and why?

| # | Metric | Formula / Definition | Strategic Rationale |
|---|---|---|---|
| **1** | **Merchant Cancellation Rate** | `Cancelled by Restaurant / Total Orders` | Leading indicator of operational distress or inventory failure. Directly destroys customer retention. |
| **2** | **KPT vs SLA Variance** | `Actual Kitchen Prep Time - Promised Prep Time` | Measures kitchen predictability. A 10-minute prep delay holds the delivery partner hostage, triggering cascade delays across the city. |
| **3** | **Menu Out-of-Stock (OOS) %** | `Hours Top 20 SKUs marked OOS / Total Operating Hours` | Measures catalog health. High OOS kills search conversion and customer basket completion. |
| **4** | **Customer Net Rating (CSAT)** | `Average Star Rating (Rolling 30 Days) + Food Quality NPS` | Direct signal of culinary quality and packaging integrity. Rating < 3.8 predicts severe volume drop. |
| **5** | **30-Day Repeat Customer Rate** | `Users ordering >= 2 times in 30 days / Unique Customers` | Measures true organic brand loyalty versus mercenary customer acquisition through discounts. |

---

### Question 6: 40% Cart Abandonment Investigation
**Problem Statement**: 40% of users who add items to cart never place the order. How do you find the drop-off reason?

#### Investigation Framework:
1. **Step-by-Step Drop-Off Micro-Funnel**:
   - `Add to Cart` $\to$ `Open Cart Screen` $\to$ `Add Delivery Address` $\to$ `Apply Coupon` $\to$ `Click Pay` $\to$ `Payment Success`.
   - Identify *where* the 40% drop occurs:
     - If drop is on **Cart Screen**: Price shock (delivery fee + packaging fee + taxes).
     - If drop is after **Address Input**: High estimated delivery time (ETA jumped to 60+ mins) or delivery unavailable.
     - If drop is after **Coupon Input**: Coupon rejected / invalid, causing emotional rage-quit.
     - If drop is on **Payment Screen**: Payment gateway failure, OTP lag, or UPI app timeout.
2. **A/B Test Basket Size Segmentation**:
   - Small carts (< ₹200) suffer from fee elasticity: A ₹40 delivery fee on a ₹150 biryani is a 27% surcharge.
   - Large carts (> ₹800) suffer from high ETA or item unavailability.

---

## Round 3: Case Study (60 mins)

### Question 7: Predict 30-Day Restaurant Churn
**Leading vs Lagging Indicators**:
- *Lagging*: Zero orders for 14 days, POS machine powered off. (Too late to intervene).
- *Leading*:
  - Weekly order volume velocity: $\frac{\text{Orders}_{W0}}{\text{Orders}_{W-1}} < 0.70$.
  - Increasing OOS (out-of-stock) hours.
  - Merchant portal login frequency declining.
  - Merchant rejecting platform promotions.
  - Escalating food quality customer complaints.

**Actionable Model Architecture**:
- Feature Store in BigQuery calculating RFM (Recency, Frequency, Monetary) metrics weekly.
- XGBoost classification model scoring churn probability.
- Automated CRM trigger: High-risk partners automatically routed to City Account Managers for commercial renegotiation, menu optimization, or photo shoot upgrades.

---

### Question 8: Rain Increases Orders by 60% — Dynamic Pricing Strategy
**Objective**: Capitalize on 60% surge while preventing customer churn and driver supply collapse.

1. **Supply-Side Reality**: Rain increases demand by 60%, but delivery partner availability drops by 30-40% (riders taking shelter, reluctance to ride in slippery conditions).
2. **Dynamic Surge Design**:
   - **100% Payout Pass-Through**: Clearly communicate in the app: *"Rain surge fee: 100% passed to your delivery partner to incentivize safe delivery."* Transparency mitigates price gouging perception.
   - **Geohash-Level Surge**: Only surge hyper-locally in waterlogged clusters, not across the entire metropolitan area.
   - **Order Throttling / Batching**: Restrict ordering radius to < 4km during severe downpours to keep delivery times under 40 minutes and keep riders close to restaurant hubs.
   - **Cart Value Exemption**: Waive surge fees for high-value orders (> ₹1,000) where platform commission margins absorb rider rain incentives.

---

### Question 9: Two Cities with Equal Volume but Divergent Revenue
**Scenario**: Chandigarh and Pune both have 100,000 orders. Pune generates ₹5.2 Cr revenue; Chandigarh generates ₹3.5 Cr.

#### Decomposition Formula:
$$\text{Platform Revenue} = \text{Orders} \times \left( (\text{AOV} \times \text{Take Rate \%}) + \text{Avg Delivery Fee} - \text{Discount Burn} \right)$$

1. **Average Order Value (AOV)**:
   - Pune corporate tech parks order large multi-person office meals and premium casual dining (AOV = ₹520).
   - Chandigarh orders single-portion quick service snacks (AOV = ₹350).
2. **Category / Take Rate Mix**:
   - Fine dining and dessert brands yield 22-25% commission.
   - High-volume fast-food chains (McDonald's, Domino's) negotiate low 12-15% commission rates.
3. **Discount Burn & Marketing Subsidies**:
   - Chandigarh might be an aggressive growth market where Swiggy burns ₹45 in discount funding per order to gain market share against competitors.
   - Pune is a mature, profitable market burning only ₹15 per order.

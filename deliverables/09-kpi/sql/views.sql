-- KPI views for Control Tower Phase 1 (T14). One view per KPI (kpi_NN_...), helper view kpi_dim_state_region.
-- Run on DuckDB with schemas raw (real Olist, REAL) and syn (synthetic layer, SIMULATED).
-- Definitions: KPI-01..KPI-12 in deliverables/09-kpi/kpi-definitions.md. Late = delivered DATE > estimated DATE (D-006).
-- Each view reuses the logic of the analysis SQL named in its comment, so the dashboard numbers equal the baseline in
-- deliverables/04-analysis/analysis-report.md.

CREATE OR REPLACE VIEW kpi_dim_state_region AS
SELECT * FROM (VALUES
  ('MA','Northeast'),('PI','Northeast'),('CE','Northeast'),('RN','Northeast'),('PB','Northeast'),('PE','Northeast'),
  ('AL','Northeast'),('SE','Northeast'),('BA','Northeast'),
  ('AC','North'),('AM','North'),('AP','North'),('PA','North'),('RO','North'),('RR','North'),('TO','North'),
  ('SP','Southeast'),('RJ','Southeast'),('MG','Southeast'),('ES','Southeast'),
  ('PR','South'),('SC','South'),('RS','South'),
  ('DF','Central-West'),('GO','Central-West'),('MT','Central-West'),('MS','Central-West')
) AS t(state, region);

-- KPI-01 | REAL | src: 04-analysis/sql/01_otd_by_month.sql (purchase-month cohort, G-01)
CREATE OR REPLACE VIEW kpi_01_late_rate_by_month AS
WITH d AS (
  SELECT strftime(order_purchase_timestamp, '%Y-%m') AS month,
         CAST(order_delivered_customer_date AS DATE) > CAST(order_estimated_delivery_date AS DATE) AS is_late
  FROM raw.orders
  WHERE order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL
    AND order_purchase_timestamp >= DATE '2017-01-01' AND order_purchase_timestamp < DATE '2018-09-01'
)
SELECT month, count(*) AS delivered_orders, sum(is_late::INT) AS late_orders,
       round(100.0 * sum(is_late::INT) / count(*), 2) AS late_pct,
       round(100.0 - 100.0 * sum(is_late::INT) / count(*), 2) AS otd_pct,
       (100.0 * sum(is_late::INT) / count(*)) > 8.0 AS over_ceiling
FROM d GROUP BY month;

-- KPI-02 | REAL | src: 04-analysis/sql/13_otd_summary.sql (OTD in the baseline window 2018-01..08, D-013)
CREATE OR REPLACE VIEW kpi_02_otd_window AS
SELECT 'window 2018-01..08' AS scope, sum(delivered_orders) AS delivered_orders, sum(late_orders) AS late_orders,
       round(100.0 * sum(late_orders) / sum(delivered_orders), 2) AS late_pct,
       round(100.0 - 100.0 * sum(late_orders) / sum(delivered_orders), 2) AS otd_pct
FROM kpi_01_late_rate_by_month WHERE month >= '2018-01'
UNION ALL
SELECT 'window non-spike months', sum(delivered_orders), sum(late_orders),
       round(100.0 * sum(late_orders) / sum(delivered_orders), 2),
       round(100.0 - 100.0 * sum(late_orders) / sum(delivered_orders), 2)
FROM kpi_01_late_rate_by_month WHERE month >= '2018-01' AND NOT over_ceiling
UNION ALL
SELECT 'months over 8.0% (of 20)', count(*) FILTER (WHERE over_ceiling), NULL, NULL, NULL FROM kpi_01_late_rate_by_month;

-- KPI-03 | REAL | src: 04-analysis/sql/12_late_volume_by_region.sql (window 2018-01..08)
CREATE OR REPLACE VIEW kpi_03_late_by_region_state AS
WITH d AS (
  SELECT c.customer_state AS state, r.region,
         CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) AS is_late
  FROM raw.orders o JOIN raw.customers c USING (customer_id)
  JOIN kpi_dim_state_region r ON r.state = c.customer_state
  WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
    AND o.order_purchase_timestamp >= DATE '2018-01-01' AND o.order_purchase_timestamp < DATE '2018-09-01'
)
SELECT 'region' AS level, region AS key, count(*) AS delivered_orders, sum(is_late::INT) AS late_orders,
       round(100.0 * avg(is_late::INT), 2) AS late_pct FROM d GROUP BY region
UNION ALL
SELECT 'state', state, count(*), sum(is_late::INT), round(100.0 * avg(is_late::INT), 2) FROM d GROUP BY state;

-- KPI-04 | REAL | src: 04-analysis/sql/11_early_warning_feasibility.sql (feasibility of the G-03 flag, in-sample upper bound)
CREATE OR REPLACE VIEW kpi_04_at_risk_flag_quality AS
WITH base AS (
  SELECT o.order_id, c.customer_state,
         CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) AS is_late,
         date_diff('day', CAST(o.order_delivered_carrier_date AS DATE), CAST(o.order_estimated_delivery_date AS DATE)) AS days_left_at_pickup,
         date_diff('minute', o.order_delivered_carrier_date, o.order_delivered_customer_date) / 1440.0 AS transit_d
  FROM raw.orders o JOIN raw.customers c USING (customer_id)
  WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
    AND o.order_delivered_carrier_date IS NOT NULL
    AND o.order_purchase_timestamp >= DATE '2018-01-01' AND o.order_purchase_timestamp < DATE '2018-09-01'
), thr AS (
  SELECT customer_state, quantile_cont(transit_d, 0.50) AS p50, quantile_cont(transit_d, 0.90) AS p90
  FROM base GROUP BY customer_state
), f AS (
  SELECT b.is_late, (b.days_left_at_pickup < t.p50) AS flag_p50, (b.days_left_at_pickup < t.p90) AS flag_p90
  FROM base b JOIN thr t USING (customer_state)
), rules AS (
  SELECT 'R2 days_left < state p50 transit' AS rule, flag_p50 AS flag, is_late FROM f
  UNION ALL SELECT 'R4 days_left < state p90 transit', flag_p90, is_late FROM f
)
SELECT rule, count(*) AS orders, sum(is_late::INT) AS late_orders, sum(flag::INT) AS flagged,
       round(100.0 * sum((flag AND is_late)::INT) / nullif(sum(is_late::INT), 0), 2) AS recall_pct,
       round(100.0 * sum((flag AND is_late)::INT) / nullif(sum(flag::INT), 0), 2) AS precision_pct
FROM rules GROUP BY rule;

-- KPI-05 | SIMULATED | src: 04-analysis/sql/10_wismo_late_vs_ontime.sql (WISMO tickets per 100 delivered orders)
CREATE OR REPLACE VIEW kpi_05_wismo_per_100_orders AS
WITH orders AS (
  SELECT order_id, bool_or(is_late) AS is_late FROM syn.shipment WHERE status = 'DELIVERED' GROUP BY order_id
), t AS (
  SELECT order_id, count(*) FILTER (WHERE ticket_type = 'WISMO') AS wismo FROM syn.support_ticket GROUP BY order_id
)
SELECT CASE WHEN o.is_late THEN 'late' ELSE 'on_time' END AS group_name, count(*) AS orders,
       round(100.0 * sum(coalesce(t.wismo, 0)) / count(*), 2) AS wismo_per_100_orders
FROM orders o LEFT JOIN t USING (order_id) GROUP BY o.is_late
UNION ALL
SELECT 'ALL', count(*), round(100.0 * sum(coalesce(t.wismo, 0)) / count(*), 2) FROM orders o LEFT JOIN t USING (order_id);

-- KPI-06 | SIMULATED | src: 04-analysis/sql/08_carrier_performance.sql (first-attempt delivery rate)
CREATE OR REPLACE VIEW kpi_06_first_attempt_rate AS
WITH fa AS (
  SELECT shipment_id, count(*) FILTER (WHERE event_type = 'DELIVERY_ATTEMPT_FAILED') AS failed
  FROM syn.shipment_event GROUP BY shipment_id
)
SELECT sh.carrier_id, count(*) AS delivered, round(100.0 * avg((fa.failed = 0)::INT), 2) AS first_attempt_pct
FROM syn.shipment sh JOIN fa USING (shipment_id) WHERE sh.status = 'DELIVERED' GROUP BY sh.carrier_id
UNION ALL
SELECT 'ALL', count(*), round(100.0 * avg((fa.failed = 0)::INT), 2)
FROM syn.shipment sh JOIN fa USING (shipment_id) WHERE sh.status = 'DELIVERED';

-- KPI-07 | SIMULATED | src: 04-analysis/sql/09_exception_detect_resolve.sql (detection lag and time to resolve)
CREATE OR REPLACE VIEW kpi_07_exception_detect_resolve AS
SELECT exception_type, count(*) AS exceptions,
       round(median(detection_lag_hours), 2) AS median_detection_lag_h,
       round(100.0 * avg((detection_lag_hours > 24)::INT), 2) AS pct_detected_after_24h,
       round(median(date_diff('minute', detected_at, resolved_at) / 60.0), 2) AS p50_detect_to_resolve_h,
       round(quantile_cont(date_diff('minute', detected_at, resolved_at) / 60.0, 0.9), 2) AS p90_detect_to_resolve_h
FROM syn.delivery_exception GROUP BY exception_type
UNION ALL
SELECT 'ALL_EXCL_LOST', count(*), round(median(detection_lag_hours), 2),
       round(100.0 * avg((detection_lag_hours > 24)::INT), 2),
       round(median(date_diff('minute', detected_at, resolved_at) / 60.0), 2),
       round(quantile_cont(date_diff('minute', detected_at, resolved_at) / 60.0, 0.9), 2)
FROM syn.delivery_exception WHERE exception_type <> 'LOST';

-- KPI-08 | REAL | src: 04-analysis/sql/07_seller_handover_vs_late.sql (late rate by seller handover timing, all regions)
CREATE OR REPLACE VIEW kpi_08_seller_handover_late AS
WITH it AS (
  SELECT order_id, max(shipping_limit_date) AS limit_ts FROM raw.order_items GROUP BY order_id
), d AS (
  SELECT o.order_delivered_carrier_date > it.limit_ts AS seller_late,
         CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) AS is_late
  FROM raw.orders o JOIN it USING (order_id)
  WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
    AND o.order_delivered_carrier_date IS NOT NULL
)
SELECT seller_late, count(*) AS orders, round(100.0 * avg(is_late::INT), 2) AS late_pct FROM d GROUP BY seller_late;

-- KPI-09 | REAL | src: 04-analysis/sql/04_review_by_lateness.sql (review score by lateness)
CREATE OR REPLACE VIEW kpi_09_review_by_lateness AS
WITH r AS (SELECT order_id, min(review_score) AS score FROM raw.order_reviews GROUP BY order_id),
d AS (
  SELECT r.score,
         date_diff('day', CAST(o.order_estimated_delivery_date AS DATE), CAST(o.order_delivered_customer_date AS DATE)) AS days_late
  FROM raw.orders o JOIN r USING (order_id)
  WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
)
SELECT CASE WHEN days_late > 0 THEN 'late' ELSE 'on time or early' END AS group_name,
       count(*) AS orders, round(avg(score), 2) AS avg_score, round(100.0 * avg((score <= 2)::INT), 2) AS pct_score_1_2
FROM d GROUP BY 1;

-- KPI-09 (window) | REAL | src: src/analysis/cost_of_problem.py (baseline_metrics.csv pct_review_1_2_window_all): latest review per order,
-- delivered orders purchased 2018-01..08. kpi_09_review_by_lateness above covers the whole period 2016-2018 with the lowest review per order.
CREATE OR REPLACE VIEW kpi_09b_low_review_window AS
WITH r AS (SELECT order_id, arg_max(review_score, review_answer_timestamp) AS score FROM raw.order_reviews GROUP BY 1)
SELECT CASE WHEN CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) THEN 'late' ELSE 'on time or early' END AS group_name,
       count(*) AS orders, round(100.0 * avg((r.score <= 2)::INT), 2) AS pct_score_1_2
FROM raw.orders o JOIN r USING (order_id)
WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_purchase_timestamp >= DATE '2018-01-01' AND o.order_purchase_timestamp < DATE '2018-09-01'
GROUP BY 1
UNION ALL
SELECT 'ALL', count(*), round(100.0 * avg((r.score <= 2)::INT), 2)
FROM raw.orders o JOIN r USING (order_id)
WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_purchase_timestamp >= DATE '2018-01-01' AND o.order_purchase_timestamp < DATE '2018-09-01';

-- KPI-10 | REAL | src: 04-analysis/sql/06_freight_ratio_by_region.sql (freight as % of item value, proxy for GMV)
CREATE OR REPLACE VIEW kpi_10_freight_pct_by_region AS
SELECT r.region, count(*) AS items, round(100.0 * sum(oi.freight_value) / sum(oi.price), 2) AS freight_pct_of_price
FROM raw.order_items oi JOIN raw.orders o USING (order_id) JOIN raw.customers c USING (customer_id)
JOIN kpi_dim_state_region r ON r.state = c.customer_state
WHERE o.order_status = 'delivered' GROUP BY r.region
UNION ALL
SELECT 'ALL', count(*), round(100.0 * sum(oi.freight_value) / sum(oi.price), 2)
FROM raw.order_items oi JOIN raw.orders o USING (order_id) WHERE o.order_status = 'delivered';

-- KPI-11 | SIMULATED | src: 04-analysis/sql/08_carrier_performance.sql (carrier scorecard by destination region, n >= 300)
CREATE OR REPLACE VIEW kpi_11_carrier_scorecard AS
WITH fa AS (
  SELECT shipment_id, count(*) FILTER (WHERE event_type = 'DELIVERY_ATTEMPT_FAILED') AS failed
  FROM syn.shipment_event GROUP BY shipment_id
), s AS (
  SELECT sh.carrier_id, ca.carrier_name, r.region, sh.is_late, (fa.failed = 0) AS first_attempt_ok
  FROM syn.shipment sh JOIN syn.carrier ca USING (carrier_id)
  JOIN raw.customers c ON c.customer_id = sh.customer_id
  JOIN kpi_dim_state_region r ON r.state = c.customer_state JOIN fa USING (shipment_id)
  WHERE sh.status = 'DELIVERED'
)
SELECT carrier_id, carrier_name, region, count(*) AS delivered,
       round(100.0 * avg(is_late::INT), 2) AS late_pct, round(100.0 - 100.0 * avg(is_late::INT), 2) AS otd_pct,
       round(100.0 * avg(first_attempt_ok::INT), 2) AS first_attempt_pct
FROM s GROUP BY carrier_id, carrier_name, region HAVING count(*) >= 300;

-- KPI-12 | REAL | src: 04-analysis/sql/05_promise_buffer.sql (order-to-delivery lead time vs the promise, by region)
-- p90_actual_d and p90_promised_d are both measured from purchase; p90_pickup_to_delivery_d is the carrier leg only.
CREATE OR REPLACE VIEW kpi_12_transit_p90_by_region AS
SELECT r.region, count(*) AS orders,
       round(quantile_cont(date_diff('minute', o.order_purchase_timestamp, o.order_delivered_customer_date) / 1440.0, 0.9), 2) AS p90_actual_d,
       round(quantile_cont(date_diff('minute', o.order_purchase_timestamp, o.order_estimated_delivery_date) / 1440.0, 0.9), 2) AS p90_promised_d,
       round(quantile_cont(date_diff('minute', o.order_delivered_carrier_date, o.order_delivered_customer_date) / 1440.0, 0.9)
             FILTER (WHERE o.order_delivered_carrier_date IS NOT NULL), 2) AS p90_pickup_to_delivery_d,
       round(100.0 * avg((CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE))::INT), 2) AS late_pct
FROM raw.orders o JOIN raw.customers c USING (customer_id) JOIN kpi_dim_state_region r ON r.state = c.customer_state
WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL GROUP BY r.region;

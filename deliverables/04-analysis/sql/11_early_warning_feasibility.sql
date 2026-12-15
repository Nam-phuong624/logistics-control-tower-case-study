-- AQ-10 (bổ sung, kiểm RC-02 / G-03) | Cờ rủi ro SLA tại thời điểm carrier pickup chỉ dùng thông tin biết lúc đó:
-- còn lại bao nhiêu ngày tới ngày hứa so với p-th transit lịch sử của bang khách, và seller bàn giao muộn.
-- Nguồn: REAL (raw.*). In-sample: ngưỡng transit tính trên chính tập đánh giá nên recall/precision là cận trên lạc quan.
-- Mục đích: kiểm xem mục tiêu G-03 (recall ≥ 80%, precision ≥ 40%) có khả thi chỉ với tín hiệu tại pickup hay không.
WITH base AS (
  SELECT o.order_id, c.customer_state,
         CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) AS is_late,
         date_diff('day', CAST(o.order_delivered_carrier_date AS DATE), CAST(o.order_estimated_delivery_date AS DATE)) AS days_left_at_pickup,
         date_diff('minute', o.order_delivered_carrier_date, o.order_delivered_customer_date) / 1440.0 AS transit_d,
         (o.order_delivered_carrier_date > it.limit_ts) AS seller_late
  FROM raw.orders o JOIN raw.customers c USING (customer_id)
  JOIN (SELECT order_id, max(shipping_limit_date) AS limit_ts FROM raw.order_items GROUP BY order_id) it USING (order_id)
  WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
    AND o.order_delivered_carrier_date IS NOT NULL
    AND o.order_purchase_timestamp >= DATE '2018-01-01' AND o.order_purchase_timestamp < DATE '2018-09-01'
), thr AS (
  SELECT customer_state,
         quantile_cont(transit_d, 0.50) AS p50, quantile_cont(transit_d, 0.75) AS p75, quantile_cont(transit_d, 0.90) AS p90
  FROM base GROUP BY customer_state
), f AS (
  SELECT b.*, (b.days_left_at_pickup < t.p50) AS flag_p50, (b.days_left_at_pickup < t.p75) AS flag_p75,
         (b.days_left_at_pickup < t.p90) AS flag_p90
  FROM base b JOIN thr t USING (customer_state)
), rules AS (
  SELECT 'R1 seller_late' AS rule, seller_late AS flag, is_late FROM f
  UNION ALL SELECT 'R2 days_left < state p50 transit', flag_p50, is_late FROM f
  UNION ALL SELECT 'R3 days_left < state p75 transit', flag_p75, is_late FROM f
  UNION ALL SELECT 'R4 days_left < state p90 transit', flag_p90, is_late FROM f
  UNION ALL SELECT 'R5 seller_late OR days_left < p50', seller_late OR flag_p50, is_late FROM f
  UNION ALL SELECT 'R6 seller_late OR days_left < p75', seller_late OR flag_p75, is_late FROM f
)
SELECT rule, count(*) AS orders,
       sum(is_late::INT) AS late_orders,
       sum(flag::INT) AS flagged,
       sum((flag AND is_late)::INT) AS true_positive,
       round(100.0 * sum((flag AND is_late)::INT) / nullif(sum(is_late::INT), 0), 2) AS recall_pct,
       round(100.0 * sum((flag AND is_late)::INT) / nullif(sum(flag::INT), 0), 2) AS precision_pct,
       round(100.0 * sum(flag::INT) / count(*), 2) AS flagged_pct,
       round(100.0 * sum(is_late::INT) / count(*), 2) AS base_late_pct
FROM rules GROUP BY rule ORDER BY rule;

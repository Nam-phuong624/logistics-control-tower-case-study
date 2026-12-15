-- AQ-05 | Ngày hứa giao có "đệm" bao nhiêu so với thực tế, theo vùng (kiểm DS-1: trung vị có che đuôi không).
-- late_pct_d006 theo định nghĩa ngày D-006 (dùng cho KPI); pct_after_promise_timestamp_strict theo timestamp, nghiêm ngặt hơn (chỉ để đối chiếu).
-- Nguồn: REAL. Đơn delivered; macro-region theo bang khách. Đệm = ngày hứa − ngày giao (ngày).
-- Kiểm chứng: F-13, PP-07, RC-06.
WITH d AS (
  SELECT CASE WHEN c.customer_state IN ('MA','PI','CE','RN','PB','PE','AL','SE','BA') THEN 'Northeast'
              WHEN c.customer_state IN ('AC','AM','AP','PA','RO','RR','TO') THEN 'North'
              WHEN c.customer_state IN ('SP','RJ','MG','ES') THEN 'Southeast'
              WHEN c.customer_state IN ('PR','SC','RS') THEN 'South'
              ELSE 'Central-West' END AS region,
         date_diff('minute', o.order_purchase_timestamp, o.order_delivered_customer_date) / 1440.0 AS actual_d,
         date_diff('minute', o.order_purchase_timestamp, o.order_estimated_delivery_date) / 1440.0 AS promised_d,
         CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) AS is_late
  FROM raw.orders o JOIN raw.customers c USING (customer_id)
  WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
)
SELECT region, count(*) AS orders,
       round(median(promised_d), 2) AS median_promised_d,
       round(median(actual_d), 2) AS median_actual_d,
       round(quantile_cont(actual_d, 0.9), 2) AS p90_actual_d,
       round(median(promised_d - actual_d), 2) AS median_buffer_d,
       round(100.0 * avg((promised_d - actual_d >= 7)::INT), 2) AS pct_delivered_7d_before_promise,
       round(100.0 * avg(is_late::INT), 2) AS late_pct_d006,
       round(100.0 * avg((actual_d > promised_d)::INT), 2) AS pct_after_promise_timestamp_strict
FROM d GROUP BY region
UNION ALL
SELECT 'ALL', count(*), round(median(promised_d), 2), round(median(actual_d), 2),
       round(quantile_cont(actual_d, 0.9), 2), round(median(promised_d - actual_d), 2),
       round(100.0 * avg((promised_d - actual_d >= 7)::INT), 2), round(100.0 * avg(is_late::INT), 2), round(100.0 * avg((actual_d > promised_d)::INT), 2)
FROM d
ORDER BY region;

-- AQ-02 (mở rộng, kiểm F-16) | Tỷ lệ trễ theo thời điểm seller bàn giao, có phân tầng theo vùng khách để kiểm soát nhiễu.
-- Nguồn: REAL. seller_late = ngày bàn giao cho carrier > shipping_limit_date (mức đơn: bất kỳ mặt hàng nào).
-- Kiểm chứng: F-16, PP-06, RC-03. DS-3: phân tầng theo vùng để kiểm "seller là nguyên nhân chính".
WITH it AS (
  SELECT order_id, max(shipping_limit_date) AS limit_ts FROM raw.order_items GROUP BY order_id
), d AS (
  SELECT CASE WHEN c.customer_state IN ('MA','PI','CE','RN','PB','PE','AL','SE','BA') THEN 'Northeast'
              WHEN c.customer_state IN ('AC','AM','AP','PA','RO','RR','TO') THEN 'North'
              WHEN c.customer_state IN ('SP','RJ','MG','ES') THEN 'Southeast'
              WHEN c.customer_state IN ('PR','SC','RS') THEN 'South'
              ELSE 'Central-West' END AS region,
         o.order_delivered_carrier_date > it.limit_ts AS seller_late,
         CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) AS is_late
  FROM raw.orders o JOIN raw.customers c USING (customer_id) JOIN it USING (order_id)
  WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
    AND o.order_delivered_carrier_date IS NOT NULL
), g AS (
  SELECT region, seller_late, count(*) AS orders, round(100.0 * avg(is_late::INT), 2) AS late_pct FROM d GROUP BY region, seller_late
  UNION ALL
  SELECT 'ALL', seller_late, count(*), round(100.0 * avg(is_late::INT), 2) FROM d GROUP BY seller_late
)
SELECT region, seller_late, orders, late_pct,
       round(late_pct / max(CASE WHEN NOT seller_late THEN late_pct END) OVER (PARTITION BY region), 2) AS ratio_vs_on_time_handover
FROM g ORDER BY 1, 2;

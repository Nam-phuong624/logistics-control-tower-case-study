-- AQ-03 (mở rộng) | Số lượng tuyệt đối đơn trễ theo vùng và bang, và tỷ trọng trong tổng đơn trễ: tỷ lệ cao ≠ khối lượng lớn.
-- Nguồn: REAL (Olist), cửa sổ 2018-01..08 (D-013). Mọi bang đều được tính (không lọc ngưỡng).
-- Kiểm chứng: F-03, PP-05 và mục tiêu G-02 (Northeast): xem RJ có đóng góp lớn hơn Northeast không.
WITH d AS (
  SELECT c.customer_state AS state,
         CASE WHEN c.customer_state IN ('MA','PI','CE','RN','PB','PE','AL','SE','BA') THEN 'Northeast'
              WHEN c.customer_state IN ('AC','AM','AP','PA','RO','RR','TO') THEN 'North'
              WHEN c.customer_state IN ('SP','RJ','MG','ES') THEN 'Southeast'
              WHEN c.customer_state IN ('PR','SC','RS') THEN 'South'
              ELSE 'Central-West' END AS region,
         CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) AS is_late
  FROM raw.orders o JOIN raw.customers c USING (customer_id)
  WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
    AND o.order_purchase_timestamp >= DATE '2018-01-01' AND o.order_purchase_timestamp < DATE '2018-09-01'
), g AS (
  SELECT 'region' AS level, region AS key, count(*) AS delivered_orders, sum(is_late::INT) AS late_orders FROM d GROUP BY region
  UNION ALL
  SELECT 'state', state, count(*), sum(is_late::INT) FROM d GROUP BY state
), t AS (SELECT count(*) AS n, sum(is_late::INT) AS late FROM d)
SELECT g.level, g.key, g.delivered_orders, g.late_orders,
       round(100.0 * g.late_orders / g.delivered_orders, 2) AS late_pct,
       round(100.0 * g.delivered_orders / t.n, 2) AS pct_of_orders,
       round(100.0 * g.late_orders / t.late, 2) AS pct_of_late_orders
FROM g, t ORDER BY g.level, g.late_orders DESC;

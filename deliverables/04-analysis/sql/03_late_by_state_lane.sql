-- AQ-03 | Tỷ lệ trễ theo bang khách và theo lane seller_state → customer_state.
-- Nguồn: REAL. Cửa sổ 2018-01..08 (D-013). Lane chỉ tính đơn có đúng 1 seller; lane ≥ 150 đơn.
-- Kiểm chứng: F-03, PP-05, RC-05.
WITH one AS (
  SELECT order_id, min(seller_id) AS seller_id FROM raw.order_items GROUP BY order_id HAVING count(DISTINCT seller_id) = 1
), d AS (
  SELECT o.order_id, c.customer_state, s.seller_state,
         CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) AS is_late
  FROM raw.orders o JOIN raw.customers c USING (customer_id)
  JOIN one USING (order_id) JOIN raw.sellers s USING (seller_id)
  WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
    AND o.order_purchase_timestamp >= DATE '2018-01-01' AND o.order_purchase_timestamp < DATE '2018-09-01'
), lanes AS (
  SELECT 'lane' AS level, seller_state || '→' || customer_state AS key, count(*) AS delivered_orders,
         sum(is_late::INT) AS late_orders, round(100.0 * avg(is_late::INT), 2) AS late_pct
  FROM d GROUP BY 1, 2 HAVING count(*) >= 150
), states AS (
  SELECT 'customer_state' AS level, customer_state AS key, count(*), sum(is_late::INT),
         round(100.0 * avg(is_late::INT), 2)
  FROM d GROUP BY 1, 2 HAVING count(*) >= 150
)
SELECT * FROM lanes UNION ALL SELECT * FROM states ORDER BY level, late_pct DESC;

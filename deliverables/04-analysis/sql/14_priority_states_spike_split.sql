-- AQ-03 (mở rộng, trả lời câu hỏi treo ở INT-02) | RJ, ES và Northeast cao là do tháng spike hay thường trực?
-- Nguồn: REAL, cửa sổ 2018-01..08 (D-013), mọi đơn delivered. Spike month = tháng có tỷ lệ trễ toàn quốc > 8.0% (D-011).
-- Trễ theo D-006. Kiểm chứng: F-02, F-03, PP-04, PP-05; quyết định phạm vi lane (D-038).
WITH d AS (
  SELECT strftime(o.order_purchase_timestamp, '%Y-%m') AS month, c.customer_state AS state,
         CASE WHEN c.customer_state IN ('MA','PI','CE','RN','PB','PE','AL','SE','BA') THEN 'Northeast'
              WHEN c.customer_state IN ('AC','AM','AP','PA','RO','RR','TO') THEN 'North'
              WHEN c.customer_state IN ('SP','RJ','MG','ES') THEN 'Southeast'
              WHEN c.customer_state IN ('PR','SC','RS') THEN 'South'
              ELSE 'Central-West' END AS region,
         CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) AS is_late
  FROM raw.orders o JOIN raw.customers c USING (customer_id)
  WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
    AND o.order_purchase_timestamp >= DATE '2018-01-01' AND o.order_purchase_timestamp < DATE '2018-09-01'
), m AS (
  SELECT month, 100.0 * avg(is_late::INT) > 8.0 AS spike FROM d GROUP BY month
), grp AS (
  SELECT 'RJ' AS grp, d.* FROM d WHERE state = 'RJ'
  UNION ALL SELECT 'ES', d.* FROM d WHERE state = 'ES'
  UNION ALL SELECT 'SP', d.* FROM d WHERE state = 'SP'
  UNION ALL SELECT 'Southeast excl. RJ', d.* FROM d WHERE region = 'Southeast' AND state <> 'RJ'
  UNION ALL SELECT 'Northeast', d.* FROM d WHERE region = 'Northeast'
  UNION ALL SELECT 'North', d.* FROM d WHERE region = 'North'
  UNION ALL SELECT 'ALL', d.* FROM d
), j AS (SELECT grp.*, m.spike FROM grp JOIN m USING (month))
SELECT grp AS group_name, CASE WHEN spike THEN 'spike months' ELSE 'non-spike months' END AS month_type,
       count(*) AS delivered_orders, sum(is_late::INT) AS late_orders,
       round(100.0 * avg(is_late::INT), 2) AS late_pct,
       round(100.0 * sum(is_late::INT) / sum(sum(is_late::INT)) OVER (PARTITION BY grp), 2) AS pct_of_group_late_orders
FROM j GROUP BY grp, spike ORDER BY grp, spike;

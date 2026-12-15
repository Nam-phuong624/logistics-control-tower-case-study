-- AQ-01 | Tỷ lệ giao đúng hạn (OTD) và tỷ lệ trễ theo tháng mua; đánh dấu spike month (> 8.0%, D-011).
-- Nguồn: REAL (raw.orders). Trễ = CAST(delivered AS DATE) > CAST(estimated AS DATE) (D-006), đơn delivered.
-- Kiểm chứng: F-02, PP-04.
WITH d AS (
  SELECT strftime(order_purchase_timestamp, '%Y-%m') AS month,
         CAST(order_delivered_customer_date AS DATE) > CAST(order_estimated_delivery_date AS DATE) AS is_late
  FROM raw.orders
  WHERE order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL
    AND order_purchase_timestamp >= DATE '2017-01-01' AND order_purchase_timestamp < DATE '2018-09-01'
)
SELECT month,
       count(*) AS delivered_orders,
       sum(is_late::INT) AS late_orders,
       round(100.0 * sum(is_late::INT) / count(*), 2) AS late_pct,
       round(100.0 - 100.0 * sum(is_late::INT) / count(*), 2) AS otd_pct,
       (100.0 * sum(is_late::INT) / count(*)) > 8.0 AS spike_month
FROM d GROUP BY month ORDER BY month;

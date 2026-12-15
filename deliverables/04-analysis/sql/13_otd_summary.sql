-- AQ-01 (tổng hợp) | OTD và tỷ lệ trễ gộp: cửa sổ 2018-01..08 (D-013), spike vs không spike (D-011), và toàn kỳ 2017-01..2018-08.
-- Nguồn: REAL (raw.orders). Spike month = tháng có tỷ lệ trễ > 8.0%. Trễ theo D-006.
-- Kiểm chứng: F-02, PP-04; baseline cho G-01.
WITH d AS (
  SELECT strftime(order_purchase_timestamp, '%Y-%m') AS month,
         CAST(order_delivered_customer_date AS DATE) > CAST(order_estimated_delivery_date AS DATE) AS is_late
  FROM raw.orders
  WHERE order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL
    AND order_purchase_timestamp >= DATE '2017-01-01' AND order_purchase_timestamp < DATE '2018-09-01'
), m AS (
  SELECT month, count(*) AS n, sum(is_late::INT) AS late, 100.0 * sum(is_late::INT) / count(*) AS pct FROM d GROUP BY month
), t AS (
  SELECT month, n, late, pct > 8.0 AS spike FROM m
)
SELECT 'window 2018-01..08' AS scope, sum(n) AS delivered_orders, sum(late) AS late_orders,
       round(100.0 * sum(late) / sum(n), 2) AS late_pct, round(100.0 - 100.0 * sum(late) / sum(n), 2) AS otd_pct
FROM t WHERE month >= '2018-01'
UNION ALL
SELECT 'window spike months', sum(n), sum(late), round(100.0 * sum(late) / sum(n), 2), round(100.0 - 100.0 * sum(late) / sum(n), 2)
FROM t WHERE month >= '2018-01' AND spike
UNION ALL
SELECT 'window non-spike months', sum(n), sum(late), round(100.0 * sum(late) / sum(n), 2), round(100.0 - 100.0 * sum(late) / sum(n), 2)
FROM t WHERE month >= '2018-01' AND NOT spike
UNION ALL
SELECT 'all 2017-01..2018-08', sum(n), sum(late), round(100.0 * sum(late) / sum(n), 2), round(100.0 - 100.0 * sum(late) / sum(n), 2) FROM t
UNION ALL
SELECT 'all non-spike months', sum(n), sum(late), round(100.0 * sum(late) / sum(n), 2), round(100.0 - 100.0 * sum(late) / sum(n), 2)
FROM t WHERE NOT spike;

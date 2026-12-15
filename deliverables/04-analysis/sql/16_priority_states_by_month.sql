-- AQ-03 (mở rộng) | Tỷ lệ trễ theo tháng của RJ, Northeast và SP (đối chiếu), cửa sổ 2018-01..08, mọi đơn delivered, D-006.
-- Nguồn: REAL. Dùng để thấy RJ chỉ đột biến ở hai tháng spike.
WITH d AS (
  SELECT strftime(o.order_purchase_timestamp, '%Y-%m') AS month, c.customer_state AS state,
         CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) AS is_late
  FROM raw.orders o JOIN raw.customers c USING (customer_id)
  WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
    AND o.order_purchase_timestamp >= DATE '2018-01-01' AND o.order_purchase_timestamp < DATE '2018-09-01'
), g AS (
  SELECT month, CASE WHEN state = 'RJ' THEN 'RJ' WHEN state = 'SP' THEN 'SP'
                     WHEN state IN ('MA','PI','CE','RN','PB','PE','AL','SE','BA') THEN 'Northeast' END AS grp, is_late FROM d
)
SELECT month, grp AS group_name, count(*) AS delivered_orders, sum(is_late::INT) AS late_orders,
       round(100.0 * avg(is_late::INT), 2) AS late_pct
FROM g WHERE grp IS NOT NULL GROUP BY month, grp ORDER BY grp, month;

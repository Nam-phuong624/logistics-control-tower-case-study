-- AQ-06 | Freight chiếm bao nhiêu % giá trị hàng theo vùng.
-- Nguồn: REAL (raw.order_items + raw.customers). Tính theo tổng freight / tổng giá hàng của mỗi vùng.
-- Kiểm chứng: F-03, PP-05 (khoảng cách và chi phí vùng xa).
WITH i AS (
  SELECT c.customer_state,
         CASE WHEN c.customer_state IN ('MA','PI','CE','RN','PB','PE','AL','SE','BA') THEN 'Northeast'
              WHEN c.customer_state IN ('AC','AM','AP','PA','RO','RR','TO') THEN 'North'
              WHEN c.customer_state IN ('SP','RJ','MG','ES') THEN 'Southeast'
              WHEN c.customer_state IN ('PR','SC','RS') THEN 'South'
              ELSE 'Central-West' END AS region,
         oi.price, oi.freight_value
  FROM raw.order_items oi JOIN raw.orders o USING (order_id) JOIN raw.customers c USING (customer_id)
  WHERE o.order_status = 'delivered'
)
SELECT region, count(*) AS items,
       round(avg(freight_value), 2) AS avg_freight_brl,
       round(100.0 * sum(freight_value) / sum(price), 2) AS freight_pct_of_price
FROM i GROUP BY region
UNION ALL
SELECT 'ALL', count(*), round(avg(freight_value), 2), round(100.0 * sum(freight_value) / sum(price), 2) FROM i
ORDER BY freight_pct_of_price DESC;

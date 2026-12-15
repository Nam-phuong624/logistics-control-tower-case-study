-- DS-3 (INT-08) | Kiểm soát theo loại hàng: tỷ lệ trễ theo thời điểm seller bàn giao, trong 6 category nhiều đơn nhất.
-- Nguồn: REAL. Chỉ đơn có đúng 1 category (để gán category rõ ràng). seller_late như 07. Trễ theo D-006.
-- Kiểm chứng: F-16, PP-06, RC-03.
WITH it AS (
  SELECT oi.order_id, max(oi.shipping_limit_date) AS limit_ts,
         count(DISTINCT coalesce(t.product_category_name_english, p.product_category_name)) AS n_cat,
         min(coalesce(t.product_category_name_english, p.product_category_name)) AS category
  FROM raw.order_items oi JOIN raw.products p USING (product_id)
  LEFT JOIN raw.product_category_name_translation t USING (product_category_name)
  GROUP BY oi.order_id
), d AS (
  SELECT it.category, o.order_delivered_carrier_date > it.limit_ts AS seller_late,
         CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE) AS is_late
  FROM raw.orders o JOIN it USING (order_id)
  WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
    AND o.order_delivered_carrier_date IS NOT NULL AND it.n_cat = 1 AND it.category IS NOT NULL
), top AS (SELECT category FROM d GROUP BY category ORDER BY count(*) DESC LIMIT 6), g AS (
  SELECT category, seller_late, count(*) AS orders, round(100.0 * avg(is_late::INT), 2) AS late_pct
  FROM d WHERE category IN (SELECT category FROM top) GROUP BY category, seller_late
)
SELECT category, seller_late, orders, late_pct,
       round(late_pct / max(CASE WHEN NOT seller_late THEN late_pct END) OVER (PARTITION BY category), 2) AS ratio_vs_on_time_handover
FROM g ORDER BY category, seller_late;

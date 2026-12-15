-- AQ-04 | Trễ hạn ảnh hưởng điểm review thế nào, theo mức trễ (số ngày).
-- Nguồn: REAL. Mỗi đơn lấy điểm review thấp nhất nếu có nhiều review.
-- Kiểm chứng: PP-10, F-07.
WITH r AS (
  SELECT order_id, min(review_score) AS score FROM raw.order_reviews GROUP BY order_id
), d AS (
  SELECT o.order_id, r.score,
         date_diff('day', CAST(o.order_estimated_delivery_date AS DATE), CAST(o.order_delivered_customer_date AS DATE)) AS days_late
  FROM raw.orders o JOIN r USING (order_id)
  WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
)
SELECT CASE WHEN days_late <= 0 THEN '0 on time or early'
            WHEN days_late <= 3 THEN '1 late 1-3 days'
            WHEN days_late <= 7 THEN '2 late 4-7 days'
            WHEN days_late <= 14 THEN '3 late 8-14 days'
            ELSE '4 late 15+ days' END AS bucket,
       count(*) AS orders,
       round(avg(score), 2) AS avg_score,
       round(100.0 * avg((score <= 2)::INT), 2) AS pct_score_1_2,
       round(100.0 * avg((score = 5)::INT), 2) AS pct_score_5
FROM d GROUP BY 1 ORDER BY 1;

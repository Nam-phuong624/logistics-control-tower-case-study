-- AQ-02 | Thời gian dồn ở chặng nào: approval, seller→pickup, pickup→delivered; so đơn trễ với đơn đúng hạn.
-- Nguồn: REAL (raw.orders). Đơn delivered có đủ 4 mốc thời gian, đã loại pickup trước approved.
-- Kiểm chứng: PP-06, PP-12, RC-03.
WITH o AS (
  SELECT order_id,
         CAST(order_delivered_customer_date AS DATE) > CAST(order_estimated_delivery_date AS DATE) AS is_late,
         date_diff('minute', order_purchase_timestamp, order_approved_at) / 1440.0 AS approve_d,
         date_diff('minute', order_approved_at, order_delivered_carrier_date) / 1440.0 AS handover_d,
         date_diff('minute', order_delivered_carrier_date, order_delivered_customer_date) / 1440.0 AS transit_d
  FROM raw.orders
  WHERE order_status = 'delivered' AND order_approved_at IS NOT NULL
    AND order_delivered_carrier_date IS NOT NULL AND order_delivered_customer_date IS NOT NULL
    AND order_delivered_carrier_date >= order_approved_at
), legs AS (
  SELECT is_late, 'purchase→approved' AS leg, approve_d AS d FROM o
  UNION ALL SELECT is_late, 'approved→carrier pickup', handover_d FROM o
  UNION ALL SELECT is_late, 'pickup→customer', transit_d FROM o
)
, agg AS (
  SELECT leg, CASE WHEN is_late THEN 'late' ELSE 'on_time' END AS group_name,
         count(*) AS n, round(median(d), 2) AS median_days, round(quantile_cont(d, 0.9), 2) AS p90_days, avg(d) AS mean_raw
  FROM legs GROUP BY leg, is_late
  UNION ALL
  SELECT leg, 'all', count(*), round(median(d), 2), round(quantile_cont(d, 0.9), 2), avg(d) FROM legs GROUP BY leg
)
-- Lưu ý: đơn trễ theo định nghĩa có transit dài hơn, nên so sánh late vs on_time một phần là tautology;
-- cột pct_of_total_mean_lead_time cho biết tỷ trọng từng chặng trong tổng thời gian trung bình của mỗi nhóm.
-- n = 95,105 đơn (đã loại pickup trước approved), khác 96,470 đơn ở các file khác.
SELECT leg, group_name, n, median_days, p90_days, round(mean_raw, 2) AS mean_days,
       round(100.0 * mean_raw / sum(mean_raw) OVER (PARTITION BY group_name), 2) AS pct_of_total_mean_lead_time
FROM agg ORDER BY leg, group_name;

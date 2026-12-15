-- AQ-08 | Loại exception, thời gian phát hiện → xử lý, tỷ lệ phát hiện sau 24 giờ.
-- Nguồn: SIMULATED (syn.delivery_exception). Trễ phát hiện được sinh từ lognormal (D-025): chỉ minh họa, không phải đo thực.
-- Kiểm chứng: F-04, PP-01.
SELECT exception_type, count(*) AS exceptions,
       round(median(detection_lag_hours), 2) AS median_detection_lag_h,
       round(quantile_cont(detection_lag_hours, 0.9), 2) AS p90_detection_lag_h,
       round(100.0 * avg((detection_lag_hours > 24)::INT), 2) AS pct_detected_after_24h,
       round(median(date_diff('minute', detected_at, resolved_at) / 60.0), 2) AS median_detect_to_resolve_h
FROM syn.delivery_exception
GROUP BY exception_type
UNION ALL
SELECT 'ALL_EXCL_LOST', count(*), round(median(detection_lag_hours), 2),
       round(quantile_cont(detection_lag_hours, 0.9), 2), round(100.0 * avg((detection_lag_hours > 24)::INT), 2),
       round(median(date_diff('minute', detected_at, resolved_at) / 60.0), 2)
FROM syn.delivery_exception WHERE exception_type <> 'LOST'
ORDER BY exceptions DESC;

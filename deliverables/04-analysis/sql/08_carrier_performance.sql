-- AQ-07 | Hiệu suất carrier: OTD và first-attempt success, tổng thể và trong cùng vùng khách (so sánh công bằng).
-- Nguồn: SIMULATED (syn.*). Pattern carrier là thiết kế của SDS-001 (D-016, D-026), không phải kết luận về carrier thật.
-- Kiểm chứng: F-09, PP-08 (chỉ nhất quán thiết kế, nhãn Y-synth).
WITH fa AS (
  SELECT shipment_id, count(*) FILTER (WHERE event_type = 'DELIVERY_ATTEMPT_FAILED') AS failed
  FROM syn.shipment_event GROUP BY shipment_id
), s AS (
  SELECT sh.carrier_id, ca.carrier_name, c.customer_state,
         CASE WHEN c.customer_state IN ('MA','PI','CE','RN','PB','PE','AL','SE','BA') THEN 'Northeast'
              WHEN c.customer_state IN ('AC','AM','AP','PA','RO','RR','TO') THEN 'North'
              WHEN c.customer_state IN ('SP','RJ','MG','ES') THEN 'Southeast'
              WHEN c.customer_state IN ('PR','SC','RS') THEN 'South'
              ELSE 'Central-West' END AS region,
         sh.is_late, (fa.failed = 0) AS first_attempt_ok
  FROM syn.shipment sh JOIN syn.carrier ca USING (carrier_id)
  JOIN raw.customers c ON c.customer_id = sh.customer_id JOIN fa USING (shipment_id)
  WHERE sh.status = 'DELIVERED'
)
SELECT carrier_id, carrier_name, 'ALL' AS region, count(*) AS delivered,
       round(100.0 * avg(is_late::INT), 2) AS late_pct,
       round(100.0 - 100.0 * avg(is_late::INT), 2) AS otd_pct,
       round(100.0 * avg(first_attempt_ok::INT), 2) AS first_attempt_success_pct
FROM s GROUP BY carrier_id, carrier_name
UNION ALL
SELECT 'ALL', 'All carriers', 'ALL', count(*), round(100.0 * avg(is_late::INT), 2),
       round(100.0 - 100.0 * avg(is_late::INT), 2), round(100.0 * avg(first_attempt_ok::INT), 2)
FROM s
UNION ALL
SELECT carrier_id, carrier_name, region, count(*), round(100.0 * avg(is_late::INT), 2),
       round(100.0 - 100.0 * avg(is_late::INT), 2), round(100.0 * avg(first_attempt_ok::INT), 2)
FROM s GROUP BY carrier_id, carrier_name, region HAVING count(*) >= 300
ORDER BY region, carrier_id;

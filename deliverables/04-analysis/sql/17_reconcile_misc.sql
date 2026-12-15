-- Đối soát các con số dùng trong report nhưng không thuộc AQ nào: chất lượng dấu thời gian, tỷ lệ trễ day-level toàn bộ,
-- và đối soát WISMO giữa signals (5.89) và AQ-09 (5.47). Nguồn: REAL (raw.*) và SIMULATED (syn.*) như ghi ở cột source.
SELECT 'REAL' AS source, 'pct_pickup_before_approved (delivered orders)' AS metric,
       round(100.0 * avg((order_delivered_carrier_date < order_approved_at)::INT), 2) AS value
FROM raw.orders WHERE order_status = 'delivered' AND order_approved_at IS NOT NULL AND order_delivered_carrier_date IS NOT NULL
UNION ALL
SELECT 'REAL', 'late_pct_day_level_all_delivered_orders (D-006)',
       round(100.0 * avg((CAST(order_delivered_customer_date AS DATE) > CAST(order_estimated_delivery_date AS DATE))::INT), 2)
FROM raw.orders WHERE order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL
UNION ALL
SELECT 'REAL', 'delivered_orders_with_carrier_and_customer_dates',
       count(*) FROM raw.orders WHERE order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL AND order_delivered_carrier_date IS NOT NULL
UNION ALL SELECT 'SIMULATED', 'wismo_tickets_total', count(*) FROM syn.support_ticket WHERE ticket_type = 'WISMO'
UNION ALL SELECT 'SIMULATED', 'distinct_orders_in_syn_shipment', count(DISTINCT order_id) FROM syn.shipment
UNION ALL SELECT 'SIMULATED', 'wismo_per_100_orders_all_statuses (signals 5.89)',
       round(100.0 * (SELECT count(*) FROM syn.support_ticket WHERE ticket_type = 'WISMO') / (SELECT count(DISTINCT order_id) FROM syn.shipment), 2)
UNION ALL SELECT 'SIMULATED', 'wismo_tickets_on_orders_without_delivered_shipment',
       count(*) FROM syn.support_ticket t WHERE ticket_type = 'WISMO' AND order_id IN (SELECT order_id FROM syn.shipment WHERE status <> 'DELIVERED')
UNION ALL SELECT 'SIMULATED', 'wismo_tickets_unresolved', count(*) FROM syn.support_ticket WHERE ticket_type = 'WISMO' AND resolved_at IS NULL;

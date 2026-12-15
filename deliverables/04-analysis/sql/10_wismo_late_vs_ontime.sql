-- AQ-09 | Ticket WISMO và tổng ticket trên 100 đơn: đơn trễ so với đúng hạn.
-- Nguồn: SIMULATED (syn.support_ticket, syn.shipment). Tỷ lệ ticket theo lateness là tham số thiết kế (D-009), không đo thực.
-- Kiểm chứng: F-05, PP-02. Baseline G-04 là 5.86 (D-009/D-035); 5.89 là đầu ra generator.
WITH orders AS (
  SELECT order_id, bool_or(is_late) AS is_late FROM syn.shipment WHERE status = 'DELIVERED' GROUP BY order_id
), t AS (
  SELECT order_id, count(*) FILTER (WHERE ticket_type = 'WISMO') AS wismo, count(*) AS tickets
  FROM syn.support_ticket GROUP BY order_id
)
SELECT CASE WHEN o.is_late THEN 'late' ELSE 'on_time' END AS group_name,
       count(*) AS orders,
       round(100.0 * sum(coalesce(t.wismo, 0)) / count(*), 2) AS wismo_per_100_orders,
       round(100.0 * sum(coalesce(t.tickets, 0)) / count(*), 2) AS tickets_per_100_orders
FROM orders o LEFT JOIN t USING (order_id) GROUP BY o.is_late
UNION ALL
SELECT 'ALL', count(*), round(100.0 * sum(coalesce(t.wismo, 0)) / count(*), 2),
       round(100.0 * sum(coalesce(t.tickets, 0)) / count(*), 2)
FROM orders o LEFT JOIN t USING (order_id)
ORDER BY group_name;

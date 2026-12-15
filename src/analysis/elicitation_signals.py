#!/usr/bin/env python3
"""Data signals used to ground the SIMULATED interviews (T05). Reads raw + syn (read-only) and writes
deliverables/02-stakeholders/signals/*.csv. Interview figures must come from these files (or from earlier T01/T02 outputs)."""
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "deliverables" / "02-stakeholders" / "signals"
OUT.mkdir(parents=True, exist_ok=True)
con = duckdb.connect(str(ROOT / "data" / "warehouse.duckdb"), read_only=True)
q = lambda sql: con.execute(sql).df()  # noqa: E731
LATE_RAW = "CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE)"

q("""SELECT h.hub_code, count(*) FILTER (WHERE true) AS shipments_origin,
     round(100.0*count(*)/sum(count(*)) OVER (),2) AS pct_of_shipments
     FROM syn.shipment s JOIN syn.hub h ON h.hub_id = s.origin_hub_id GROUP BY 1 ORDER BY 2 DESC""").to_csv(OUT / "origin_hub_share.csv", index=False)
q("""SELECT h.hub_code, count(*) AS shipments_dest, round(100.0*count(*)/sum(count(*)) OVER (),2) AS pct_of_shipments
     FROM syn.shipment s JOIN syn.hub h ON h.hub_id = s.dest_hub_id GROUP BY 1 ORDER BY 2 DESC""").to_csv(OUT / "dest_hub_share.csv", index=False)
q("""SELECT round(100.0*avg(CASE WHEN origin_hub_id <> dest_hub_id THEN 1 ELSE 0 END),2) AS pct_cross_hub FROM syn.shipment""").to_csv(OUT / "cross_hub_share.csv", index=False)
q("""SELECT source, count(*) AS events, round(100.0*count(*)/sum(count(*)) OVER (),2) AS pct FROM syn.shipment_event GROUP BY 1 ORDER BY 2 DESC""").to_csv(OUT / "event_source_mix.csv", index=False)
q("""SELECT s.carrier_id, count(*) AS last_mile_events, round(100.0*avg(CASE WHEN e.source='MANUAL' THEN 1 ELSE 0 END),2) AS pct_manual
     FROM syn.shipment_event e JOIN syn.shipment s USING (shipment_id)
     WHERE e.event_type IN ('OUT_FOR_DELIVERY','DELIVERY_ATTEMPT_FAILED') GROUP BY 1 ORDER BY 1""").to_csv(OUT / "last_mile_manual_by_carrier.csv", index=False)
q("""SELECT s.carrier_id, c.carrier_name, count(*) AS delivered, round(100.0*avg(CASE WHEN s.is_late THEN 1 ELSE 0 END),2) AS late_pct
     FROM syn.shipment s JOIN syn.carrier c USING (carrier_id) WHERE s.status='DELIVERED' GROUP BY 1,2 ORDER BY 1""").to_csv(OUT / "late_pct_by_carrier_synthetic.csv", index=False)
q("""SELECT round(100.0*count(*) FILTER (WHERE ticket_type='WISMO')/ (SELECT count(DISTINCT order_id) FROM syn.shipment),2) AS wismo_per_100_orders,
     round(100.0*count(*)/ (SELECT count(DISTINCT order_id) FROM syn.shipment),2) AS all_tickets_per_100_orders FROM syn.support_ticket""").to_csv(OUT / "tickets_per_100_orders.csv", index=False)
q("""SELECT t.ticket_type, count(*) AS tickets, round(100.0*count(*)/sum(count(*)) OVER (),2) AS pct FROM syn.support_ticket t GROUP BY 1 ORDER BY 2 DESC""").to_csv(OUT / "ticket_mix.csv", index=False)
q("""SELECT x.exception_type, count(*) AS exceptions, round(100.0*count(*)/sum(count(*)) OVER (),2) AS pct,
     round(median(detection_lag_hours),2) AS median_detection_lag_h,
     round(100.0*count(*) FILTER (WHERE detection_lag_hours > 24)/count(*),2) AS pct_detected_after_24h
     FROM syn.delivery_exception x GROUP BY 1 ORDER BY 2 DESC""").to_csv(OUT / "exception_detection_lag.csv", index=False)
q("""SELECT round(100.0*count(*) FILTER (WHERE detection_lag_hours > 24)/count(*),2) AS pct_detected_after_24h,
     round(quantile_cont(detection_lag_hours,0.9),2) AS p90_detection_lag_h FROM syn.delivery_exception WHERE exception_type <> 'LOST'""").to_csv(OUT / "detection_lag_summary.csv", index=False)
# how much earlier than the promised date could a flag fire? share of late delivered shipments that already had an exception >= 24h before promised date
q("""WITH l AS (SELECT shipment_id, promised_at FROM syn.shipment WHERE status='DELIVERED' AND is_late)
     SELECT count(*) AS late_shipments,
            count(*) FILTER (WHERE EXISTS (SELECT 1 FROM syn.delivery_exception x WHERE x.shipment_id=l.shipment_id AND x.detected_at <= l.promised_at - INTERVAL 24 HOUR)) AS with_exception_detected_24h_before_promise,
            count(*) FILTER (WHERE EXISTS (SELECT 1 FROM syn.delivery_exception x WHERE x.shipment_id=l.shipment_id)) AS with_any_exception
     FROM l""").to_csv(OUT / "late_shipments_early_signal.csv", index=False)
q("""SELECT c.customer_state, count(*) AS delivered_orders, round(100.0*count(*) FILTER (WHERE """ + LATE_RAW + """)/count(*),2) AS late_pct
     FROM raw.orders o JOIN raw.customers c USING (customer_id) WHERE o.order_status='delivered' AND o.order_delivered_customer_date IS NOT NULL
       AND o.order_purchase_timestamp >= '2018-01-01' AND o.order_purchase_timestamp < '2018-09-01'
     GROUP BY 1 HAVING count(*) >= 300 ORDER BY late_pct DESC""").to_csv(OUT / "late_pct_by_state_window.csv", index=False)
q("""SELECT round(100.0*count(*) FILTER (WHERE p.payment_type='boleto')/count(*),2) AS pct_boleto,
     round(100.0*count(*) FILTER (WHERE p.payment_type='credit_card')/count(*),2) AS pct_credit_card FROM raw.order_payments p""").to_csv(OUT / "payment_mix.csv", index=False)
q("""SELECT count(*) AS orders_with_multiple_sellers FROM (SELECT order_id FROM raw.order_items GROUP BY 1 HAVING count(DISTINCT seller_id)>1)""").to_csv(OUT / "multi_seller_orders.csv", index=False)
q("""SELECT round(100.0*count(*) FILTER (WHERE order_delivered_carrier_date > shipping_limit_date)/count(*),2) AS pct_items_handed_over_after_seller_deadline, count(*) AS items
     FROM raw.order_items i JOIN raw.orders o USING (order_id) WHERE o.order_delivered_carrier_date IS NOT NULL""").to_csv(OUT / "seller_handover_after_deadline.csv", index=False)
q("""WITH d AS (SELECT o.order_id, o.order_delivered_carrier_date > max(i.shipping_limit_date) AS seller_late, """ + LATE_RAW + """ AS late
     FROM raw.orders o JOIN raw.order_items i USING (order_id) WHERE o.order_status='delivered' AND o.order_delivered_customer_date IS NOT NULL
     GROUP BY o.order_id, o.order_delivered_carrier_date, o.order_delivered_customer_date, o.order_estimated_delivery_date)
     SELECT seller_late, count(*) AS orders, round(100.0*avg(CASE WHEN late THEN 1 ELSE 0 END),2) AS late_pct FROM d GROUP BY 1 ORDER BY 1""").to_csv(OUT / "late_pct_by_seller_handover.csv", index=False)
for f in sorted(OUT.glob("*.csv")):
    print(f.name); print(pd.read_csv(f).to_string(index=False)); print()

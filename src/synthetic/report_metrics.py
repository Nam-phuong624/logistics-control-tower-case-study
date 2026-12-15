#!/usr/bin/env python3
"""Numbers for deliverables/01-data/synthetic-validation-report.md (T04). Reads DuckDB `syn` and `raw`
(read-only) and writes deliverables/01-data/synthetic_outputs/validation_metrics.csv + breakdown CSVs."""
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "deliverables" / "01-data" / "synthetic_outputs"
con = duckdb.connect(str(ROOT / "data" / "warehouse.duckdb"), read_only=True)
OUT.mkdir(parents=True, exist_ok=True)
one = lambda sql: con.execute(sql).fetchone()[0]  # noqa: E731
m = []


def add(k, v, src=""):
    m.append((k, v, src))


add("shipments", one("SELECT count(*) FROM syn.shipment"))
for st, n in con.execute("SELECT status, count(*) FROM syn.shipment GROUP BY 1 ORDER BY 1").fetchall():
    add(f"status.{st}", n)
for f, n in con.execute("SELECT data_quality_flag, count(*) FROM syn.shipment GROUP BY 1 ORDER BY 1").fetchall():
    add(f"dq_flag.{f}", n)
add("late_pct_synthetic_delivered", round(one("SELECT 100.0*avg(CASE WHEN is_late THEN 1 ELSE 0 END) FROM syn.shipment WHERE status='DELIVERED'"), 2))
add("late_pct_public_orders_day_level", round(one("""SELECT 100.0*avg(CASE WHEN CAST(order_delivered_customer_date AS DATE) > CAST(order_estimated_delivery_date AS DATE) THEN 1 ELSE 0 END)
    FROM raw.orders WHERE order_status='delivered' AND order_delivered_customer_date IS NOT NULL"""), 2), "D-006; shipment scope differs slightly (per order x seller)")
rates = con.execute("""WITH o AS (SELECT order_id, min(delivered_at) d FROM syn.shipment WHERE status='DELIVERED' GROUP BY 1),
    rv AS (SELECT order_id, arg_max(review_score, review_answer_timestamp) sc FROM raw.order_reviews GROUP BY 1)
    SELECT (rv.sc<=2) low, avg(CASE WHEN r.order_id IS NULL THEN 0.0 ELSE 1.0 END) FROM o JOIN rv USING (order_id)
    LEFT JOIN syn.return_request r USING (order_id) GROUP BY 1""").df().set_index("low").iloc[:, 0]
add("return_rate_review_le2_pct", round(100 * rates[True], 2))
add("return_rate_review_gt2_pct", round(100 * rates[False], 2))
add("CT-06_return_rate_ratio", round(rates[True] / rates[False], 2))
c04 = con.execute("""SELECT s.is_late, avg(CASE WHEN s.carrier_id='C04' THEN 1.0 ELSE 0 END) r FROM syn.shipment s JOIN raw.customers c USING (customer_id)
    WHERE s.status='DELIVERED' AND c.customer_state IN ('AL','BA','CE','MA','PB','PE','PI','RN','SE','AC','AM','AP','PA','RO','RR','TO')
    GROUP BY 1""").df().set_index("is_late").r
add("CT-09_C04_share_late", round(c04[True], 4))
add("CT-09_C04_share_ontime", round(c04[False], 4))
add("CT-09_ratio", round(c04[True] / c04[False], 3), "target > 1.05")
add("detection_lag_median_h_all", round(one("SELECT median(detection_lag_hours) FROM syn.delivery_exception"), 2), "7,381 rows incl. LOST")
add("detection_lag_median_h_excl_lost", round(one("SELECT median(detection_lag_hours) FROM syn.delivery_exception WHERE exception_type <> 'LOST'"), 2), "CT-08 definition (D-028)")
add("failed_attempt_events", one("SELECT count(*) FROM syn.shipment_event WHERE event_type='DELIVERY_ATTEMPT_FAILED'"))
add("shipments_T_zero_pickup_eq_delivery", one("SELECT count(*) FROM syn.shipment WHERE status='DELIVERED' AND delivered_at = picked_up_at"), "tie allowed in VR-04")
add("exception_rate_late_pct", round(one("""SELECT 100.0*avg(CASE WHEN x.shipment_id IS NULL THEN 0 ELSE 1 END) FROM syn.shipment s
    LEFT JOIN (SELECT DISTINCT shipment_id FROM syn.delivery_exception) x USING (shipment_id) WHERE s.status='DELIVERED' AND s.is_late"""), 2))
add("exception_rate_ontime_pct", round(one("""SELECT 100.0*avg(CASE WHEN x.shipment_id IS NULL THEN 0 ELSE 1 END) FROM syn.shipment s
    LEFT JOIN (SELECT DISTINCT shipment_id FROM syn.delivery_exception) x USING (shipment_id) WHERE s.status='DELIVERED' AND NOT s.is_late"""), 2))
add("unmatched_cost_rows_without_freight", one("SELECT count(*) FROM syn.shipment_cost WHERE freight_charged_brl = 0"), "excluded from CT-01")
pd.DataFrame(m, columns=["metric", "value", "note"]).to_csv(OUT / "validation_metrics.csv", index=False)
con.execute("SELECT event_type, count(*) AS events FROM syn.shipment_event GROUP BY 1 ORDER BY 2 DESC").df().to_csv(OUT / "event_type_counts.csv", index=False)
con.execute("SELECT exception_type, count(*) AS exceptions, round(median(detection_lag_hours),2) AS median_detection_lag_h FROM syn.delivery_exception GROUP BY 1 ORDER BY 2 DESC").df().to_csv(OUT / "exception_type_counts.csv", index=False)
con.execute("SELECT ticket_type, count(*) AS tickets FROM syn.support_ticket GROUP BY 1 ORDER BY 2 DESC").df().to_csv(OUT / "ticket_type_counts.csv", index=False)
con.execute("SELECT carrier_id, count(*) AS shipments, round(100.0*count(*)/sum(count(*)) OVER (),2) AS share_pct FROM syn.shipment GROUP BY 1 ORDER BY 1").df().to_csv(OUT / "carrier_share.csv", index=False)
print(pd.read_csv(OUT / "validation_metrics.csv").to_string(index=False))

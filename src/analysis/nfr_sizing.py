"""T10: sizing inputs for NFR scalability and rule parameters (SIMULATED event layer, REAL order volume).
Writes deliverables/06-requirements/params/*.csv. Read-only on the warehouse."""
import duckdb, pandas as pd, pathlib
OUT = pathlib.Path("deliverables/06-requirements/params"); OUT.mkdir(parents=True, exist_ok=True)
c = duckdb.connect("data/warehouse.duckdb", read_only=True)

# 1) event volume: total, per shipment, busiest month and busiest day (SIMULATED layer)
ev = c.execute("""
WITH e AS (SELECT shipment_id, event_at, strftime(event_at,'%Y-%m') m, CAST(event_at AS DATE) d FROM syn.shipment_event),
mm AS (SELECT m, count(*) n FROM e GROUP BY 1),
dd AS (SELECT d, count(*) n FROM e GROUP BY 1)
SELECT (SELECT count(*) FROM e) AS events_total,
       (SELECT count(DISTINCT shipment_id) FROM e) AS shipments_with_events,
       (SELECT round(count(*)*1.0/count(DISTINCT shipment_id),2) FROM e) AS events_per_shipment,
       (SELECT max(n) FROM mm) AS busiest_month_events,
       (SELECT m FROM mm ORDER BY n DESC LIMIT 1) AS busiest_month,
       (SELECT max(n) FROM dd) AS busiest_day_events,
       (SELECT d FROM dd ORDER BY n DESC LIMIT 1) AS busiest_day
""").df()
ev.to_csv(OUT / "event_volume.csv", index=False)

# 2) busiest month by delivered orders (REAL) and busiest day by purchases (REAL)
ords = c.execute("""
WITH d AS (SELECT strftime(CAST(order_delivered_customer_date AS DATE),'%Y-%m') m, count(*) n
           FROM raw.orders WHERE order_status='delivered' AND order_delivered_customer_date IS NOT NULL GROUP BY 1),
p AS (SELECT CAST(order_purchase_timestamp AS DATE) d, count(*) n FROM raw.orders GROUP BY 1)
SELECT (SELECT m FROM d ORDER BY n DESC LIMIT 1) AS busiest_delivery_month,
       (SELECT max(n) FROM d) AS busiest_delivery_month_orders,
       (SELECT d FROM p ORDER BY n DESC LIMIT 1) AS busiest_purchase_day,
       (SELECT max(n) FROM p) AS busiest_purchase_day_orders
""").df()
ords.to_csv(OUT / "order_peaks.csv", index=False)

# 3) minimum gap between consecutive events inside a shipment while in transit (SIMULATED), to size the 'no scan' threshold
gap = c.execute("""
WITH s AS (SELECT shipment_id, event_type, event_at,
                  lag(event_at) OVER (PARTITION BY shipment_id ORDER BY sequence_no) prev
           FROM syn.shipment_event),
g AS (SELECT date_diff('minute', prev, event_at)/60.0 h FROM s WHERE prev IS NOT NULL AND event_type NOT IN ('DELIVERED','RETURNED_TO_SENDER','LOST'))
SELECT round(quantile_cont(h,0.5),2) AS median_gap_h, round(quantile_cont(h,0.9),2) AS p90_gap_h,
       round(quantile_cont(h,0.99),2) AS p99_gap_h, round(100.0*avg((h>24)::INT),2) AS pct_gap_over_24h,
       round(100.0*avg((h>48)::INT),2) AS pct_gap_over_48h, count(*) AS n_gaps
FROM g
""").df()
gap.to_csv(OUT / "inter_event_gap.csv", index=False)
print(ev.T, ords.T, gap.T, sep="\n")

# 4) no-scan threshold by stage: gap after each event type, until the next event (SIMULATED, D-025 interpolation)
st = c.execute("""
WITH s AS (SELECT shipment_id, event_type, event_at,
                  lead(event_at) OVER (PARTITION BY shipment_id ORDER BY sequence_no) nxt
           FROM syn.shipment_event)
SELECT event_type AS after_event, count(*) n,
       round(quantile_cont(date_diff('minute', event_at, nxt)/60.0,0.5),2) AS median_h,
       round(quantile_cont(date_diff('minute', event_at, nxt)/60.0,0.9),2) AS p90_h,
       round(quantile_cont(date_diff('minute', event_at, nxt)/60.0,0.95),2) AS p95_h,
       round(quantile_cont(date_diff('minute', event_at, nxt)/60.0,0.99),2) AS p99_h
FROM s WHERE nxt IS NOT NULL AND event_type NOT IN ('DELIVERED','RETURNED_TO_SENDER','LOST')
GROUP BY 1 ORDER BY 1
""").df()
st.to_csv(OUT / "gap_by_stage.csv", index=False)
print(st.to_string())

# 5) late rate by DELIVERY month (BRL-011 month-to-date alert uses the delivery-month cohort) vs purchase-month cohort (D-011 / G-01)
dm = c.execute("""
WITH o AS (
  SELECT strftime(CAST(order_delivered_customer_date AS DATE),'%Y-%m') AS delivery_month,
         strftime(CAST(order_purchase_timestamp AS DATE),'%Y-%m') AS purchase_month,
         (CAST(order_delivered_customer_date AS DATE) > CAST(order_estimated_delivery_date AS DATE))::INT AS late
  FROM raw.orders WHERE order_status='delivered' AND order_delivered_customer_date IS NOT NULL)
SELECT d.delivery_month AS month, d.n AS delivered_by_delivery_month, round(100.0*d.late/d.n,2) AS late_pct_delivery_cohort,
       p.n AS delivered_by_purchase_month, round(100.0*p.late/p.n,2) AS late_pct_purchase_cohort
FROM (SELECT delivery_month, count(*) n, sum(late) late FROM o GROUP BY 1) d
LEFT JOIN (SELECT purchase_month, count(*) n, sum(late) late FROM o GROUP BY 1) p ON p.purchase_month = d.delivery_month
WHERE d.delivery_month BETWEEN '2017-01' AND '2018-08' ORDER BY 1
""").df()
dm["spike_delivery_cohort"] = dm.late_pct_delivery_cohort > 8.0
dm["spike_purchase_cohort"] = dm.late_pct_purchase_cohort > 8.0
dm.to_csv(OUT / "late_by_delivery_vs_purchase_month.csv", index=False)
print(dm.to_string())

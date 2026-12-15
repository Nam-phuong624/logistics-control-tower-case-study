"""T06: metrics for the As-Is process (read-only on warehouse).
Real legs come from T01 (profile_outputs/delivered_lead_times.csv); stage times and
exception/ticket indicators are from the SIMULATED layer (syn.*).
Output: deliverables/03-as-is/metrics/*.csv
"""
from pathlib import Path
import duckdb, pandas as pd

OUT = Path("deliverables/03-as-is/metrics"); OUT.mkdir(parents=True, exist_ok=True)
con = duckdb.connect("data/warehouse.duckdb", read_only=True)

# 1) real legs (copy of T01 output, for one-stop reference)
real = pd.read_csv("deliverables/01-data/profile_outputs/delivered_lead_times.csv")
real.to_csv(OUT / "real_legs.csv", index=False)

# 2) simulated stage durations (hours), delivered shipments only, event pairs
q = """
WITH e AS (
  SELECT s.shipment_id,
    min(CASE WHEN event_type='PICKED_UP' THEN event_at END) pu,
    min(CASE WHEN event_type='HUB_IN' THEN event_at END) hin,
    min(CASE WHEN event_type='HUB_OUT' THEN event_at END) hout,
    min(CASE WHEN event_type='LINEHAUL_DEPART' THEN event_at END) lh,
    min(CASE WHEN event_type='ARRIVED_DEST_HUB' THEN event_at END) arr,
    min(CASE WHEN event_type='OUT_FOR_DELIVERY' THEN event_at END) ofd,
    min(CASE WHEN event_type='DELIVERED' THEN event_at END) dl
  FROM syn.shipment s JOIN syn.shipment_event ev USING (shipment_id)
  WHERE s.status='DELIVERED' GROUP BY 1)
SELECT * FROM e
"""
e = con.execute(q).df()
def h(a, b):
    return (e[b] - e[a]).dt.total_seconds() / 3600
legs = {
    "S1 pickup -> hub in": h("pu", "hin"),
    "S2 hub in -> hub out": h("hin", "hout"),
    "S3 hub out -> arrived dest hub (cross-hub only)": h("hout", "arr").where(e["arr"].notna()),
    "S4 arrived dest hub -> out for delivery": h("arr", "ofd").where(e["arr"].notna()),
    "S5 out for delivery -> delivered": h("ofd", "dl"),
    "S0 pickup -> delivered (total)": h("pu", "dl"),
}
rows = []
for k, v in legs.items():
    v = v.dropna()
    rows.append(dict(stage=k, n=len(v), median_h=round(v.median(), 2), p90_h=round(v.quantile(.9), 2)))
pd.DataFrame(rows).to_csv(OUT / "sim_stage_durations.csv", index=False)

# 3) failed attempts and exceptions per 100 shipments
r = con.execute("""
SELECT (SELECT count(*) FROM syn.shipment) shipments,
 (SELECT count(*) FROM syn.shipment_event WHERE event_type='DELIVERY_ATTEMPT_FAILED') failed_attempts,
 (SELECT count(DISTINCT shipment_id) FROM syn.delivery_exception) shipments_with_exception,
 (SELECT count(*) FROM syn.delivery_exception) exceptions
""").df().iloc[0]
pd.DataFrame([dict(
    shipments=int(r.shipments), failed_attempts=int(r.failed_attempts),
    shipments_with_exception=int(r.shipments_with_exception),
    pct_shipments_with_exception=round(100 * r.shipments_with_exception / r.shipments, 2),
    exceptions=int(r.exceptions))]).to_csv(OUT / "sim_exception_rate.csv", index=False)

# 4) exception resolution: type -> resolution mix and handling time (detected -> resolved)
con.execute("""
COPY (SELECT exception_type, count(*) exceptions,
  round(median(detection_lag_hours),2) median_detection_lag_h,
  round(median(date_diff('minute', detected_at, resolved_at)/60.0),2) median_resolution_h,
  round(100.0*sum(CASE WHEN resolution='NONE' THEN 1 ELSE 0 END)/count(*),2) pct_no_action
  FROM syn.delivery_exception GROUP BY 1 ORDER BY 2 DESC) TO 'deliverables/03-as-is/metrics/sim_exception_handling.csv' (HEADER)
""")

# 5) tickets: channel mix and handling time (created -> resolved)
con.execute("""
COPY (SELECT channel, count(*) tickets,
  round(100.0*count(*)/sum(count(*)) OVER (),2) pct,
  round(median(date_diff('minute', created_at, resolved_at)/60.0),2) median_handling_h
  FROM syn.support_ticket GROUP BY 1 ORDER BY 2 DESC) TO 'deliverables/03-as-is/metrics/sim_ticket_channels.csv' (HEADER)
""")
con.execute("""
COPY (SELECT ticket_type, count(*) tickets,
  round(median(date_diff('minute', created_at, resolved_at)/60.0),2) median_handling_h,
  round(quantile_cont(date_diff('minute', created_at, resolved_at)/60.0, 0.9),2) p90_handling_h
  FROM syn.support_ticket WHERE resolved_at IS NOT NULL GROUP BY 1 ORDER BY 2 DESC) TO 'deliverables/03-as-is/metrics/sim_ticket_handling.csv' (HEADER)
""")

# 6) real: share of handover (approved -> pickup) in total lead time, and DQ pickup-before-approved
con.execute("""
COPY (SELECT count(*) delivered_orders,
  round(100.0*avg(CASE WHEN date_diff('minute', order_approved_at, order_delivered_carrier_date) < 0 THEN 1 ELSE 0 END),2) pct_pickup_before_approved
  FROM raw.orders WHERE order_status='delivered' AND order_approved_at IS NOT NULL AND order_delivered_carrier_date IS NOT NULL
) TO 'deliverables/03-as-is/metrics/real_pickup_before_approved.csv' (HEADER)
""")
for f in sorted(OUT.glob("*.csv")):
    print("wrote", f)

# 7) last-mile KPIs (SIMULATED): first-attempt failure, attempts distribution, return-to-sender
con2 = duckdb.connect("data/warehouse.duckdb", read_only=True)
con2.execute("""
COPY (
WITH f AS (SELECT shipment_id, count(*) FILTER (WHERE event_type='DELIVERY_ATTEMPT_FAILED') AS failed,
                  count(*) FILTER (WHERE event_type='RETURNED_TO_SENDER') AS rts
           FROM syn.shipment_event GROUP BY shipment_id),
s AS (SELECT sh.shipment_id, sh.status FROM syn.shipment sh WHERE sh.status IN ('DELIVERED','RETURNED'))
SELECT count(*) AS shipments_delivered_or_returned,
  sum((coalesce(f.failed,0) > 0)::INT) AS shipments_with_failed_attempt,
  round(100.0*sum((coalesce(f.failed,0) > 0)::INT)/count(*),2) AS pct_failed_first_attempt,
  round(100.0*sum((coalesce(f.failed,0) = 0)::INT)/count(*),2) AS first_attempt_success_pct,
  max(coalesce(f.failed,0)) AS max_failed_attempts,
  sum((coalesce(f.failed,0) >= 2)::INT) AS shipments_2plus_failed,
  sum((s.status='RETURNED')::INT) AS returned_to_sender
FROM s LEFT JOIN f USING (shipment_id)
) TO 'deliverables/03-as-is/metrics/sim_last_mile.csv' (HEADER)
""")
print("wrote sim_last_mile.csv")

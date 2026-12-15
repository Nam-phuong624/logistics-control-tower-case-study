"""T16: data evidence for CR-001 (customer self-service rescheduling after a failed first delivery attempt).
All figures are from the SIMULATED synthetic layer (syn.*, D-035) joined to real customer states (raw.customers); they show design
consistency, not measured carrier behaviour. Writes deliverables/11-change/cr001_evidence.csv (metric, group, value, basis).
    python src/change/cr001_evidence.py
"""
import csv
import os
from pathlib import Path

import duckdb

ROOT = Path(os.environ.get("BA_ROOT", Path(__file__).resolve().parents[2]))
OUT = Path(os.environ.get("CR_OUT", ROOT / "deliverables" / "11-change"))
REG = """CASE WHEN c.customer_state IN ('MA','PI','CE','RN','PB','PE','AL','SE','BA') THEN 'Northeast'
 WHEN c.customer_state IN ('AC','AM','AP','PA','RO','RR','TO') THEN 'North'
 WHEN c.customer_state IN ('SP','RJ','MG','ES') THEN 'Southeast'
 WHEN c.customer_state IN ('PR','SC','RS') THEN 'South' ELSE 'Central-West' END"""


def main():
    con = duckdb.connect((ROOT / "data" / "warehouse.duckdb").as_posix(), read_only=True)
    rows = []
    base = f"""WITH f AS (SELECT shipment_id, count(*) FILTER (WHERE event_type='DELIVERY_ATTEMPT_FAILED') failed FROM syn.shipment_event GROUP BY 1),
      s AS (SELECT sh.shipment_id, sh.order_id, sh.status, sh.is_late, f.failed, {REG} AS region FROM syn.shipment sh JOIN f USING (shipment_id)
            JOIN raw.customers c ON c.customer_id = sh.customer_id WHERE sh.status IN ('DELIVERED','RETURNED'))"""
    for region, n, failed, pct in con.execute(base + """ SELECT region, count(*), count(*) FILTER (WHERE failed>0), round(100.0*count(*) FILTER (WHERE failed>0)/count(*),2)
          FROM s GROUP BY 1 UNION ALL SELECT 'ALL', count(*), count(*) FILTER (WHERE failed>0), round(100.0*count(*) FILTER (WHERE failed>0)/count(*),2) FROM s ORDER BY 1""").fetchall():
        rows.append(["pct_failed_first_attempt", region, pct, f"{failed} of {n} delivered or returned shipments"])
    r = con.execute(base + """, t AS (SELECT shipment_id, count(*) FILTER (WHERE ticket_type='WISMO') w FROM syn.support_ticket GROUP BY 1)
          SELECT (failed>0) g, count(*), sum(coalesce(t.w,0)), round(100.0*sum(coalesce(t.w,0))/count(*),2)
          FROM s LEFT JOIN t USING (shipment_id) GROUP BY 1 ORDER BY 1""").fetchall()
    for g, n, w, rate in r:
        rows.append(["wismo_tickets_per_100_shipments", "with failed attempt" if g else "no failed attempt", rate, f"{w} WISMO tickets on {n} shipments"])
    total = con.execute("SELECT count(*) FROM syn.support_ticket WHERE ticket_type='WISMO'").fetchone()[0]
    rows.append(["wismo_tickets_total_all_shipments", "all", total, "all WISMO tickets in syn.support_ticket (including lost and in-transit shipments)"])
    # WISMO per 100 shipments by region and by failed attempt, and by lateness x failed attempt (separates the failed attempt from delay)
    wt = ", t AS (SELECT shipment_id, count(*) FILTER (WHERE ticket_type='WISMO') w FROM syn.support_ticket GROUP BY 1)"
    for region, g, n, w, rate in con.execute(base + wt + """ SELECT region, (failed>0), count(*), sum(coalesce(t.w,0)), round(100.0*sum(coalesce(t.w,0))/count(*),2)
          FROM s LEFT JOIN t USING (shipment_id) GROUP BY 1,2 ORDER BY 1,2""").fetchall():
        rows.append(["wismo_per_100_shipments_by_region", f"{region}, " + ("with failed attempt" if g else "no failed attempt"), rate, f"{w} WISMO tickets on {n} shipments"])
    for late, g, n, w, rate in con.execute(base + wt + """ SELECT is_late, (failed>0), count(*), sum(coalesce(t.w,0)), round(100.0*sum(coalesce(t.w,0))/count(*),2)
          FROM s LEFT JOIN t USING (shipment_id) GROUP BY 1,2 ORDER BY 1,2""").fetchall():
        rows.append(["wismo_per_100_shipments_by_lateness", ("late" if late else "on time") + ", " + ("with failed attempt" if g else "no failed attempt"), rate, f"{w} WISMO tickets on {n} shipments"])
    n_f, = con.execute(base + " SELECT count(*) FROM s WHERE failed>0 AND is_late").fetchone()
    rows.append(["failed_attempt_shipments_also_late", "all", n_f, "failed-attempt shipments that are also late (is_late)"])
    gap = con.execute("""WITH a AS (SELECT shipment_id, min(event_at) FILTER (WHERE event_type='DELIVERY_ATTEMPT_FAILED') f, min(event_at) FILTER (WHERE event_type='DELIVERED') d
          FROM syn.shipment_event GROUP BY 1) SELECT round(median(date_diff('minute', f, d)/1440.0),2), round(quantile_cont(date_diff('minute', f, d)/1440.0,0.9),2), count(*)
          FROM a WHERE f IS NOT NULL AND d IS NOT NULL""").fetchone()
    rows.append(["days_from_first_failed_attempt_to_delivery_median", "all", gap[0], f"{gap[2]} shipments delivered after a failed attempt"])
    rows.append(["days_from_first_failed_attempt_to_delivery_p90", "all", gap[1], f"{gap[2]} shipments delivered after a failed attempt"])
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "cr001_evidence.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["metric", "group", "value", "basis"])
        w.writerows(rows)
    print(f"cr001 evidence rows: {len(rows)}")


if __name__ == "__main__":
    main()

"""T15: data-level verification of the business rules (BRL) that can be computed, as DuckDB queries and rule functions.

Each Data-Rule or Boundary test case that is Executed-Data runs here and writes one row to
deliverables/10-uat/results/rule_checks.csv: TC_ID, executed, passed, n_violations, sample_ids, observation.
passed = the rule produced the expected result of the test case. A violation (for example an event gap over the NO_SCAN
threshold with no exception) is a FINDING about the data or the spec, not a script error: the script always exits 0.
Warehouse is opened READ ONLY. Synthetic data (syn.*) is SIMULATED (D-025: stage gaps are interpolated, so they are not evidence).
    python src/uat/run_rule_checks.py
"""
import csv
import os
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import duckdb
import pandas as pd

ROOT = Path(os.environ.get("BA_ROOT", Path(__file__).resolve().parents[2]))
OUT = Path(os.environ.get("UAT_RESULTS", ROOT / "deliverables" / "10-uat" / "results"))
TZ = ZoneInfo("America/Sao_Paulo")
UTC = ZoneInfo("UTC")

# ---- rule implementations (the "expected behaviour" under test) --------------------------------------------------
NO_SCAN_N = {"PICKED_UP": 72, "HUB_IN": 60, "HUB_OUT": 168, "LINEHAUL_DEPART": 300, "ARRIVED_DEST_HUB": 204,
             "OUT_FOR_DELIVERY": 84, "DELIVERY_ATTEMPT_FAILED": 240}  # BRL-003, calendar hours
HOLIDAYS_2027 = {date(2027, 1, 1), date(2027, 2, 8), date(2027, 2, 9), date(2027, 3, 26), date(2027, 4, 21),
                 date(2027, 5, 1), date(2027, 5, 27), date(2027, 9, 7)}  # BRL-013 (first seven rows of the table)
DUE_H = {"P1": 4, "P2": 24, "P3": 48}  # BRL-006, working hours


def no_scan(last_event, gap_hours):
    """BRL-003 v1.1: a gap longer than N hours creates NO_SCAN; a gap exactly equal to N does not (DEF-002)."""
    return gap_hours > NO_SCAN_N[last_event]


def is_work_day(d):
    return d.weekday() != 6 and d not in HOLIDAYS_2027  # Mon to Sat, not a holiday


def add_working_hours(start, hours):
    """BRL-013: working hours Mon-Sat 08:00-20:00 local, national holidays skipped."""
    t, left = start, float(hours)
    while True:
        if not is_work_day(t.date()) or t.hour >= 20:
            t = datetime.combine(t.date() + timedelta(days=1), datetime.min.time()).replace(hour=8, tzinfo=t.tzinfo)
            continue
        if t.hour < 8:
            t = t.replace(hour=8, minute=0)
        room = (t.replace(hour=20, minute=0) - t).total_seconds() / 3600
        if left <= room:
            return t + timedelta(hours=left)
        left -= room
        t = datetime.combine(t.date() + timedelta(days=1), datetime.min.time()).replace(hour=8, tzinfo=t.tzinfo)


def priority(exc_type, shipment_late, shipment_at_risk=False):
    """BRL-005."""
    if exc_type == "LOST" or shipment_late:
        return "P1"
    if shipment_at_risk or exc_type in ("DAMAGED", "MISROUTED"):
        return "P2"
    return "P3"


def sla_status(delivered, today, promised, days_left, r_days, no_scan_open=False, overdue_exc=False, seller_late=False):
    """BRL-002 for a shipment: LATE, AT_RISK (with reason) or ON_TRACK. The seller late flag never causes AT_RISK."""
    if delivered:
        return ("LATE" if today > promised else "ON_TRACK"), None
    if today > promised:
        return "LATE", None
    if days_left < r_days:
        return "AT_RISK", "THRESHOLD"
    if no_scan_open or overdue_exc:
        return "AT_RISK", "OPEN_EXCEPTION"
    assert seller_late in (True, False)  # the seller late flag (BRL-010) is shown separately and never changes the status
    return "ON_TRACK", None


def month_alert(delivered_orders, late_pct):
    """BRL-011: alert only when the month has at least 300 delivered orders and the rate is over 8.0%; under 300 orders: small sample label."""
    return {"alert": delivered_orders >= 300 and late_pct > 8.0, "small_sample": delivered_orders < 300}


WORST = {"LATE": 2, "AT_RISK": 1, "ON_TRACK": 0}


def order_status(item_statuses):
    """BRL-017: the SLA status of an order is the worst status of its items (LATE > AT_RISK > ON_TRACK)."""
    return max(item_statuses, key=WORST.get)


OPERATOR_CAPACITY_PER_DAY = 100  # new exceptions per day the Operator team can absorb (SIMULATED assumption, D-056)


def send_time(local_dt):
    """BRL-009: send window 08:00 to 21:00 America/Sao_Paulo, otherwise 08:00 next window start."""
    t = local_dt
    if 8 <= t.hour < 21:
        return t
    day = t.date() if t.hour < 8 else t.date() + timedelta(days=1)
    return datetime.combine(day, datetime.min.time()).replace(hour=8, tzinfo=t.tzinfo)


def may_send(level, sent_levels):
    """BRL-009: at most 1 per level and 2 per shipment."""
    return sent_levels.count(level) < 1 and len(sent_levels) < 2


def notify(legal_ok, payload_keys):
    """BRL-019: without an approved legal basis the notification is BLOCKED; payload limited to four fields."""
    allowed = {"first_name", "order_id", "status", "new_date"}
    if not legal_ok:
        return "BLOCKED"
    return "SENT" if set(payload_keys) <= allowed else "REJECTED_PAYLOAD"


def local_date(utc_iso):
    return datetime.fromisoformat(utc_iso).replace(tzinfo=UTC).astimezone(TZ).date()


# ---- runner ------------------------------------------------------------------------------------------------------
RES = []


def rec(tc, passed, n_viol=0, sample="", obs=""):
    RES.append([tc, True, bool(passed), n_viol, sample, obs])


def vectors(tc, cases, obs=""):
    bad = [str(i + 1) for i, (got, exp) in enumerate(cases) if got != exp]
    rec(tc, not bad, len(bad), ";".join(bad), obs or f"{len(cases)} vectors, {len(cases) - len(bad)} matched")


def main():
    con = duckdb.connect((ROOT / "data" / "warehouse.duckdb").as_posix(), read_only=True)
    LATE = "CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE)"
    DELIV = "o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL"
    WIN = "o.order_purchase_timestamp >= DATE '2018-01-01' AND o.order_purchase_timestamp < DATE '2018-09-01'"

    # TC-001 BRL-001: recompute the window late rate independently with pandas (day-level compare)
    df = con.execute(f"SELECT o.order_delivered_customer_date d, o.order_estimated_delivery_date e FROM raw.orders o WHERE {DELIV} AND {WIN}").df()
    late = int((df.d.dt.date > df.e.dt.date).sum())
    rec("TC-001", (late, len(df), round(100 * late / len(df), 2)) == (4078, 52777, 7.73), 0, "", f"late {late} of {len(df)} = {100 * late / len(df):.2f}%")

    # TC-002 BRL-016: pickup before approval is excluded from numerator and denominator
    d2 = con.execute(f"""SELECT o.order_delivered_carrier_date < o.order_approved_at AS bad, ({LATE}) AS late
          FROM raw.orders o WHERE {DELIV} AND o.order_delivered_carrier_date IS NOT NULL AND o.order_approved_at IS NOT NULL""").df()
    n, bad = len(d2), int(d2.bad.sum())
    pct = round(100 * bad / n, 2)
    before = round(100 * d2.late.mean(), 2)
    keep = d2[~d2.bad]
    after = round(100 * keep.late.mean(), 2)  # independent pandas recomputation with flagged rows out of numerator and denominator
    sql_after = con.execute(f"""SELECT round(100.0 * avg(({LATE})::INT), 2) FROM raw.orders o WHERE {DELIV}
          AND o.order_delivered_carrier_date IS NOT NULL AND o.order_approved_at IS NOT NULL AND NOT (o.order_delivered_carrier_date < o.order_approved_at)""").fetchone()[0]
    rec("TC-002", pct == 1.40 and after == sql_after and len(keep) == n - bad, 0, "",
        f"flagged and excluded {bad} of {n} = {pct}% ; late rate {before}% before and {after}% after (pandas = SQL {sql_after}%); denominator {n} -> {len(keep)}")

    # TC-003 / TC-004 / TC-005 BRL-011
    pm = con.execute(f"""SELECT strftime(o.order_purchase_timestamp,'%Y-%m') m, count(*) n, avg(({LATE})::INT)*100 p FROM raw.orders o
        WHERE {DELIV} AND o.order_purchase_timestamp >= DATE '2017-01-01' AND o.order_purchase_timestamp < DATE '2018-09-01' GROUP BY 1 ORDER BY 1""").df()
    spikes = list(pm[pm.p > 8.0].m)
    rec("TC-003", spikes == ["2017-11", "2018-02", "2018-03"], 0, ";".join(spikes), f"months over 8.0%: {spikes}")
    dm = con.execute(f"""SELECT strftime(o.order_delivered_customer_date,'%Y-%m') m, count(*) n, avg(({LATE})::INT)*100 p FROM raw.orders o
        WHERE {DELIV} AND o.order_delivered_customer_date >= DATE '2017-01-01' AND o.order_delivered_customer_date < DATE '2018-09-01' GROUP BY 1 ORDER BY 1""").df()
    alert = list(dm[(dm.n >= 300) & (dm.p > 8.0)].m)
    rec("TC-004", alert == ["2017-12", "2018-01", "2018-03", "2018-04"], 0, ";".join(alert), f"alert months (delivery cohort, n>=300): {alert}")
    small = dm[(dm.n < 300) & (dm.p > 8.0)]
    small_all = dm[dm.n < 300]
    fixed = [(month_alert(250, 12.0), {"alert": False, "small_sample": True}), (month_alert(299, 20.0), {"alert": False, "small_sample": True}),
             (month_alert(300, 8.01), {"alert": True, "small_sample": False}), (month_alert(300, 8.0), {"alert": False, "small_sample": False}),
             (month_alert(1000, 9.0), {"alert": True, "small_sample": False})]
    bad_v = [str(i + 1) for i, (g_, e_) in enumerate(fixed) if g_ != e_]
    rec("TC-005", not bad_v, len(bad_v), ";".join(bad_v),
        f"5 fixed vectors (250 orders at 12% is a small sample and no alert; 300 orders at 8.01% alerts; exactly 8.0% does not); data: {len(small_all)} delivery months under 300 orders, {len(small)} of them over 8.0%")

    # TC-006 BRL-003 boundary
    cases = [(no_scan("PICKED_UP", 73), True), (no_scan("PICKED_UP", 71), False), (no_scan("HUB_IN", 61), True), (no_scan("HUB_IN", 59), False),
             (no_scan("HUB_OUT", 169), True), (no_scan("HUB_OUT", 167), False), (no_scan("LINEHAUL_DEPART", 301), True), (no_scan("LINEHAUL_DEPART", 299), False),
             (no_scan("PICKED_UP", 72), False), (no_scan("PICKED_UP", 72.01), True)]
    vectors("TC-006", cases, "10 vectors incl. exact N (72 h is not a breach) and just above N; exact-N behaviour was undefined before BRL-003 v1.1 (DEF-002)")

    # TC-007 BRL-003 expected NO_SCAN volume per day on the synthetic events vs an assumed Operator capacity
    ev = con.execute("SELECT shipment_id, sequence_no, event_type, event_at FROM syn.shipment_event ORDER BY shipment_id, sequence_no").df()
    ev["next_at"] = ev.groupby("shipment_id").event_at.shift(-1)
    ev["gap_h"] = (ev.next_at - ev.event_at).dt.total_seconds() / 3600
    g = ev[ev.gap_h.notna() & ev.event_type.isin(NO_SCAN_N)].copy()
    g["n"] = g.event_type.map(NO_SCAN_N)
    over = g[g.gap_h > g.n].copy()
    over["due_day"] = (over.event_at + pd.to_timedelta(over.n, unit="h")).dt.date  # day on which the exception would be created
    per_day = over.due_day.value_counts()
    n_days = (ev.event_at.max() - ev.event_at.min()).days
    p95_day = float(per_day.quantile(0.95))
    n_exc = con.execute("SELECT count(*) FROM syn.delivery_exception WHERE exception_type = 'NO_SCAN'").fetchone()[0]
    rec("TC-007", p95_day <= OPERATOR_CAPACITY_PER_DAY, int((per_day > OPERATOR_CAPACITY_PER_DAY).sum()), ";".join(str(x) for x in per_day.sort_values(ascending=False).index[:3]),
        f"{len(over)} of {len(g)} gaps ({100 * len(over) / len(g):.2f}%) exceed N in {over.shipment_id.nunique()} shipments; average {len(over) / n_days:.1f} new NO_SCAN per calendar day over {n_days} days, "
        f"95th percentile day {p95_day:.0f}, peak day {int(per_day.max())} vs assumed capacity {OPERATOR_CAPACITY_PER_DAY} per day (D-056); n_violations = days over capacity. "
        f"Structural: N is the p95 of interpolated gaps (D-025) so about 5% breach by design, and syn.delivery_exception has {n_exc} NO_SCAN rows (type absent, D-047); this is not evidence about real carriers")

    # TC-008 BRL-006 / BRL-013 due time
    z = lambda y, m, d, h: datetime(y, m, d, h, 0, tzinfo=TZ)
    vectors("TC-008", [(add_working_hours(z(2027, 3, 1, 10), 24), z(2027, 3, 3, 10)), (add_working_hours(z(2027, 3, 6, 18), 24), z(2027, 3, 9, 18)),
                       (add_working_hours(z(2027, 3, 25, 8), 48), z(2027, 3, 30, 20)), (add_working_hours(z(2027, 3, 7, 10), 4), z(2027, 3, 8, 12))],
            "Mon 10:00 +24h = Wed 10:00; Sat 18:00 +24h = Tue 18:00; Thu 08:00 +48h across Good Friday = Tue 20:00; Sunday 10:00 +4h starts Monday 08:00")

    # TC-009 escalation
    vectors("TC-009", [(add_working_hours(z(2027, 3, 1, 9), DUE_H["P1"]), z(2027, 3, 1, 13)), (add_working_hours(z(2027, 3, 1, 9), 2 * DUE_H["P1"]), z(2027, 3, 1, 17)),
                       (add_working_hours(z(2027, 3, 1, 18), DUE_H["P1"]), z(2027, 3, 2, 10)), (add_working_hours(z(2027, 3, 1, 18), 2 * DUE_H["P1"]), z(2027, 3, 2, 14))],
            "level 1 at 1x due and level 2 at 2x due, working hours only")

    # TC-010 BRL-005: fixed vectors, then an independent SQL CASE implementation compared with the Python function on every exception
    vec = [(priority("LOST", False), "P1"), (priority("DAMAGED", False), "P2"), (priority("WEATHER", True), "P1"), (priority("WEATHER", False), "P3"),
           (priority("MISROUTED", False), "P2"), (priority("WEATHER", False, shipment_at_risk=True), "P2"), (priority("DAMAGED", True), "P1")]
    ex = con.execute("""SELECT e.exception_id, e.exception_type, s.is_late,
          CASE WHEN e.exception_type = 'LOST' OR s.is_late THEN 'P1' WHEN e.exception_type IN ('DAMAGED','MISROUTED') THEN 'P2' ELSE 'P3' END AS sql_prio
          FROM syn.delivery_exception e JOIN syn.shipment s USING (shipment_id)""").df()
    ex["py_prio"] = [priority(t, bool(l)) for t, l in zip(ex.exception_type, ex.is_late)]
    mism = ex[ex.py_prio != ex.sql_prio]
    bad_v = [str(i + 1) for i, (g_, e_) in enumerate(vec) if g_ != e_]
    dist = ex.py_prio.value_counts().to_dict()
    p1 = dist.get("P1", 0)
    rec("TC-010", not bad_v and len(mism) == 0, len(bad_v) + len(mism), ";".join(mism.exception_id.head(5)),
        f"7 fixed vectors and SQL CASE vs Python on {len(ex)} exceptions: {len(mism)} mismatches. Queue load observation: P1 = {p1} of {len(ex)} ({100 * p1 / len(ex):.1f}%) with a 4 working-hour due time (BRL-006), P2 {dist.get('P2', 0)}, P3 {dist.get('P3', 0)}; P2 for AT_RISK shipments not computable (no snapshot in syn)")

    # TC-011 BRL-004
    fa = con.execute("SELECT shipment_id, count(*) c FROM syn.shipment_event WHERE event_type='DELIVERY_ATTEMPT_FAILED' GROUP BY 1").df()
    over2 = fa[fa.c > 2]
    rec("TC-011", len(over2) == 0, len(over2), ";".join(over2.shipment_id.head(5)), f"{len(fa)} shipments with failed attempts; max failed attempts {int(fa.c.max())}; {int((fa.c == 2).sum())} shipments reached 2")

    # TC-012 BRL-002 vectors (R = 18.95 days at PICKED_UP)
    R = 18.95
    d0 = date(2027, 3, 10)
    vectors("TC-012", [
        (sla_status(False, d0, date(2027, 3, 9), -1, R), ("LATE", None)),
        (sla_status(False, d0, date(2027, 3, 20), 10, R), ("AT_RISK", "THRESHOLD")),
        (sla_status(False, d0, date(2027, 4, 15), R, R), ("ON_TRACK", None)),
        (sla_status(False, d0, date(2027, 4, 30), 50, R, no_scan_open=True), ("AT_RISK", "OPEN_EXCEPTION")),
        (sla_status(False, d0, date(2027, 4, 30), 50, R, seller_late=True), ("ON_TRACK", None)),
        (sla_status(False, d0, date(2027, 3, 20), 10, R, seller_late=True), ("AT_RISK", "THRESHOLD")),
        (sla_status(False, d0, date(2027, 3, 20), 10, R, seller_late=False), ("AT_RISK", "THRESHOLD")),
        (sla_status(True, d0, date(2027, 3, 10), 0, R), ("ON_TRACK", None))],
        "boundary days_left = R is ON_TRACK (strict less-than); seller late flag alone stays ON_TRACK")

    # TC-013 recall / precision of R2 and R4 (independent pandas computation)
    b = con.execute(f"""SELECT c.customer_state st,
        {LATE} AS late,
        date_diff('day', CAST(o.order_delivered_carrier_date AS DATE), CAST(o.order_estimated_delivery_date AS DATE)) AS left_d,
        date_diff('minute', o.order_delivered_carrier_date, o.order_delivered_customer_date)/1440.0 AS transit
        FROM raw.orders o JOIN raw.customers c USING (customer_id)
        WHERE {DELIV} AND o.order_delivered_carrier_date IS NOT NULL AND {WIN}""").df()
    out = {}
    for name, qn in (("R2", 0.5), ("R4", 0.9)):
        thr = b.groupby("st").transit.quantile(qn).rename("thr")
        f = b.join(thr, on="st")
        flag = f.left_d < f.thr
        tp = int((flag & f.late).sum())
        out[name] = (round(100 * tp / int(f.late.sum()), 2), round(100 * tp / int(flag.sum()), 2))
    rec("TC-013", out == {"R2": (15.55, 32.82), "R4": (65.79, 14.32)}, 0, "",
        f"R2 recall/precision {out['R2']}, R4 {out['R4']}; targets 80/40 NOT met by either rule (G-03 feasibility risk); real data, in-sample, pickup-time proxy")

    # TC-014 BRL-010 seller late flag
    s = con.execute(f"""WITH it AS (SELECT order_id, max(shipping_limit_date) lim FROM raw.order_items GROUP BY 1)
        SELECT count(*), count(*) FILTER (WHERE o.order_delivered_carrier_date > it.lim),
        round(100.0*avg(({LATE})::INT) FILTER (WHERE o.order_delivered_carrier_date > it.lim),2),
        round(100.0*avg(({LATE})::INT) FILTER (WHERE NOT (o.order_delivered_carrier_date > it.lim)),2),
        count(*) FILTER (WHERE it.lim IS NULL)
        FROM raw.orders o LEFT JOIN it USING (order_id) WHERE {DELIV} AND o.order_delivered_carrier_date IS NOT NULL""").fetchone()
    n, fl, lr1, lr0, nolim = s
    rec("TC-014", (round(100 * fl / n, 2), lr1, lr0) == (9.03, 20.82, 5.38), nolim, "",
        f"flagged {fl} of {n} = {100 * fl / n:.2f}%; late {lr1}% vs {lr0}%; orders without a handover deadline: {nolim}")

    # TC-015 BRL-014 sample rule and spike split
    st = con.execute(f"""WITH m AS (SELECT strftime(order_purchase_timestamp,'%Y-%m') mo, avg(({LATE})::INT)*100 p FROM raw.orders o WHERE {DELIV} AND o.order_purchase_timestamp >= DATE '2017-01-01' AND o.order_purchase_timestamp < DATE '2018-09-01' GROUP BY 1),
        d AS (SELECT c.customer_state st, strftime(o.order_purchase_timestamp,'%Y-%m') mo, ({LATE})::INT l FROM raw.orders o JOIN raw.customers c USING (customer_id) WHERE {DELIV} AND {WIN})
        SELECT st, count(*) n, count(*) FILTER (WHERE m.p > 8) n_sp, count(*) FILTER (WHERE NOT m.p > 8) n_non FROM d JOIN m USING (mo) GROUP BY 1""").df()
    thin = st[st.n < 30]
    bad = st[st.n != st.n_sp + st.n_non]
    rec("TC-015", len(bad) == 0, len(bad), ";".join(thin.st), f"{len(st)} states; states under 30 orders (not enough sample): {list(thin.st)}; spike plus non-spike equals total in every state: {len(bad) == 0}")

    # TC-016 BRL-017: fixed vectors, then a data observation
    o = con.execute("SELECT order_id, count(*) k, bool_or(is_late) any_late, bool_and(is_late) all_late FROM syn.shipment WHERE status='DELIVERED' GROUP BY 1 HAVING count(*) > 1").df()
    mixed = o[o.any_late & ~o.all_late]
    vec = [(order_status(["LATE", "ON_TRACK"]), "LATE"), (order_status(["AT_RISK", "ON_TRACK"]), "AT_RISK"), (order_status(["ON_TRACK", "ON_TRACK"]), "ON_TRACK"),
           (order_status(["AT_RISK", "LATE", "ON_TRACK"]), "LATE")]
    bad_v = [str(i + 1) for i, (g_, e_) in enumerate(vec) if g_ != e_]
    rec("TC-016", not bad_v, len(bad_v), ";".join(bad_v),
        f"4 fixed vectors (2 items, one LATE and one ON_TRACK -> LATE). Data: {len(o)} orders with several delivered shipments, {len(mixed)} with mixed status, so the data does not exercise the rule")

    # TC-017 BRL-009
    t = lambda h, mi=0, d=1: datetime(2027, 3, d, h, mi, tzinfo=TZ)
    vectors("TC-017", [(send_time(t(22, 30)), t(8, 0, 2)), (send_time(t(21, 0)), t(8, 0, 2)), (send_time(t(20, 59)), t(20, 59)),
                       (send_time(t(7, 59)), t(8, 0)), (send_time(t(8, 0)), t(8, 0)), (may_send(1, [2]), True), (may_send(1, [1]), False),
                       (may_send(2, [1, 2]), False)], "window 08:00 to 21:00; 1 per level, 2 per shipment")

    # TC-018 BRL-019
    vectors("TC-018", [(notify(False, ["first_name", "order_id", "status", "new_date"]), "BLOCKED"),
                       (notify(True, ["first_name", "order_id", "status", "new_date"]), "SENT"),
                       (notify(True, ["first_name", "order_id", "status", "new_date", "phone"]), "REJECTED_PAYLOAD")],
            "no approval -> BLOCKED; four allowed fields only")

    # TC-019 BRL-001 / BRL-012 time zone
    vectors("TC-019", [(local_date("2018-03-01T02:30:00"), date(2018, 2, 28)), (local_date("2017-12-01T01:30:00"), date(2017, 11, 30)),
                       (local_date("2018-03-01T02:30:00") > date(2018, 2, 28), False), (datetime(2018, 3, 1, 2, 30).date() > date(2018, 2, 28), True)],
            "local date differs from the UTC date; the last vector shows the UTC date would wrongly give late")

    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "rule_checks.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["TC_ID", "executed", "passed", "n_violations", "sample_ids", "observation"])
        w.writerows(RES)
    fails = [r[0] for r in RES if not r[2]]
    print(f"rule checks executed: {len(RES)}, passed: {len(RES) - len(fails)}, failed (findings): {fails}")


if __name__ == "__main__":
    main()

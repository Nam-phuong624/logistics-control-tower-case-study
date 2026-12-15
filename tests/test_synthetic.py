"""Acceptance tests for the synthetic layer (T04). One test per validation rule VR-01..VR-19 of
deliverables/01-data/synthetic-data-spec.md. Runs against DuckDB schema `syn` (built by src/synthetic/generate.py)
and the public schema `raw`. The reproducibility test (VR-14) uses a small --limit run."""
import subprocess
import sys
from pathlib import Path

import duckdb
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "synthetic"))
import generate  # noqa: E402

DB = ROOT / "data" / "warehouse.duckdb"
SCOPE_SQL = """
    SELECT DISTINCT o.order_id, i.seller_id FROM raw.orders o JOIN raw.order_items i USING (order_id)
    WHERE o.order_delivered_carrier_date IS NOT NULL
      AND ((o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL)
           OR o.order_status IN ('shipped', 'canceled'))"""


@pytest.fixture(scope="session")
def con():
    c = duckdb.connect(str(DB), read_only=True)
    n = c.execute("SELECT count(*) FROM information_schema.tables WHERE table_schema='syn'").fetchone()[0]
    if n != 10:  # generate once if the layer is missing
        c.close()
        subprocess.run([sys.executable, str(ROOT / "src" / "synthetic" / "generate.py"), "--seed", "42"], check=True)
        c = duckdb.connect(str(DB), read_only=True)
    yield c
    c.close()


def q(con, sql):
    return con.execute(sql).fetchone()[0]


def test_vr01_shipment_key_unique_and_scope(con):
    dup = q(con, "SELECT count(*) - count(DISTINCT (order_id, seller_id)) FROM syn.shipment")
    expected = q(con, f"SELECT count(*) FROM ({SCOPE_SQL})")
    assert dup == 0
    assert q(con, "SELECT count(*) FROM syn.shipment") == expected


def test_vr02_foreign_keys(con):
    checks = {
        "shipment.order_id": "SELECT count(*) FROM syn.shipment s LEFT JOIN raw.orders o USING (order_id) WHERE o.order_id IS NULL",
        "shipment.seller_id": "SELECT count(*) FROM syn.shipment s LEFT JOIN raw.sellers o USING (seller_id) WHERE o.seller_id IS NULL",
        "shipment.customer_id": "SELECT count(*) FROM syn.shipment s LEFT JOIN raw.customers o USING (customer_id) WHERE o.customer_id IS NULL",
        "shipment.origin_hub": "SELECT count(*) FROM syn.shipment s LEFT JOIN syn.hub h ON h.hub_id=s.origin_hub_id WHERE h.hub_id IS NULL",
        "shipment.dest_hub": "SELECT count(*) FROM syn.shipment s LEFT JOIN syn.hub h ON h.hub_id=s.dest_hub_id WHERE h.hub_id IS NULL",
        "shipment.carrier": "SELECT count(*) FROM syn.shipment s LEFT JOIN syn.carrier c USING (carrier_id) WHERE c.carrier_id IS NULL",
        "event.shipment": "SELECT count(*) FROM syn.shipment_event e LEFT JOIN syn.shipment s USING (shipment_id) WHERE s.shipment_id IS NULL",
        "event.hub": "SELECT count(*) FROM syn.shipment_event e LEFT JOIN syn.hub h USING (hub_id) WHERE e.hub_id IS NOT NULL AND h.hub_id IS NULL",
        "exception.shipment": "SELECT count(*) FROM syn.delivery_exception e LEFT JOIN syn.shipment s USING (shipment_id) WHERE s.shipment_id IS NULL",
        "cost.shipment": "SELECT count(*) FROM syn.shipment_cost e LEFT JOIN syn.shipment s USING (shipment_id) WHERE s.shipment_id IS NULL",
        "ticket.order": "SELECT count(*) FROM syn.support_ticket t LEFT JOIN raw.orders o USING (order_id) WHERE o.order_id IS NULL",
        "ticket.shipment": "SELECT count(*) FROM syn.support_ticket t LEFT JOIN syn.shipment s USING (shipment_id) WHERE t.shipment_id IS NOT NULL AND s.shipment_id IS NULL",
        "return.order": "SELECT count(*) FROM syn.return_request t LEFT JOIN raw.orders o USING (order_id) WHERE o.order_id IS NULL",
        "lane_rate.carrier": "SELECT count(*) FROM syn.lane_rate l LEFT JOIN syn.carrier c USING (carrier_id) WHERE c.carrier_id IS NULL",
    }
    bad = {k: q(con, v) for k, v in checks.items() if q(con, v) != 0}
    assert not bad, bad
    assert q(con, "SELECT count(*) - count(DISTINCT shipment_id) FROM syn.shipment_cost") == 0
    assert q(con, "SELECT count(*) FROM syn.shipment") == q(con, "SELECT count(*) FROM syn.shipment_cost")


def test_vr03_public_anchor_timestamps(con):
    sql = """SELECT count(*) FROM syn.shipment s JOIN raw.orders o USING (order_id)
             WHERE s.purchase_at IS DISTINCT FROM o.order_purchase_timestamp
                OR s.picked_up_at IS DISTINCT FROM o.order_delivered_carrier_date
                OR s.promised_at IS DISTINCT FROM o.order_estimated_delivery_date
                OR s.delivered_at IS DISTINCT FROM o.order_delivered_customer_date"""
    assert q(con, sql) == 0


def test_vr04_vr05_events_inside_window_and_ordered(con):
    # PICKED_UP first and equal to picked_up_at; DELIVERED last and equal to delivered_at
    first_bad = q(con, """SELECT count(*) FROM syn.shipment_event e JOIN syn.shipment s USING (shipment_id)
        WHERE e.sequence_no = 1 AND (e.event_type <> 'PICKED_UP' OR e.event_at <> s.picked_up_at)""")
    assert first_bad == 0
    last_bad = q(con, """WITH l AS (SELECT shipment_id, arg_max(event_type, sequence_no) AS t, arg_max(event_at, sequence_no) AS at
                                    FROM syn.shipment_event GROUP BY 1)
        SELECT count(*) FROM l JOIN syn.shipment s USING (shipment_id)
        WHERE s.status = 'DELIVERED' AND (l.t <> 'DELIVERED' OR l.at <> s.delivered_at)""")
    assert last_bad == 0
    # window: skip DQ_TIMESTAMP_ORDER shipments (delivered before pickup, DQ-02)
    outside = q(con, """SELECT count(*) FROM syn.shipment_event e JOIN syn.shipment s USING (shipment_id)
        WHERE s.data_quality_flag <> 'DQ_TIMESTAMP_ORDER'
          AND (e.event_at < s.picked_up_at OR (s.status = 'DELIVERED' AND e.event_at > s.delivered_at)
               OR e.event_at > TIMESTAMP '2018-10-17 23:59:59')""")
    assert outside == 0
    unordered = q(con, """WITH x AS (SELECT s.data_quality_flag AS f, e.event_at,
              lag(e.event_at) OVER (PARTITION BY e.shipment_id ORDER BY e.sequence_no) AS prev,
              lag(e.event_type) OVER (PARTITION BY e.shipment_id ORDER BY e.sequence_no) AS prev_type, e.event_type AS et
              FROM syn.shipment_event e JOIN syn.shipment s USING (shipment_id))
        SELECT count(*) FROM x WHERE f <> 'DQ_TIMESTAMP_ORDER' AND prev IS NOT NULL
          AND (event_at < prev OR (event_at = prev AND NOT (prev_type = 'PICKED_UP' AND et = 'DELIVERED')))""")
    # strictly increasing; the only tie allowed is real data with delivered_at == picked_up_at (T = 0, both anchors are REAL)
    assert unordered == 0


ALLOWED = {
    "PICKED_UP": {"HUB_IN", "OUT_FOR_DELIVERY", "DELIVERED"},
    "HUB_IN": {"HUB_OUT", "RETURNED_TO_SENDER"},
    "HUB_OUT": {"LINEHAUL_DEPART", "OUT_FOR_DELIVERY", "LOST"},
    "LINEHAUL_DEPART": {"ARRIVED_DEST_HUB", "LOST"},
    "ARRIVED_DEST_HUB": {"OUT_FOR_DELIVERY"},
    "OUT_FOR_DELIVERY": {"DELIVERY_ATTEMPT_FAILED", "DELIVERED"},
    "DELIVERY_ATTEMPT_FAILED": {"OUT_FOR_DELIVERY"},
}


def test_vr06_event_state_machine(con):
    pairs = con.execute("""SELECT prev, event_type, count(*) AS n FROM (
        SELECT event_type, lag(event_type) OVER (PARTITION BY shipment_id ORDER BY sequence_no) AS prev
        FROM syn.shipment_event) WHERE prev IS NOT NULL GROUP BY 1, 2""").df()
    bad = [(r.prev, r.event_type) for r in pairs.itertuples() if r.event_type not in ALLOWED.get(r.prev, set())]
    assert not bad, bad
    # no linehaul / arrival events when origin hub == destination hub
    same = q(con, """SELECT count(*) FROM syn.shipment_event e JOIN syn.shipment s USING (shipment_id)
        WHERE s.origin_hub_id = s.dest_hub_id AND e.event_type IN ('LINEHAUL_DEPART', 'ARRIVED_DEST_HUB')""")
    assert same == 0
    # terminal events only for matching shipment status
    term = q(con, """SELECT count(*) FROM syn.shipment_event e JOIN syn.shipment s USING (shipment_id)
        WHERE (e.event_type = 'LOST' AND s.status <> 'LOST') OR (e.event_type = 'RETURNED_TO_SENDER' AND s.status <> 'RETURNED')
           OR (e.event_type = 'DELIVERED' AND s.status <> 'DELIVERED')""")
    assert term == 0


def test_vr07_exception_times_and_detection_lag(con):
    bad = q(con, """SELECT count(*) FROM syn.delivery_exception x JOIN syn.shipment s USING (shipment_id)
        WHERE NOT (x.occurred_at <= x.detected_at AND (x.resolved_at IS NULL OR x.detected_at <= x.resolved_at)
                   AND x.occurred_at >= s.picked_up_at
                   AND (s.delivered_at IS NULL OR (x.detected_at <= s.delivered_at AND (x.resolved_at IS NULL OR x.resolved_at <= s.delivered_at)))
                   AND x.detected_at <= TIMESTAMP '2018-10-17 23:59:59')""")
    assert bad == 0
    lag = q(con, "SELECT median(detection_lag_hours) FROM syn.delivery_exception WHERE exception_type <> 'LOST'")
    assert 12 <= lag <= 24, lag  # CT-08


def test_vr08_exception_rate_late_vs_ontime(con):
    r = con.execute("""SELECT s.is_late, avg(CASE WHEN x.shipment_id IS NULL THEN 0.0 ELSE 1.0 END) AS rate
        FROM syn.shipment s LEFT JOIN (SELECT DISTINCT shipment_id FROM syn.delivery_exception) x USING (shipment_id)
        WHERE s.status = 'DELIVERED' GROUP BY 1""").df().set_index("is_late").rate
    assert r[True] / r[False] >= 3.0  # CT-02


def test_vr09_wismo_rates(con):
    r = con.execute("""WITH o AS (SELECT order_id, bool_or(is_late) AS late FROM syn.shipment WHERE status = 'DELIVERED' GROUP BY 1)
        SELECT o.late, avg(CASE WHEN t.order_id IS NULL THEN 0.0 ELSE 1.0 END) AS rate
        FROM o LEFT JOIN (SELECT DISTINCT order_id FROM syn.support_ticket WHERE ticket_type = 'WISMO') t USING (order_id)
        GROUP BY 1""").df().set_index("late").rate
    assert abs(r[True] - 0.40) <= 0.03, r[True]   # CT-03
    assert abs(r[False] - 0.03) <= 0.01, r[False]  # CT-04
    assert r[True] > r[False]
    created_before = q(con, """SELECT count(*) FROM syn.support_ticket t JOIN syn.shipment s USING (shipment_id)
        WHERE t.created_at <= s.purchase_at""")
    assert created_before == 0


def test_vr10_returns_after_delivery_and_review_bias(con):
    bad = q(con, """SELECT count(*) FROM syn.return_request r JOIN syn.shipment s USING (order_id)
        WHERE s.status <> 'DELIVERED' OR r.requested_at <= s.delivered_at""")
    assert bad == 0
    rates = con.execute("""WITH o AS (SELECT order_id, min(delivered_at) AS d FROM syn.shipment WHERE status = 'DELIVERED' GROUP BY 1),
        rv AS (SELECT order_id, arg_max(review_score, review_answer_timestamp) AS sc FROM raw.order_reviews GROUP BY 1)
        SELECT (rv.sc <= 2) AS low, avg(CASE WHEN r.order_id IS NULL THEN 0.0 ELSE 1.0 END) AS rate
        FROM o JOIN rv USING (order_id) LEFT JOIN syn.return_request r USING (order_id) GROUP BY 1""").df().set_index("low").rate
    assert rates[True] / rates[False] >= 3.0  # CT-06
    refund = q(con, """SELECT count(*) FROM syn.return_request r
        JOIN (SELECT order_id, sum(price) AS p FROM raw.order_items GROUP BY 1) i USING (order_id) WHERE r.refund_amount_brl > i.p + 0.005""")
    assert refund == 0


def test_vr11_cost_consistency_and_calibration(con):
    bad = q(con, """SELECT count(*) FROM syn.shipment_cost
        WHERE abs(total_cost_brl - (linehaul_cost_brl + last_mile_cost_brl + failed_attempt_surcharge_brl)) > 0.011
           OR linehaul_cost_brl < 0 OR last_mile_cost_brl < 0 OR failed_attempt_surcharge_brl < 0""")
    assert bad == 0
    med = q(con, """SELECT median(c.total_cost_brl / c.freight_charged_brl) FROM syn.shipment_cost c JOIN syn.shipment s USING (shipment_id)
        WHERE s.status = 'DELIVERED' AND c.freight_charged_brl > 0""")
    assert 0.70 <= med <= 1.00, med  # CT-01
    fr = q(con, """SELECT count(*) FROM syn.shipment_cost c JOIN (SELECT order_id, seller_id, sum(freight_value) AS f FROM raw.order_items GROUP BY 1, 2) i
        ON true JOIN syn.shipment s ON s.shipment_id = c.shipment_id AND s.order_id = i.order_id AND s.seller_id = i.seller_id
        WHERE abs(c.freight_charged_brl - i.f) > 0.011""")
    assert fr == 0


def test_vr12_carrier_share_and_coverage(con):
    shares = con.execute("SELECT carrier_id, count(*) * 1.0 / sum(count(*)) OVER () AS s FROM syn.shipment GROUP BY 1").df()
    assert len(shares) == 5 and shares.s.min() >= 0.05  # CT-05
    cov = {c[0]: c[2] for c in generate.CARRIERS}
    rows = con.execute("SELECT DISTINCT s.carrier_id, c.customer_state FROM syn.shipment s JOIN raw.customers c USING (customer_id)").df()
    outside = [(r.carrier_id, r.customer_state) for r in rows.itertuples() if r.customer_state not in cov[r.carrier_id]]
    assert not outside, outside[:5]
    rate = con.execute("""SELECT s.is_late, avg(CASE WHEN s.carrier_id = 'C04' THEN 1.0 ELSE 0.0 END) AS r
        FROM syn.shipment s JOIN raw.customers c USING (customer_id)
        WHERE s.status = 'DELIVERED' AND c.customer_state IN ('AL','BA','CE','MA','PB','PE','PI','RN','SE','AC','AM','AP','PA','RO','RR','TO')
        GROUP BY 1""").df().set_index("is_late").r
    assert rate[True] / rate[False] > 1.05  # CT-09 (expected about 1.09, see SDS-001)


def test_vr13_hubs_on_real_zip(con):
    assert q(con, "SELECT count(*) FROM syn.hub") == 6
    missing = q(con, """SELECT count(*) FROM syn.hub h LEFT JOIN (SELECT DISTINCT geolocation_zip_code_prefix AS z FROM raw.geolocation) g
        ON g.z = h.zip_code_prefix WHERE g.z IS NULL""")
    assert missing == 0


def test_vr14_reproducible_with_seed(con):
    a = generate.generate(42, limit=400, con=con)
    b = generate.generate(42, limit=400, con=con)
    other = generate.generate(7, limit=400, con=con)
    for name in generate.TABLES:
        assert generate.table_hash(a[name]) == generate.table_hash(b[name]), name
    assert any(generate.table_hash(a[n]) != generate.table_hash(other[n]) for n in ("shipment", "shipment_event"))


def test_vr15_is_late_matches_public_definition(con):
    bad = q(con, """SELECT count(*) FROM syn.shipment s JOIN raw.orders o USING (order_id)
        WHERE s.status = 'DELIVERED'
          AND s.is_late <> (CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE))""")
    assert bad == 0
    syn_rate = q(con, "SELECT avg(CASE WHEN is_late THEN 1.0 ELSE 0 END) FROM syn.shipment WHERE status = 'DELIVERED'")
    assert 0.05 < syn_rate < 0.09  # same magnitude as the public 6.77% (shipments differ slightly in scope)


def test_vr16_raw_tables_untouched(con):
    expected = pd.read_csv(ROOT / "deliverables" / "01-data" / "profile_outputs" / "table_profile.csv").set_index("table").rows
    for t, n in expected.items():
        assert q(con, f"SELECT count(*) FROM raw.{t}") == n, t


def test_vr17_status_distribution(con):
    st = dict(con.execute("SELECT status, count(*) FROM syn.shipment GROUP BY 1").fetchall())
    assert set(st) <= {"DELIVERED", "IN_TRANSIT", "LOST", "RETURNED"}
    assert st["DELIVERED"] == q(con, f"""SELECT count(*) FROM ({SCOPE_SQL}) p JOIN raw.orders o USING (order_id) WHERE o.order_status='delivered'""")
    assert st.get("LOST", 0) + st.get("IN_TRANSIT", 0) == q(con, f"""SELECT count(*) FROM ({SCOPE_SQL}) p JOIN raw.orders o USING (order_id) WHERE o.order_status='shipped'""")
    assert st["RETURNED"] == q(con, f"""SELECT count(*) FROM ({SCOPE_SQL}) p JOIN raw.orders o USING (order_id) WHERE o.order_status='canceled'""")


def test_vr18_failed_attempt_events_match_exceptions(con):
    ev = q(con, "SELECT count(*) FROM syn.shipment_event WHERE event_type = 'DELIVERY_ATTEMPT_FAILED'")
    matched = q(con, """SELECT count(*) FROM syn.shipment_event e JOIN syn.delivery_exception x
        ON x.shipment_id = e.shipment_id AND x.occurred_at = e.event_at AND x.exception_type IN ('ADDRESS_ISSUE', 'CUSTOMER_ABSENT')
        WHERE e.event_type = 'DELIVERY_ATTEMPT_FAILED'""")
    assert ev > 0 and matched == ev
    # exceptions exist only for DELIVERED shipments (random) and LOST shipments (one LOST exception each)
    other = q(con, """SELECT count(*) FROM syn.delivery_exception x JOIN syn.shipment s USING (shipment_id)
        WHERE (s.status IN ('IN_TRANSIT', 'RETURNED')) OR (x.exception_type = 'LOST' AND s.status <> 'LOST')""")
    assert other == 0
    per = q(con, "SELECT max(n) FROM (SELECT count(*) AS n FROM syn.delivery_exception WHERE exception_type <> 'LOST' GROUP BY shipment_id)")
    assert per <= 2


def test_vr19_dq_flag_priority(con):
    bad = q(con, """SELECT count(*) FROM syn.shipment s JOIN raw.orders o USING (order_id)
        WHERE (s.data_quality_flag = 'DQ_TIMESTAMP_ORDER') <> (s.status = 'DELIVERED' AND s.delivered_at < s.picked_up_at)""")
    assert bad == 0


def test_manifest_matches_database(con):
    """The full layer in DuckDB is the one described by data/synthetic/_manifest.json (row counts and seed)."""
    import json
    man = json.loads((ROOT / "data" / "synthetic" / "_manifest.json").read_text(encoding="utf-8"))
    assert man["seed"] == 42
    for name, info in man["tables"].items():
        assert q(con, f"SELECT count(*) FROM syn.{name}") == info["rows"], name
        assert len(info["sha256"]) == 64
    # a fresh seed-42 run reproduces the manifest hash of the small, fully determined tables
    fresh = generate.generate(42, con=con)
    for name in ("hub", "carrier", "carrier_service", "lane_rate", "shipment", "shipment_event"):
        assert generate.table_hash(fresh[name]) == man["tables"][name]["sha256"], name

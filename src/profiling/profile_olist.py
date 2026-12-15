#!/usr/bin/env python3
"""Profile the Olist public dataset (T01). Idempotent.

Loads 9 CSVs into data/warehouse.duckdb (schema `raw`), profiles them and writes
small CSV outputs to deliverables/01-data/profile_outputs/.

Run from anywhere:  python src/profiling/profile_olist.py
Every number quoted in deliverables/01-data/*.md must come from these outputs
(key_metrics.csv holds the headline metrics, one row per metric).

Definitions used throughout (see decision D-006):
  - delivered orders      : order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL
  - late (day-level)      : CAST(delivered_customer AS DATE) > CAST(estimated_delivery AS DATE)
  - late (timestamp-level): delivered_customer > estimated_delivery (stricter; estimated is 00:00:00)
"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "olist"
DB = ROOT / "data" / "warehouse.duckdb"
OUT = ROOT / "deliverables" / "01-data" / "profile_outputs"

FILES = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "product_category_name_translation": "product_category_name_translation.csv",
}
# Zip prefixes must stay VARCHAR to preserve leading zeros.
FORCE_VARCHAR = {
    "customers": ["customer_zip_code_prefix"],
    "geolocation": ["geolocation_zip_code_prefix"],
    "sellers": ["seller_zip_code_prefix"],
}
# Declared primary keys (composite allowed) for duplicate checks.
KEYS = {
    "orders": ["order_id"],
    "customers": ["customer_id"],
    "sellers": ["seller_id"],
    "products": ["product_id"],
    "order_items": ["order_id", "order_item_id"],
    "order_payments": ["order_id", "payment_sequential"],
    "order_reviews": ["review_id", "order_id"],
    "geolocation": ["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng"],
    "product_category_name_translation": ["product_category_name"],
}

DELIVERED = "o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL"
LATE_DAY = "CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE)"
LATE_TS = "o.order_delivered_customer_date > o.order_estimated_delivery_date"


def days(a: str, b: str) -> str:
    return f"(epoch({b}) - epoch({a})) / 86400.0"


def load(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("DROP SCHEMA IF EXISTS raw CASCADE")
    con.execute("CREATE SCHEMA raw")
    for table, fname in FILES.items():
        path = (RAW / fname).as_posix()
        types = ", ".join(f"'{c}': 'VARCHAR'" for c in FORCE_VARCHAR.get(table, []))
        opt = f", types={{{types}}}" if types else ""
        con.execute(
            f"CREATE TABLE raw.{table} AS SELECT * FROM read_csv('{path}', header=true, sample_size=-1{opt})"
        )


def df(con, sql: str) -> pd.DataFrame:
    return con.execute(sql).fetchdf()


def one(con, sql: str):
    return con.execute(sql).fetchone()[0]


def save(frame: pd.DataFrame, name: str) -> None:
    frame.to_csv(OUT / name, index=False)


def main() -> int:
    if not RAW.exists():
        print("DATA_MISSING: run scripts/fetch_data.py first")
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB))
    load(con)
    metrics: list[tuple[str, object, str]] = []

    def m(name: str, value, source: str) -> None:
        metrics.append((name, value, source))

    # ---- 1. table + column profile ----------------------------------------------------------
    trows, crows, krows = [], [], []
    for table in FILES:
        n = one(con, f"SELECT count(*) FROM raw.{table}")
        cols = df(con, f"DESCRIBE raw.{table}")
        trows.append({"table": table, "rows": n, "columns": len(cols),
                      "file_mb": round((RAW / FILES[table]).stat().st_size / 1e6, 2)})
        for _, c in cols.iterrows():
            col = c["column_name"]
            nn, nd = con.execute(
                f'SELECT count(*) FILTER (WHERE "{col}" IS NULL), count(DISTINCT "{col}") FROM raw.{table}'
            ).fetchone()
            crows.append({"table": table, "column": col, "type": c["column_type"],
                          "null_count": nn, "null_pct": round(100 * nn / n, 2), "distinct": nd})
        key = KEYS[table]
        kc = ", ".join(f'"{k}"' for k in key)
        distinct_keys = one(con, f"SELECT count(*) FROM (SELECT DISTINCT {kc} FROM raw.{table})")
        krows.append({"table": table, "key": "+".join(key), "rows": n,
                      "distinct_keys": distinct_keys, "duplicate_rows": n - distinct_keys})
    tp, cp, kp = pd.DataFrame(trows), pd.DataFrame(crows), pd.DataFrame(krows)
    save(tp, "table_profile.csv")
    save(cp, "column_profile.csv")
    save(kp, "key_checks.csv")
    for r in trows:
        m(f"rows.{r['table']}", r["rows"], "table_profile.csv")

    # ---- 2. orders: status, date range ------------------------------------------------------
    status = df(con, """SELECT order_status, count(*) AS orders,
        round(100.0*count(*)/sum(count(*)) OVER (),2) AS pct
        FROM raw.orders GROUP BY 1 ORDER BY 2 DESC""")
    save(status, "order_status.csv")
    rng = df(con, """SELECT min(order_purchase_timestamp) AS first_purchase,
        max(order_purchase_timestamp) AS last_purchase,
        min(order_delivered_customer_date) AS first_delivery,
        max(order_delivered_customer_date) AS last_delivery FROM raw.orders""")
    save(rng, "order_date_range.csv")
    for c in rng.columns:
        m(f"orders.{c}", str(rng.loc[0, c]), "order_date_range.csv")
    monthly = df(con, """SELECT strftime(order_purchase_timestamp, '%Y-%m') AS month, count(*) AS orders
        FROM raw.orders GROUP BY 1 ORDER BY 1""")
    save(monthly, "orders_per_month.csv")
    m("orders.months_with_data", len(monthly), "orders_per_month.csv")

    # ---- 3. delivered orders: lateness + lead time per leg ----------------------------------
    total_deliv = one(con, f"SELECT count(*) FROM raw.orders o WHERE {DELIVERED}")
    late_day = one(con, f"SELECT count(*) FROM raw.orders o WHERE {DELIVERED} AND {LATE_DAY}")
    late_ts = one(con, f"SELECT count(*) FROM raw.orders o WHERE {DELIVERED} AND {LATE_TS}")
    m("delivered.orders", total_deliv, "orders status=delivered with delivery date")
    m("delivered.late_orders_day", late_day, "late = delivered date > estimated date")
    m("delivered.late_pct_day", round(100 * late_day / total_deliv, 2), "late_day / delivered")
    m("delivered.late_orders_ts", late_ts, "late = delivered ts > estimated ts")
    m("delivered.late_pct_ts", round(100 * late_ts / total_deliv, 2), "late_ts / delivered")

    legs = {
        "purchase_to_approved": days("o.order_purchase_timestamp", "o.order_approved_at"),
        "approved_to_carrier_pickup": days("o.order_approved_at", "o.order_delivered_carrier_date"),
        "pickup_to_customer": days("o.order_delivered_carrier_date", "o.order_delivered_customer_date"),
        "purchase_to_customer": days("o.order_purchase_timestamp", "o.order_delivered_customer_date"),
        "purchase_to_estimated": days("o.order_purchase_timestamp", "o.order_estimated_delivery_date"),
    }
    lrows = []
    for name, expr in legs.items():
        r = con.execute(f"""SELECT count(*), round(quantile_cont(x,0.5),2), round(quantile_cont(x,0.9),2),
            round(avg(x),2) FROM (SELECT {expr} AS x FROM raw.orders o
            WHERE {DELIVERED} AND o.order_approved_at IS NOT NULL AND o.order_delivered_carrier_date IS NOT NULL
            AND {expr} >= 0) t""").fetchone()
        lrows.append({"leg": name, "n": r[0], "median_days": r[1], "p90_days": r[2], "mean_days": r[3]})
        m(f"leadtime.{name}.median_days", r[1], "delivered_lead_times.csv")
        m(f"leadtime.{name}.p90_days", r[2], "delivered_lead_times.csv")
    save(pd.DataFrame(lrows), "delivered_lead_times.csv")

    # lateness severity for late delivered orders
    sev = con.execute(f"""SELECT round(quantile_cont(d,0.5),2), round(quantile_cont(d,0.9),2) FROM (
        SELECT {days('o.order_estimated_delivery_date','o.order_delivered_customer_date')} AS d
        FROM raw.orders o WHERE {DELIVERED} AND {LATE_DAY}) t""").fetchone()
    m("late.days_after_promise.median", sev[0], "late orders: delivered - estimated, days")
    m("late.days_after_promise.p90", sev[1], "late orders: delivered - estimated, days")

    # ---- 4. anomalies -----------------------------------------------------------------------
    anomalies = {
        "pickup_before_approved": "SELECT count(*) FROM raw.orders WHERE order_delivered_carrier_date < order_approved_at",
        "delivered_before_pickup": "SELECT count(*) FROM raw.orders WHERE order_delivered_customer_date < order_delivered_carrier_date",
        "delivered_before_purchase": "SELECT count(*) FROM raw.orders WHERE order_delivered_customer_date < order_purchase_timestamp",
        "status_delivered_missing_delivery_date": "SELECT count(*) FROM raw.orders WHERE order_status='delivered' AND order_delivered_customer_date IS NULL",
        "status_delivered_missing_pickup_date": "SELECT count(*) FROM raw.orders WHERE order_status='delivered' AND order_delivered_carrier_date IS NULL",
        "status_delivered_missing_approved_at": "SELECT count(*) FROM raw.orders WHERE order_status='delivered' AND order_approved_at IS NULL",
        "non_delivered_but_has_delivery_date": "SELECT count(*) FROM raw.orders WHERE order_status<>'delivered' AND order_delivered_customer_date IS NOT NULL",
        "canceled_with_delivery_date": "SELECT count(*) FROM raw.orders WHERE order_status='canceled' AND order_delivered_customer_date IS NOT NULL",
        "estimated_before_purchase": "SELECT count(*) FROM raw.orders WHERE order_estimated_delivery_date < order_purchase_timestamp",
        "orders_without_items": "SELECT count(*) FROM raw.orders o WHERE NOT EXISTS (SELECT 1 FROM raw.order_items i WHERE i.order_id=o.order_id)",
        "orders_without_review": "SELECT count(*) FROM raw.orders o WHERE NOT EXISTS (SELECT 1 FROM raw.order_reviews r WHERE r.order_id=o.order_id)",
        "orders_with_multiple_reviews": "SELECT count(*) FROM (SELECT order_id FROM raw.order_reviews GROUP BY 1 HAVING count(*)>1)",
        "reviews_duplicate_review_id": "SELECT count(*) FROM (SELECT review_id FROM raw.order_reviews GROUP BY 1 HAVING count(*)>1)",
        "reviews_without_message": "SELECT count(*) FROM raw.order_reviews WHERE review_comment_message IS NULL",
        "products_missing_category": "SELECT count(*) FROM raw.products WHERE product_category_name IS NULL",
        "products_missing_weight_or_dims": "SELECT count(*) FROM raw.products WHERE product_weight_g IS NULL OR product_length_cm IS NULL",
        "products_zero_weight": "SELECT count(*) FROM raw.products WHERE product_weight_g = 0",
        "categories_without_translation": "SELECT count(DISTINCT p.product_category_name) FROM raw.products p LEFT JOIN raw.product_category_name_translation t USING (product_category_name) WHERE p.product_category_name IS NOT NULL AND t.product_category_name IS NULL",
        "customer_zip_not_in_geolocation": "SELECT count(*) FROM raw.customers c WHERE NOT EXISTS (SELECT 1 FROM raw.geolocation g WHERE g.geolocation_zip_code_prefix=c.customer_zip_code_prefix)",
        "seller_zip_not_in_geolocation": "SELECT count(*) FROM raw.sellers s WHERE NOT EXISTS (SELECT 1 FROM raw.geolocation g WHERE g.geolocation_zip_code_prefix=s.seller_zip_code_prefix)",
        "geolocation_zip_with_multiple_coords": "SELECT count(*) FROM (SELECT geolocation_zip_code_prefix FROM raw.geolocation GROUP BY 1 HAVING count(DISTINCT (geolocation_lat, geolocation_lng))>1)",
        "geolocation_exact_duplicate_rows": "SELECT (SELECT count(*) FROM raw.geolocation) - (SELECT count(*) FROM (SELECT DISTINCT * FROM raw.geolocation))",
        "geolocation_zip_distinct": "SELECT count(DISTINCT geolocation_zip_code_prefix) FROM raw.geolocation",
        "payments_zero_value": "SELECT count(*) FROM raw.order_payments WHERE payment_value = 0",
        "items_freight_zero": "SELECT count(*) FROM raw.order_items WHERE freight_value = 0",
        "orders_with_multiple_sellers": "SELECT count(*) FROM (SELECT order_id FROM raw.order_items GROUP BY 1 HAVING count(DISTINCT seller_id)>1)",
        "orders_with_items": "SELECT count(DISTINCT order_id) FROM raw.order_items",
        "shipments_order_seller_pairs": "SELECT count(*) FROM (SELECT DISTINCT order_id, seller_id FROM raw.order_items)",
        "customer_unique_ids": "SELECT count(DISTINCT customer_unique_id) FROM raw.customers",
        "customers_with_repeat_orders": "SELECT count(*) FROM (SELECT customer_unique_id FROM raw.customers GROUP BY 1 HAVING count(*)>1)",
    }
    arows = []
    for name, sql in anomalies.items():
        v = one(con, sql)
        arows.append({"check": name, "records": v})
        m(f"anomaly.{name}", v, "anomalies.csv")
    save(pd.DataFrame(arows), "anomalies.csv")

    # ---- 5. review score vs lateness (one review per order = latest answer) -----------------
    rv = df(con, f"""WITH r AS (
          SELECT order_id, arg_max(review_score, review_answer_timestamp) AS score
          FROM raw.order_reviews GROUP BY 1)
        SELECT CASE WHEN {LATE_DAY} THEN 'late' ELSE 'on_time' END AS delivery,
               count(*) AS orders, round(avg(r.score),2) AS avg_review_score,
               round(100.0*count(*) FILTER (WHERE r.score<=2)/count(*),2) AS pct_score_1_2,
               round(100.0*count(*) FILTER (WHERE r.score=5)/count(*),2) AS pct_score_5
        FROM raw.orders o JOIN r USING (order_id) WHERE {DELIVERED} GROUP BY 1 ORDER BY 1""")
    save(rv, "review_by_lateness.csv")
    for _, r in rv.iterrows():
        m(f"review.{r['delivery']}.avg_score", r["avg_review_score"], "review_by_lateness.csv")
        m(f"review.{r['delivery']}.pct_score_1_2", r["pct_score_1_2"], "review_by_lateness.csv")
        m(f"review.{r['delivery']}.orders", r["orders"], "review_by_lateness.csv")
    dist = df(con, """SELECT review_score, count(*) AS reviews,
        round(100.0*count(*)/sum(count(*)) OVER (),2) AS pct FROM raw.order_reviews GROUP BY 1 ORDER BY 1""")
    save(dist, "review_score_distribution.csv")

    # ---- 6. late rate + freight by customer state -------------------------------------------
    st = df(con, f"""SELECT c.customer_state AS state, count(*) AS delivered_orders,
        round(100.0*count(*) FILTER (WHERE {LATE_DAY})/count(*),2) AS late_pct,
        round(quantile_cont({days('o.order_purchase_timestamp','o.order_delivered_customer_date')},0.5),2) AS median_days_purchase_to_customer
        FROM raw.orders o JOIN raw.customers c USING (customer_id) WHERE {DELIVERED}
        GROUP BY 1 ORDER BY late_pct DESC""")
    save(st, "late_by_customer_state.csv")
    fr = df(con, """SELECT c.customer_state AS state, count(*) AS items,
        round(avg(i.freight_value),2) AS avg_freight, round(quantile_cont(i.freight_value,0.5),2) AS median_freight,
        round(100*sum(i.freight_value)/sum(i.price),2) AS freight_pct_of_price
        FROM raw.order_items i JOIN raw.orders o USING (order_id) JOIN raw.customers c USING (customer_id)
        GROUP BY 1 ORDER BY avg_freight DESC""")
    save(fr, "freight_by_customer_state.csv")
    m("late.highest_state", f"{st.iloc[0]['state']} ({st.iloc[0]['late_pct']}%)", "late_by_customer_state.csv")
    big = st[st["delivered_orders"] >= 500]
    m("late.highest_state_min500", f"{big.iloc[0]['state']} ({big.iloc[0]['late_pct']}%)", "late_by_customer_state.csv (>=500 orders)")
    m("late.lowest_state_min500", f"{big.iloc[-1]['state']} ({big.iloc[-1]['late_pct']}%)", "late_by_customer_state.csv (>=500 orders)")
    m("freight.highest_state_avg", f"{fr.iloc[0]['state']} ({fr.iloc[0]['avg_freight']})", "freight_by_customer_state.csv")
    sp = fr[fr["state"] == "SP"].iloc[0]
    m("freight.SP_avg", sp["avg_freight"], "freight_by_customer_state.csv")

    # cross-state share (seller state != customer state) for items
    cs = con.execute("""SELECT round(100.0*count(*) FILTER (WHERE s.seller_state<>c.customer_state)/count(*),2),
        round(100.0*count(*) FILTER (WHERE s.seller_state='SP')/count(*),2)
        FROM raw.order_items i JOIN raw.orders o USING (order_id) JOIN raw.customers c USING (customer_id)
        JOIN raw.sellers s USING (seller_id)""").fetchone()
    m("items.pct_cross_state", cs[0], "seller_state <> customer_state, order_items")
    m("items.pct_seller_in_SP", cs[1], "order_items with seller_state = SP")

    # ---- 7. write headline metrics ----------------------------------------------------------
    km = pd.DataFrame(metrics, columns=["metric", "value", "source"])
    save(km, "key_metrics.csv")
    con.close()

    # ---- console summary (<= 40 lines) ------------------------------------------------------
    g = dict((a, b) for a, b, _ in metrics)
    print("PROFILE_OK  db=data/warehouse.duckdb  outputs=deliverables/01-data/profile_outputs/")
    print("rows:", {r["table"]: r["rows"] for r in trows})
    print("orders:", g["orders.first_purchase"], "->", g["orders.last_purchase"])
    print("status:", dict(zip(status.order_status, status.orders)))
    print(f"delivered={g['delivered.orders']}  late(day)={g['delivered.late_pct_day']}%  late(ts)={g['delivered.late_pct_ts']}%")
    for leg in legs:
        print(f"  {leg}: median={g[f'leadtime.{leg}.median_days']}d p90={g[f'leadtime.{leg}.p90_days']}d")
    print("review avg:", {r["delivery"]: r["avg_review_score"] for _, r in rv.iterrows()})
    print("anomalies:", {k: v for k, v in ((a["check"], a["records"]) for a in arows) if v and not k.endswith("distinct")})
    return 0


if __name__ == "__main__":
    sys.exit(main())

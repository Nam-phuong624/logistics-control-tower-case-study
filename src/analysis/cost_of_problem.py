#!/usr/bin/env python3
"""Cost of the problem (T02): REAL volumes from Olist x SIMULATED unit costs.

Reads data/warehouse.duckdb (schema raw, built by src/profiling/profile_olist.py).
Writes deliverables/00-project/cost_outputs/{baseline_by_region.csv,cost_of_problem.csv,
cost_sensitivity.csv}. Every unit cost / rate below is a SIMULATED assumption (decision-log D-009..D-012);
only the order volumes and order values are real Olist data.

Basis: purchase months 2018-01..2018-08 (the latest 8 complete months; Sep-Oct 2018 are truncated in the
dataset), annualised x12/8 (decision D-013). Late definition: day-level (D-006). Currency: BRL.
"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "data" / "warehouse.duckdb"
OUT = ROOT / "deliverables" / "00-project" / "cost_outputs"

TARGET_LATE_RATE = 0.05  # G-01 target in project-charter (SIMULATED target, chosen vs baseline)
WINDOW = ("2018-01-01", "2018-09-01")  # purchase_timestamp >= start and < end
ANNUALISE = 12 / 8
# ---- SIMULATED assumptions (see decision-log D-009..D-012) ------------------------------------
ASSUME = {
    "wismo_rate_late": 0.40,       # share of late orders that raise a "Where is my order?" ticket
    "wismo_rate_ontime": 0.03,     # share of on-time orders that raise a WISMO ticket (no visibility)
    "cost_per_ticket_brl": 6.00,   # fully loaded cost of one support ticket
    "voucher_rate_late": 0.20,     # share of late orders compensated with a voucher
    "voucher_value_brl": 15.00,    # average voucher value
    "exception_handling_per_late_order_brl": 8.00,  # manual chasing carrier/seller per late order
    "sla_penalty_per_late_order_brl": 10.00,        # penalty Atlas pays the marketplace client per late order
}
REGION = {
    "North": ["AC", "AP", "AM", "PA", "RO", "RR", "TO"],
    "Northeast": ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"],
    "Central-West": ["DF", "GO", "MT", "MS"],
    "Southeast": ["ES", "MG", "RJ", "SP"],
    "South": ["PR", "RS", "SC"],
}
DELIVERED = "o.order_status='delivered' AND o.order_delivered_customer_date IS NOT NULL"
LATE = "CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE)"


def main() -> int:
    if not DB.exists():
        print("DB_MISSING: run src/profiling/profile_olist.py first")
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB), read_only=True)
    reg_sql = " ".join(f"WHEN c.customer_state IN ({','.join(repr(s) for s in v)}) THEN '{k}'" for k, v in REGION.items())

    # ---- real volumes, calendar 2017 and full dataset --------------------------------------
    base = con.execute(f"""
        WITH order_value AS (SELECT order_id, sum(payment_value) AS value FROM raw.order_payments GROUP BY 1),
        rv AS (SELECT order_id, arg_max(review_score, review_answer_timestamp) AS score FROM raw.order_reviews GROUP BY 1)
        SELECT CASE WHEN o.order_purchase_timestamp >= '{WINDOW[0]}' AND o.order_purchase_timestamp < '{WINDOW[1]}' THEN 'win' ELSE 'other' END AS yr,
               count(*) AS delivered_orders,
               count(*) FILTER (WHERE {LATE}) AS late_orders,
               count(*) FILTER (WHERE {LATE} AND rv.score<=2) AS late_orders_review_1_2,
               count(*) FILTER (WHERE NOT ({LATE}) AND rv.score<=2) AS ontime_orders_review_1_2,
               coalesce(sum(v.value),0) AS gmv,
               coalesce(sum(v.value) FILTER (WHERE {LATE}),0) AS gmv_late
        FROM raw.orders o LEFT JOIN order_value v USING (order_id) LEFT JOIN rv USING (order_id)
        WHERE {DELIVERED} GROUP BY 1""").fetchdf().set_index("yr")
    b = base.loc["win"]
    n_win, late_win = int(b.delivered_orders), int(b.late_orders)
    n, late = round(n_win * ANNUALISE), round(late_win * ANNUALISE)
    ontime = n - late

    # ---- baseline by region: all data + the cost window ------------------------------------
    win_cond = f"o.order_purchase_timestamp >= '{WINDOW[0]}' AND o.order_purchase_timestamp < '{WINDOW[1]}'"
    reg = con.execute(f"""
        SELECT CASE {reg_sql} ELSE 'Other' END AS region, count(*) AS delivered_orders,
               count(*) FILTER (WHERE {LATE}) AS late_orders,
               round(100.0*count(*) FILTER (WHERE {LATE})/count(*),2) AS late_pct,
               round(quantile_cont((epoch(o.order_delivered_customer_date)-epoch(o.order_purchase_timestamp))/86400.0,0.9),2) AS p90_days_purchase_to_customer,
               count(*) FILTER (WHERE {win_cond}) AS window_delivered_orders,
               round(100.0*count(*) FILTER (WHERE {win_cond} AND {LATE})/nullif(count(*) FILTER (WHERE {win_cond}),0),2) AS window_late_pct
        FROM raw.orders o JOIN raw.customers c USING (customer_id) WHERE {DELIVERED}
        GROUP BY 1 ORDER BY late_pct DESC""").fetchdf()
    reg.to_csv(OUT / "baseline_by_region.csv", index=False)

    monthly = con.execute(f"""
        SELECT strftime(o.order_purchase_timestamp, '%Y-%m') AS month, count(*) AS delivered_orders,
               count(*) FILTER (WHERE {LATE}) AS late_orders,
               round(100.0*count(*) FILTER (WHERE {LATE})/count(*),2) AS late_pct
        FROM raw.orders o WHERE {DELIVERED} AND o.order_purchase_timestamp >= '2017-01-01'
        GROUP BY 1 ORDER BY 1""").fetchdf()
    monthly.to_csv(OUT / "late_by_month.csv", index=False)

    rv_all = con.execute(f"""
        WITH rv AS (SELECT order_id, arg_max(review_score, review_answer_timestamp) AS score FROM raw.order_reviews GROUP BY 1)
        SELECT round(100.0*count(*) FILTER (WHERE score<=2)/count(*),2) AS pct_1_2, count(*) AS reviews
        FROM raw.orders o JOIN rv USING (order_id) WHERE {DELIVERED}""").fetchone()

    # ---- cost of the problem ---------------------------------------------------------------
    A = ASSUME
    rows = [
        (f"Delivered orders, window 2018-01..2018-08 (actual)", n_win, None, "orders", n_win, "REAL", "raw.orders"),
        (f"Late orders, window (actual, day-level)", late_win, None, "orders", late_win, "REAL", "D-006 definition"),
        ("Delivered orders, annualised x1.5", n, None, "orders", n, "REAL", "window x 12/8 (D-013)"),
        ("Late orders, annualised x1.5", late, None, "orders", late, "REAL", "window x 12/8 (D-013)"),
        ("GMV of late orders, annualised", None, None, "BRL", round(float(b.gmv_late) * ANNUALISE, 2), "REAL", "sum(payment_value) of late orders x 12/8"),
        ("Late orders with review 1-2 stars, annualised", round(int(b.late_orders_review_1_2) * ANNUALISE), None, "orders", round(int(b.late_orders_review_1_2) * ANNUALISE), "REAL", "one review/order, D-007; x 12/8"),
        ("WISMO tickets from late orders", round(late * A["wismo_rate_late"]), A["cost_per_ticket_brl"], "BRL",
         round(late * A["wismo_rate_late"] * A["cost_per_ticket_brl"], 2), "SIMULATED", f"late x {A['wismo_rate_late']:.0%} x R$ {A['cost_per_ticket_brl']}"),
        ("WISMO tickets from on-time orders (no visibility)", round(ontime * A["wismo_rate_ontime"]), A["cost_per_ticket_brl"], "BRL",
         round(ontime * A["wismo_rate_ontime"] * A["cost_per_ticket_brl"], 2), "SIMULATED", f"on-time x {A['wismo_rate_ontime']:.0%} x R$ {A['cost_per_ticket_brl']}"),
        ("Compensation vouchers for late orders", round(late * A["voucher_rate_late"]), A["voucher_value_brl"], "BRL",
         round(late * A["voucher_rate_late"] * A["voucher_value_brl"], 2), "SIMULATED", f"late x {A['voucher_rate_late']:.0%} x R$ {A['voucher_value_brl']}"),
        ("Manual exception handling for late orders", late, A["exception_handling_per_late_order_brl"], "BRL",
         round(late * A["exception_handling_per_late_order_brl"], 2), "SIMULATED", f"late x R$ {A['exception_handling_per_late_order_brl']}"),
        ("SLA penalty charged by the marketplace client", late, A["sla_penalty_per_late_order_brl"], "BRL",
         round(late * A["sla_penalty_per_late_order_brl"], 2), "SIMULATED", f"late x R$ {A['sla_penalty_per_late_order_brl']}"),
    ]
    cost = pd.DataFrame(rows, columns=["item", "quantity", "unit_cost_brl", "unit", "total", "basis", "formula_or_source"])
    total_sim = cost.loc[cost.basis.eq("SIMULATED") & cost.unit.eq("BRL"), "total"].sum()
    cost.loc[len(cost)] = ["TOTAL simulated annual cost of the problem (2018 run-rate)", None, None, "BRL", round(total_sim, 2),
                           "SIMULATED", "sum of SIMULATED rows"]
    cost.to_csv(OUT / "cost_of_problem.csv", index=False)

    # ---- sensitivity: +/-50% on all unit assumptions, plus benefit at target -----------------
    sens = []
    for label, f in [("low (-50%)", 0.5), ("base", 1.0), ("high (+50%)", 1.5)]:
        t = (late * A["wismo_rate_late"] + ontime * A["wismo_rate_ontime"]) * A["cost_per_ticket_brl"] * f
        t += late * A["voucher_rate_late"] * A["voucher_value_brl"] * f
        t += late * (A["exception_handling_per_late_order_brl"] + A["sla_penalty_per_late_order_brl"]) * f
        sens.append({"scenario": label, "annual_cost_brl": round(t, 2)})
    pd.DataFrame(sens).to_csv(OUT / "cost_sensitivity.csv", index=False)

    # ---- benefit scenario: late rate -> TARGET_LATE_RATE (G-01), WISMO on-time contacts -30% (G-03) -
    tgt_late_rate = TARGET_LATE_RATE
    late_after = round(n * tgt_late_rate)
    wismo_after = (late_after * A["wismo_rate_late"] + ontime_after(n, late_after) * A["wismo_rate_ontime"] * 0.7)
    cost_after = (wismo_after * A["cost_per_ticket_brl"] + late_after * A["voucher_rate_late"] * A["voucher_value_brl"]
                  + late_after * (A["exception_handling_per_late_order_brl"] + A["sla_penalty_per_late_order_brl"]))
    before = total_sim
    ben = pd.DataFrame([{"late_rate_after": tgt_late_rate, "late_orders_after": late_after,
                         "annual_cost_before_brl": round(before, 2), "annual_cost_after_brl": round(cost_after, 2),
                         "annual_saving_brl": round(before - cost_after, 2), "basis": "SIMULATED"}])
    ben.to_csv(OUT / "benefit_scenario.csv", index=False)

    print("COST_OK outputs=deliverables/00-project/cost_outputs/")
    print(f"window delivered={n_win} late={late_win} ({100*late_win/n_win:.2f}%); annualised delivered={n} late={late}")
    print(f"all-data 1-2 star share among reviewed delivered orders: {rv_all[0]}% (n={rv_all[1]})")
    print(reg.to_string(index=False))
    print(cost[["item", "quantity", "total", "basis"]].to_string(index=False))
    print(pd.DataFrame(sens).to_string(index=False))
    print(ben.to_string(index=False))
    return 0


def ontime_after(n: int, late_after: int) -> int:
    return n - late_after


if __name__ == "__main__":
    sys.exit(main())

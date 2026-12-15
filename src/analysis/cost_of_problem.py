#!/usr/bin/env python3
"""Cost of the problem, benefit scenarios and option economics (T02).

REAL volumes from Olist (data/warehouse.duckdb, schema raw; built by src/profiling/profile_olist.py)
x SIMULATED unit costs / rates (decision-log D-009, D-010, D-014, D-021, D-022, D-023).

Writes deliverables/00-project/cost_outputs/*.csv. Nothing is hard-coded from other documents:
review conditional rates, regional baselines and targets are computed here.

Basis window: purchase months 2018-01..2018-08 (latest 8 complete months), annualised x12/8 (D-013).
Late definition: day-level (D-006). Currency: BRL.
Key finding driving the design: the late rate is spike-driven (a few months account for most late
orders), so benefits are modelled as *capping spike months*, not as a flat reduction of the average.
"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "data" / "warehouse.duckdb"
OUT = ROOT / "deliverables" / "00-project" / "cost_outputs"

WINDOW = ("2018-01-01", "2018-09-01")  # purchase_timestamp >= start and < end
ANNUALISE = 12 / 8
SPIKE_THRESHOLD_PCT = 8.0   # a month with late rate above this is a "spike month" (G-01 cap)
SCENARIO_CAPS = {"conservative": 10.0, "base": 8.0, "optimistic": 6.0}  # monthly late-rate cap (%)

# ---- SIMULATED assumptions --------------------------------------------------------------------
ASSUME = {
    "wismo_rate_late": 0.40,        # D-009
    "wismo_rate_ontime": 0.03,      # D-009
    "ontime_wismo_avoided_by_visibility": 0.50,  # D-021: self-service tracking + proactive notice
    "cost_per_ticket_brl": 6.00,    # D-010
    "voucher_rate_late": 0.20,      # D-010
    "voucher_value_brl": 15.00,     # D-010
    "exception_handling_per_late_order_brl": 8.00,  # D-010
    "sla_penalty_per_late_order_brl": 10.00,        # D-022 (contract structure is an assumption)
}
# Options: (name, year-1 cost, running cost y2-y3, benefit share low/base/high of the capture potential) D-014, D-023
OPTIONS = [
    ("A. Do nothing", 0, 0, (0.0, 0.0, 0.0)),
    ("B. Process improvement only (spreadsheets, daily huddle)", 25000, 0, (0.15, 0.25, 0.40)),
    ("C. Buy SaaS visibility platform", 90000, 60000, (0.50, 0.70, 0.90)),
    ("D. Build Control Tower in-house (lean MVP)", 120000, 20000, (0.80, 1.00, 1.00)),
]
PRICE_FACTORS = (0.5, 1.0, 1.5)
REGION = {
    "North": ["AC", "AP", "AM", "PA", "RO", "RR", "TO"],
    "Northeast": ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"],
    "Central-West": ["DF", "GO", "MT", "MS"],
    "Southeast": ["ES", "MG", "RJ", "SP"],
    "South": ["PR", "RS", "SC"],
}
DELIVERED = "o.order_status='delivered' AND o.order_delivered_customer_date IS NOT NULL"
LATE = "CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE)"
WIN = f"o.order_purchase_timestamp >= '{WINDOW[0]}' AND o.order_purchase_timestamp < '{WINDOW[1]}'"


def per_late_order_cost(f: float = 1.0, with_penalty: bool = True) -> float:
    A = ASSUME
    c = A["wismo_rate_late"] * A["cost_per_ticket_brl"] + A["voucher_rate_late"] * A["voucher_value_brl"]
    c += A["exception_handling_per_late_order_brl"] + (A["sla_penalty_per_late_order_brl"] if with_penalty else 0)
    return c * f


def scenario_benefit(monthly_win: pd.DataFrame, cap: float, f: float = 1.0, annualise: float = ANNUALISE) -> dict:
    """Annual benefit when monthly late rates above `cap` are cut to `cap` (real monthly volumes)."""
    A = ASSUME
    n_win = monthly_win.delivered_orders.sum()
    late_win = monthly_win.late_orders.sum()
    late_after_win = float((monthly_win.delivered_orders * (monthly_win.late_orders / monthly_win.delivered_orders).clip(upper=cap / 100)).sum())
    avoided_win = late_win - late_after_win
    avoided_year = avoided_win * annualise
    ontime_year = (n_win - late_win) * annualise
    ben_late = avoided_year * per_late_order_cost(f)
    ben_ontime = ontime_year * A["wismo_rate_ontime"] * A["ontime_wismo_avoided_by_visibility"] * A["cost_per_ticket_brl"] * f
    lr_after = late_after_win / n_win
    wismo_before = 100 * (late_win / n_win * A["wismo_rate_late"] + (1 - late_win / n_win) * A["wismo_rate_ontime"])
    wismo_after = 100 * (lr_after * A["wismo_rate_late"]
                         + (1 - lr_after) * A["wismo_rate_ontime"] * (1 - A["ontime_wismo_avoided_by_visibility"]))
    return {"late_rate_after_pct": round(100 * lr_after, 2), "avoided_late_orders_year": round(avoided_year),
            "benefit_late_brl": round(ben_late, 2), "benefit_ontime_wismo_brl": round(ben_ontime, 2),
            "annual_benefit_brl": round(ben_late + ben_ontime, 2),
            "wismo_per_100_before": round(wismo_before, 2), "wismo_per_100_after": round(wismo_after, 2),
            "wismo_reduction_pct": round(100 * (1 - wismo_after / wismo_before), 1)}


def net3(c1: float, crun: float, annual_benefit: float, share: float) -> float:
    return round(3 * annual_benefit * share - (c1 + 2 * crun), 2)


def main() -> int:
    if not DB.exists():
        print("DB_MISSING: run src/profiling/profile_olist.py first")
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB), read_only=True)
    reg_sql = " ".join(f"WHEN c.customer_state IN ({','.join(repr(s) for s in v)}) THEN '{k}'" for k, v in REGION.items())

    # ---- monthly late rate (2017-01..) -----------------------------------------------------
    monthly = con.execute(f"""
        SELECT strftime(o.order_purchase_timestamp, '%Y-%m') AS month, count(*) AS delivered_orders,
               count(*) FILTER (WHERE {LATE}) AS late_orders,
               round(100.0*count(*) FILTER (WHERE {LATE})/count(*),2) AS late_pct
        FROM raw.orders o WHERE {DELIVERED} AND o.order_purchase_timestamp >= '2017-01-01'
        GROUP BY 1 ORDER BY 1""").fetchdf()
    monthly["spike_month"] = monthly.late_pct > SPIKE_THRESHOLD_PCT
    monthly.to_csv(OUT / "late_by_month.csv", index=False)
    mw = monthly[(monthly.month >= WINDOW[0][:7]) & (monthly.month < WINDOW[1][:7])].reset_index(drop=True)
    n_win, late_win = int(mw.delivered_orders.sum()), int(mw.late_orders.sum())
    spike_w = mw[mw.spike_month]
    non_spike_w = mw[~mw.spike_month]
    last5 = mw.tail(5)
    n_ann, late_ann = round(n_win * ANNUALISE), round(late_win * ANNUALISE)
    ontime_ann = n_ann - late_ann

    # ---- review conditional rates inside the window (one review/order, D-007) ---------------
    rv = con.execute(f"""
        WITH r AS (SELECT order_id, arg_max(review_score, review_answer_timestamp) AS score FROM raw.order_reviews GROUP BY 1)
        SELECT count(*) AS n,
               100.0*count(*) FILTER (WHERE r.score<=2)/count(*) AS pct_1_2_all,
               100.0*count(*) FILTER (WHERE {LATE} AND r.score<=2)/nullif(count(*) FILTER (WHERE {LATE}),0) AS pct_1_2_late,
               100.0*count(*) FILTER (WHERE NOT ({LATE}) AND r.score<=2)/nullif(count(*) FILTER (WHERE NOT ({LATE})),0) AS pct_1_2_ontime
        FROM raw.orders o JOIN r USING (order_id) WHERE {DELIVERED} AND {WIN}""").fetchone()
    pct_all, pct_late, pct_ontime = rv[1], rv[2], rv[3]
    rv_all = con.execute(f"""
        WITH r AS (SELECT order_id, arg_max(review_score, review_answer_timestamp) AS score FROM raw.order_reviews GROUP BY 1)
        SELECT 100.0*count(*) FILTER (WHERE {LATE} AND r.score<=2)/count(*) FILTER (WHERE {LATE}),
               100.0*count(*) FILTER (WHERE NOT ({LATE}) AND r.score<=2)/count(*) FILTER (WHERE NOT ({LATE}))
        FROM raw.orders o JOIN r USING (order_id) WHERE {DELIVERED}""").fetchone()

    # ---- region baseline + G-02 target -----------------------------------------------------
    reg = con.execute(f"""
        SELECT CASE {reg_sql} ELSE 'Other' END AS region, count(*) AS delivered_orders,
               count(*) FILTER (WHERE {LATE}) AS late_orders,
               round(100.0*count(*) FILTER (WHERE {LATE})/count(*),2) AS late_pct,
               round(quantile_cont((epoch(o.order_delivered_customer_date)-epoch(o.order_purchase_timestamp))/86400.0,0.9),2) AS p90_days_purchase_to_customer,
               count(*) FILTER (WHERE {WIN}) AS window_delivered_orders,
               round(100.0*count(*) FILTER (WHERE {WIN} AND {LATE})/nullif(count(*) FILTER (WHERE {WIN}),0),2) AS window_late_pct
        FROM raw.orders o JOIN raw.customers c USING (customer_id) WHERE {DELIVERED}
        GROUP BY 1 ORDER BY late_pct DESC""").fetchdf()
    reg.to_csv(OUT / "baseline_by_region.csv", index=False)
    ne = float(reg.loc[reg.region == "Northeast", "window_late_pct"].iloc[0])
    se = float(reg.loc[reg.region == "Southeast", "window_late_pct"].iloc[0])
    g02_target = round(ne - (ne - se) * 2 / 3, 1)  # close two thirds of the gap to Southeast (D-021)

    # ---- scenarios -------------------------------------------------------------------------
    scen_rows = []
    for name, cap in SCENARIO_CAPS.items():
        s = scenario_benefit(mw, cap)
        scen_rows.append({"scenario": name, "monthly_cap_pct": cap, **s, "basis": "SIMULATED unit costs on REAL volumes"})
    # lower bound: same cap (8%) but annualised from all 20 observed months (2017-01..2018-08), which holds only
    # 3 spike months in 20 (1.8 per year) instead of 2 in 8 (3 per year) and uses lower 2017 volumes.
    s20 = scenario_benefit(monthly, SCENARIO_CAPS["base"], annualise=12 / len(monthly))
    scen_rows.append({"scenario": "base_cap_20month_basis", "monthly_cap_pct": SCENARIO_CAPS["base"], **s20,
                      "basis": "SIMULATED unit costs on REAL volumes, annualised x12/20"})
    scen = pd.DataFrame(scen_rows)
    scen.to_csv(OUT / "benefit_scenario.csv", index=False)
    base = scen[scen.scenario == "base"].iloc[0]
    g05_target = round(100 * (base.late_rate_after_pct / 100 * pct_late / 100
                              + (1 - base.late_rate_after_pct / 100) * pct_ontime / 100), 2)

    pd.DataFrame([
        ("window_delivered_orders", n_win, "REAL"),
        ("window_late_orders", late_win, "REAL"),
        ("late_pct_window_2018-01_to_08", round(100 * late_win / n_win, 2), "REAL"),
        ("spike_threshold_pct", SPIKE_THRESHOLD_PCT, "design parameter (D-011)"),
        ("window_spike_months", ", ".join(spike_w.month), "REAL"),
        ("window_spike_share_of_late_orders_pct", round(100 * spike_w.late_orders.sum() / late_win, 1), "REAL"),
        ("late_pct_window_non_spike_months", round(100 * non_spike_w.late_orders.sum() / non_spike_w.delivered_orders.sum(), 2), "REAL"),
        ("late_pct_last_5_months_2018-04_to_08", round(100 * last5.late_orders.sum() / last5.delivered_orders.sum(), 2), "REAL"),
        ("months_above_threshold_since_2017-01", int(monthly.spike_month.sum()), "REAL"),
        ("months_observed_since_2017-01", len(monthly), "REAL"),
        ("worst_month", f"{monthly.loc[monthly.late_pct.idxmax(), 'month']} ({monthly.late_pct.max()}%)", "REAL"),
        ("pct_review_1_2_window_all", round(pct_all, 2), "REAL"),
        ("pct_review_1_2_window_late", round(pct_late, 2), "REAL"),
        ("pct_review_1_2_window_ontime", round(pct_ontime, 2), "REAL"),
        ("pct_review_1_2_alldata_late", round(rv_all[0], 2), "REAL (all data 2016-2018)"),
        ("pct_review_1_2_alldata_ontime", round(rv_all[1], 2), "REAL (all data 2016-2018)"),
        ("northeast_window_late_pct", ne, "REAL"),
        ("southeast_window_late_pct", se, "REAL"),
        ("g02_target_close_2_3_of_gap", g02_target, "derived (D-021)"),
        ("wismo_per_100_orders_baseline", base.wismo_per_100_before, "SIMULATED (D-009)"),
        ("wismo_per_100_orders_after_base", base.wismo_per_100_after, "SIMULATED"),
        ("wismo_reduction_pct_base", base.wismo_reduction_pct, "SIMULATED"),
        ("g05_expected_pct_review_1_2_after_base", g05_target, "derived from window conditional rates"),
    ], columns=["metric", "value", "basis"]).to_csv(OUT / "baseline_metrics.csv", index=False)

    # ---- annual cost of the problem --------------------------------------------------------
    A = ASSUME
    gmv_late = con.execute(f"""
        SELECT coalesce(sum(v.value),0) FROM raw.orders o
        JOIN (SELECT order_id, sum(payment_value) AS value FROM raw.order_payments GROUP BY 1) v USING (order_id)
        WHERE {DELIVERED} AND {WIN} AND {LATE}""").fetchone()[0]
    rows = [
        ("Delivered orders, window 2018-01..2018-08 (actual)", n_win, None, "orders", n_win, "REAL", "raw.orders"),
        ("Late orders, window (actual, day-level)", late_win, None, "orders", late_win, "REAL", "D-006"),
        ("Delivered orders, annualised", n_ann, None, "orders", n_ann, "REAL", "window x 12/8 (D-013)"),
        ("Late orders, annualised", late_ann, None, "orders", late_ann, "REAL", "window x 12/8 (D-013)"),
        ("GMV of late orders, annualised (context only, not in the cost total)", None, None, "BRL", round(float(gmv_late) * ANNUALISE, 2), "REAL", "sum(payment_value) x 12/8"),
        ("WISMO tickets from late orders", round(late_ann * A["wismo_rate_late"]), A["cost_per_ticket_brl"], "BRL",
         round(late_ann * A["wismo_rate_late"] * A["cost_per_ticket_brl"], 2), "SIMULATED", "late x 40% x ticket cost (D-009)"),
        ("WISMO tickets from on-time orders (no visibility)", round(ontime_ann * A["wismo_rate_ontime"]), A["cost_per_ticket_brl"], "BRL",
         round(ontime_ann * A["wismo_rate_ontime"] * A["cost_per_ticket_brl"], 2), "SIMULATED", "on-time x 3% x ticket cost (D-009)"),
        ("Compensation vouchers for late orders", round(late_ann * A["voucher_rate_late"]), A["voucher_value_brl"], "BRL",
         round(late_ann * A["voucher_rate_late"] * A["voucher_value_brl"], 2), "SIMULATED", "late x 20% x voucher (D-010)"),
        ("Manual exception handling for late orders", late_ann, A["exception_handling_per_late_order_brl"], "BRL",
         round(late_ann * A["exception_handling_per_late_order_brl"], 2), "SIMULATED", "D-010"),
        ("SLA penalty charged by the marketplace client (contract assumption)", late_ann, A["sla_penalty_per_late_order_brl"], "BRL",
         round(late_ann * A["sla_penalty_per_late_order_brl"], 2), "SIMULATED", "D-022"),
    ]
    cost = pd.DataFrame(rows, columns=["item", "quantity", "unit_cost_brl", "unit", "total", "basis", "formula_or_source"])
    sim = cost[cost.basis.eq("SIMULATED") & cost.unit.eq("BRL")]
    total_sim = float(sim.total.sum())
    penalty = float(cost.loc[cost.item.str.startswith("SLA penalty"), "total"].iloc[0])
    cost.loc[len(cost)] = ["TOTAL simulated annual cost of the problem", None, None, "BRL", round(total_sim, 2), "SIMULATED", "sum of SIMULATED rows"]
    cost.loc[len(cost)] = ["TOTAL without SLA penalty (if the contract has none)", None, None, "BRL", round(total_sim - penalty, 2), "SIMULATED", "D-022"]
    cost.to_csv(OUT / "cost_of_problem.csv", index=False)
    pd.DataFrame([{"scenario": lab, "annual_cost_brl": round(total_sim * f, 2),
                   "annual_cost_without_penalty_brl": round((total_sim - penalty) * f, 2)}
                  for lab, f in [("low (-50%)", 0.5), ("base", 1.0), ("high (+50%)", 1.5)]]).to_csv(OUT / "cost_sensitivity.csv", index=False)

    # ---- options: base table + full sensitivity grid ---------------------------------------
    base_ben = float(base.annual_benefit_brl)
    orow = []
    for name, c1, crun, shares in OPTIONS:
        share = shares[1]
        b = base_ben * share
        orow.append({"option": name, "year1_cost_brl": c1, "running_cost_y2_y3_brl": crun, "benefit_share": share,
                     "annual_benefit_brl": round(b, 2), "net_3y_brl": net3(c1, crun, base_ben, share),
                     "simple_payback_years_on_year1_cost": None if b <= 0 else round(c1 / b, 2), "basis": "SIMULATED"})
    pd.DataFrame(orow).to_csv(OUT / "options_comparison.csv", index=False)

    grid = []
    for sname, cap in SCENARIO_CAPS.items():
        for f in PRICE_FACTORS:
            ben = scenario_benefit(mw, cap, f)["annual_benefit_brl"]
            for vi, vlabel in enumerate(["low_share", "base_share", "high_share"]):
                for name, c1, crun, shares in OPTIONS:
                    grid.append({"benefit_scenario": sname, "monthly_cap_pct": cap, "price_factor": f, "share_variant": vlabel,
                                 "option": name, "benefit_share": shares[vi], "annual_benefit_brl": round(ben * shares[vi], 2),
                                 "net_3y_brl": net3(c1, crun, ben, shares[vi])})
    g = pd.DataFrame(grid)
    g.to_csv(OUT / "options_sensitivity.csv", index=False)
    winners = g.loc[g.groupby(["benefit_scenario", "price_factor", "share_variant"]).net_3y_brl.idxmax()].option.value_counts()
    winners.rename_axis("option").reset_index(name="cells_with_highest_net").to_csv(OUT / "options_winner_count.csv", index=False)

    # ---- break-even for option D -----------------------------------------------------------
    d_name, d_c1, d_crun, d_shares = OPTIONS[3]
    be_cap = None
    for cap in [x / 10 for x in range(200, 19, -1)]:  # 20.0 .. 2.0
        if net3(d_c1, d_crun, scenario_benefit(mw, cap)["annual_benefit_brl"], 1.0) >= 0:
            be_cap = cap
            break
    max_c1 = round(3 * base_ben - 2 * d_crun, 2)
    d20 = net3(d_c1, d_crun, s20["annual_benefit_brl"], 1.0)
    be = pd.DataFrame([
        ("D: highest monthly cap (%) at which net_3y >= 0 (base prices, share 1.0)", be_cap),
        ("D: max year-1 cost (BRL) for net_3y >= 0 under the base scenario", max_c1),
        ("Base scenario annual benefit (BRL)", base_ben),
        ("Annual benefit needed for D net_3y = 0 (BRL)", round((d_c1 + 2 * d_crun) / 3, 2)),
        ("D: net_3y under the 20-month basis (BRL)", d20),
        ("Annual benefit, 20-month basis (BRL)", s20["annual_benefit_brl"]),
    ], columns=["item", "value"])
    be.to_csv(OUT / "breakeven.csv", index=False)

    print("COST_OK outputs=deliverables/00-project/cost_outputs/")
    print(f"window delivered={n_win} late={late_win} ({100*late_win/n_win:.2f}%); annualised delivered={n_ann} late={late_ann}")
    print(pd.read_csv(OUT / "baseline_metrics.csv").to_string(index=False))
    print(scen.drop(columns=["basis"]).to_string(index=False))
    print(pd.DataFrame(orow).to_string(index=False))
    print(winners.to_string())
    print(be.to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""T08: 3-year cost-benefit (NPV, payback, ROI) and weighted scoring for the solution options.

Inputs (single source of truth, no re-estimation):
  - option costs and benefit shares: OPTIONS in src/analysis/cost_of_problem.py (D-014, D-023, SIMULATED)
  - annual benefit at full potential: deliverables/00-project/cost_outputs/benefit_scenario.csv
    (REAL monthly volumes x SIMULATED unit costs, D-009/D-010/D-021/D-022)
New SIMULATED assumptions (decision-log D-039, D-040):
  - discount rate 10% (sensitivity 8% and 15%)
  - year-1 benefit ramp factor = months live in year 1 / 12 (A: 1 month to value, B: 5, C: 3)
Cash-flow timing: year-1 cost at t=0; run cost at end of year 2 and 3 (as in business-case.md);
benefit at end of each year 1..3 (year 1 scaled by ramp).
Outputs: deliverables/05-to-be/cost_benefit.csv, deliverables/05-to-be/weighted_scores.csv
"""
from pathlib import Path
import pandas as pd
from cost_of_problem import OPTIONS

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "deliverables/05-to-be"
OUT.mkdir(parents=True, exist_ok=True)

DISCOUNT_BASE, DISCOUNT_SENS = 0.10, (0.08, 0.15)
# T08 option ids -> BC-001 labels (business-case.md uses A..D with A = do nothing)
OPTION_IDS = {
    "A. Do nothing": ("OPT-0", "Do nothing (baseline)", 0),
    "B. Process improvement only (spreadsheets, daily huddle)": ("OPT-A", "Process improvement, spreadsheets, carrier SLA adjustment", 1),
    "C. Buy SaaS visibility platform": ("OPT-B", "Buy SaaS visibility platform (generic)", 5),
    "D. Build Control Tower in-house (lean MVP)": ("OPT-C", "Build Control Tower module, carrier API integration", 3),
}
MONTHS = 12


def flows(c1, crun, benefit, ramp):
    # index 0..3 = t0, end y1, end y2, end y3
    cost = [c1, 0, crun, crun]
    ben = [0, benefit * ramp, benefit, benefit]
    return cost, ben


def npv(cost, ben, r):
    return sum((b - c) / (1 + r) ** t for t, (c, b) in enumerate(zip(cost, ben)))


def payback_years(cost, ben):
    cum = -cost[0]
    for yr in (1, 2, 3):
        net = ben[yr] - cost[yr]
        if cum + net >= 0 and net > 0:
            return round(yr - 1 + (-cum) / net, 2)
        cum += net
    return None  # not paid back within 3 years


def cost_benefit():
    bs = pd.read_csv(ROOT / "deliverables/00-project/cost_outputs/benefit_scenario.csv").set_index("scenario")
    benefit_cases = {
        "base (cap 8%, x12/8)": float(bs.loc["base", "annual_benefit_brl"]),
        "conservative (cap 10%)": float(bs.loc["conservative", "annual_benefit_brl"]),
        "optimistic (cap 6%)": float(bs.loc["optimistic", "annual_benefit_brl"]),
        "base 20-month basis (x12/20)": float(bs.loc["base_cap_20month_basis", "annual_benefit_brl"]),
    }
    rows = []
    for name, c1, crun, shares in OPTIONS:
        oid, label, months_to_value = OPTION_IDS[name]
        ramp = (MONTHS - months_to_value) / MONTHS if oid != "OPT-0" else 0.0
        for bcase, potential in benefit_cases.items():
            for sname, share in zip(("low", "base", "high"), shares):
                benefit = potential * share
                cost, ben = flows(c1, crun, benefit, ramp)
                tot_cost, tot_ben = sum(cost), sum(ben)
                rows.append({
                    "option_id": oid, "option": label, "benefit_case": bcase, "share_case": sname,
                    "benefit_share": share, "annual_benefit_full_brl": round(benefit, 2), "year1_ramp": round(ramp, 3),
                    "year1_cost_brl": c1, "run_cost_y2_y3_brl": crun,
                    "total_cost_3y_brl": round(tot_cost, 2), "total_benefit_3y_brl": round(tot_ben, 2),
                    "net_3y_undiscounted_brl": round(tot_ben - tot_cost, 2),
                    "npv_10pct_brl": round(npv(cost, ben, DISCOUNT_BASE), 2),
                    "npv_8pct_brl": round(npv(cost, ben, DISCOUNT_SENS[0]), 2),
                    "npv_15pct_brl": round(npv(cost, ben, DISCOUNT_SENS[1]), 2),
                    "payback_years": payback_years(cost, ben),
                    "roi_3y_pct": round(100 * (tot_ben - tot_cost) / tot_cost, 2) if tot_cost else None,
                    "basis": "SIMULATED costs, shares, ramp; REAL volumes",
                })
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "cost_benefit.csv", index=False)

    # incremental view: OPT-C on top of OPT-A (A's cost is sunk; C replaces A's benefit share)
    base = benefit_cases["base (cap 8%, x12/8)"]
    inc_ben = base * (1.0 - 0.25)
    inc_cost = 120000 + 2 * 20000
    inc = pd.DataFrame([{
        "view": "incremental OPT-C over OPT-A (base)", "incremental_annual_benefit_brl": round(inc_ben, 2),
        "incremental_3y_cost_brl": inc_cost, "incremental_3y_benefit_brl": round(3 * inc_ben, 2),
        "incremental_net_3y_brl": round(3 * inc_ben - inc_cost, 2),
        "max_year1_cost_for_break_even_brl": round(3 * inc_ben - 2 * 20000, 2),
    }])
    inc.to_csv(OUT / "cost_benefit_incremental.csv", index=False)
    return df, inc


# Fit of OPT-C is 4 (not 5): the design covers the GAP Must items but G-03 attainment is an untested hypothesis (AR-001 Finding 8).
# Must-have gate: Fit >= 3 (an option must at least partially cover the GAP Must items); options below the gate cannot be the final solution.
GATE_MIN_FIT = 3
# Weighted scoring (weights sum to 100). Score 1..5, higher is better (cheaper, faster, better fit, less effort,
# more scalable, lower risk, less lock-in). Cost score follows a fixed rule from 3-year cost (below).
WEIGHTS = {"Cost": 20, "Time-to-value": 15, "Fit with requirements": 20, "Integration effort": 10,
           "Scalability": 10, "Risk": 15, "Vendor lock-in": 10}
SCORES = {  # judgement scores (cost row is computed from rule); rationale text lives in options-analysis.md
    "OPT-0": {"Time-to-value": 1, "Fit with requirements": 1, "Integration effort": 5, "Scalability": 1, "Risk": 2, "Vendor lock-in": 5},
    "OPT-A": {"Time-to-value": 5, "Fit with requirements": 2, "Integration effort": 4, "Scalability": 1, "Risk": 4, "Vendor lock-in": 5},
    "OPT-B": {"Time-to-value": 3, "Fit with requirements": 3, "Integration effort": 3, "Scalability": 4, "Risk": 3, "Vendor lock-in": 2},
    "OPT-C": {"Time-to-value": 3, "Fit with requirements": 4, "Integration effort": 2, "Scalability": 4, "Risk": 2, "Vendor lock-in": 4},
}


def cost_score(total_3y):
    return 5 if total_3y <= 30000 else 4 if total_3y <= 100000 else 3 if total_3y <= 170000 else 2 if total_3y <= 250000 else 1


def weighted(df):
    c3 = {r.option_id: r.total_cost_3y_brl for r in df[(df.benefit_case.str.startswith("base (")) & (df.share_case == "base")].itertuples()}
    rows = []
    for oid, sc in SCORES.items():
        sc = dict(sc); sc["Cost"] = cost_score(c3[oid])
        total = sum(WEIGHTS[k] * sc[k] for k in WEIGHTS)
        row = {"option_id": oid, **{k: sc[k] for k in WEIGHTS}, "passes_must_have_gate": sc["Fit with requirements"] >= GATE_MIN_FIT, "total_cost_3y_brl": c3[oid],
               "weighted_total_100": total, "weighted_score_1_5": round(total / 100, 2)}
        rows.append(row)
    w = pd.DataFrame(rows).sort_values("weighted_score_1_5", ascending=False)
    w.insert(0, "rank", range(1, len(w) + 1))
    w.to_csv(OUT / "weighted_scores.csv", index=False)
    # sensitivity: +/-5 points weight shifts, to see whether the rank order is stable
    sens = []
    for k in WEIGHTS:
        for delta in (-5, 5):
            ws = dict(WEIGHTS); ws[k] += delta
            other = [x for x in WEIGHTS if x != k]
            adj = -delta / len(other)
            ws = {x: (ws[x] if x == k else ws[x] + adj) for x in WEIGHTS}
            tot = {o: sum(ws[x] * (cost_score(c3[o]) if x == "Cost" else SCORES[o][x]) for x in WEIGHTS) / 100 for o in SCORES}
            best = max(tot, key=tot.get)
            sens.append({"weight_changed": k, "delta_points": delta, "winner": best,
                         **{f"score_{o}": round(v, 2) for o, v in tot.items()}})
    pd.DataFrame(sens).to_csv(OUT / "weighted_scores_sensitivity.csv", index=False)
    # score-level sensitivity: shift one judgement score by +/-1 and report the ranking (unconstrained and gated)
    shifts = [("OPT-C", "Fit with requirements"), ("OPT-C", "Risk"), ("OPT-C", "Integration effort"),
              ("OPT-B", "Fit with requirements"), ("OPT-B", "Risk"), ("OPT-A", "Fit with requirements")]
    ss = []
    for o, k in shifts:
        for d in (-1, 1):
            sc2 = {x: dict(v) for x, v in SCORES.items()}
            sc2[o][k] = min(5, max(1, sc2[o][k] + d))
            tot = {x: sum(WEIGHTS[c] * (cost_score(c3[x]) if c == "Cost" else sc2[x][c]) for c in WEIGHTS) / 100 for x in sc2}
            gated = {x: v for x, v in tot.items() if sc2[x]["Fit with requirements"] >= GATE_MIN_FIT}
            ss.append({"changed": f"{o} {k}", "delta": d, **{f"score_{x}": round(v, 2) for x, v in tot.items()},
                       "winner_unconstrained": max(tot, key=tot.get), "winner_after_gate": max(gated, key=gated.get)})
    pd.DataFrame(ss).to_csv(OUT / "weighted_scores_score_sensitivity.csv", index=False)
    return w


if __name__ == "__main__":
    assert sum(WEIGHTS.values()) == 100
    df, inc = cost_benefit()
    w = weighted(df)
    print(w.to_string(index=False))
    print(inc.to_string(index=False))
    b = df[(df.benefit_case.str.startswith("base (")) & (df.share_case == "base")]
    print(b[["option_id", "total_cost_3y_brl", "total_benefit_3y_brl", "npv_10pct_brl", "payback_years", "roi_3y_pct"]].to_string(index=False))

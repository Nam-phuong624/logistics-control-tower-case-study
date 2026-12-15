"""T14: run deliverables/09-kpi/sql/views.sql on the warehouse (read-only) and build one-file dashboard.html.

The warehouse is attached READ ONLY; raw.* and syn.* are exposed as pass-through views in an in-memory database,
so views.sql runs unchanged and nothing is written to data/warehouse.duckdb.
    python src/dashboard/build_dashboard.py
Env: BA_ROOT (repo root), DASH_OUT (output html). Charts use plotly with include_plotlyjs="cdn".
"""
import datetime as dt
import os
from pathlib import Path

import duckdb
import plotly.graph_objects as go

ROOT = Path(os.environ.get("BA_ROOT", Path(__file__).resolve().parents[2]))
WH = ROOT / "data" / "warehouse.duckdb"
SQL = Path(os.environ.get("VIEWS_SQL", ROOT / "deliverables" / "09-kpi" / "sql" / "views.sql"))
OUT = Path(os.environ.get("DASH_OUT", ROOT / "deliverables" / "09-kpi" / "dashboard.html"))

BLUE, ORANGE, GREY, RED = "#2a6fb0", "#d9822b", "#8a8f98", "#b3372f"


def connect():
    con = duckdb.connect(":memory:")
    con.execute(f"ATTACH '{WH.as_posix()}' AS w (READ_ONLY)")
    for sch in ("raw", "syn"):
        con.execute(f"CREATE SCHEMA {sch}")
        for (t,) in con.execute("SELECT table_name FROM information_schema.tables WHERE table_catalog='w' AND table_schema=?", [sch]).fetchall():
            con.execute(f"CREATE VIEW {sch}.{t} AS SELECT * FROM w.{sch}.{t}")
    con.execute(SQL.read_text(encoding="utf-8"))
    return con


def q(con, name):
    return con.execute(f"SELECT * FROM {name}").df()


def layout(fig, title, h=360):
    fig.update_layout(title=dict(text=title, x=0, font=dict(size=15)), height=h, template="simple_white",
                      margin=dict(l=50, r=20, t=50, b=40), legend=dict(orientation="h", y=-0.2),
                      font=dict(family="Arial", size=12))
    return fig


def main():
    con = connect()
    m = q(con, "kpi_01_late_rate_by_month").sort_values("month")
    win = q(con, "kpi_02_otd_window").set_index("scope")
    reg = q(con, "kpi_03_late_by_region_state")
    flag = q(con, "kpi_04_at_risk_flag_quality").set_index("rule")
    wis = q(con, "kpi_05_wismo_per_100_orders").set_index("group_name")
    fa = q(con, "kpi_06_first_attempt_rate").set_index("carrier_id")
    exc = q(con, "kpi_07_exception_detect_resolve")
    sel = q(con, "kpi_08_seller_handover_late").set_index("seller_late")
    rev = q(con, "kpi_09_review_by_lateness").set_index("group_name")
    sc = q(con, "kpi_11_carrier_scorecard")
    lowrev = q(con, "kpi_09b_low_review_window").set_index("group_name")

    ex_all = exc[exc.exception_type == "ALL_EXCL_LOST"].iloc[0]
    over = int(win.loc["months over 8.0% (of 20)", "delivered_orders"])
    ne = reg[(reg.level == "region") & (reg.key == "Northeast")].iloc[0]
    tiles = [
        ("KPI-01 Months over 8.0% ceiling", f"{over} of {len(m)}", "target 0 (G-01)", "REAL"),
        ("KPI-02 Late rate, window 2018-01..08", f"{win.loc['window 2018-01..08','late_pct']:.2f}%", f"OTD {win.loc['window 2018-01..08','otd_pct']:.2f}%; informational", "REAL"),
        ("KPI-03 Northeast late rate", f"{ne.late_pct:.2f}%", "target at most 9.4% (G-02)", "REAL"),
        ("KPI-04 Flag recall / precision (best simple rules)", f"{flag.loc['R2 days_left < state p50 transit','recall_pct']:.2f}% / {flag.loc['R2 days_left < state p50 transit','precision_pct']:.2f}%",
         f"rule R2; R4 gives {flag.loc['R4 days_left < state p90 transit','recall_pct']:.2f}% / {flag.loc['R4 days_left < state p90 transit','precision_pct']:.2f}%; target 80% / 40% (G-03). Proxy at pickup, not the 24 h-before-promise measurement", "REAL, in-sample"),
        ("KPI-05 WISMO tickets per 100 orders", f"{wis.loc['ALL','wismo_per_100_orders']:.2f}", "measured on delivered orders; G-04 baseline 5.86 is on all orders (D-009), target at most 4.10 = about -25% from 5.47", "SIMULATED"),
        ("KPI-07 Exceptions detected after 24 h; detect-to-resolve p50 / p90", f"{ex_all.pct_detected_after_24h:.2f}%", f"{ex_all.p50_detect_to_resolve_h:.2f} h / {ex_all.p90_detect_to_resolve_h:.2f} h, excluding LOST; target halve (proposed)", "SIMULATED"),
        ("KPI-09 Review score 1-2 stars, window 2018-01..08", f"{lowrev.loc['ALL','pct_score_1_2']:.2f}%", f"late orders {lowrev.loc['late','pct_score_1_2']:.2f}% vs on time {lowrev.loc['on time or early','pct_score_1_2']:.2f}%; G-05 expects about 12.24%", "REAL"),
        ("KPI-06 First-attempt delivery rate", f"{fa.loc['ALL','first_attempt_pct']:.2f}%", "monitor", "SIMULATED"),
    ]
    tile_html = "".join(
        f'<div class="tile"><small>{a}</small><div class="n">{b}</div><small>{c}</small><span class="tag">{d}</span></div>' for a, b, c, d in tiles)

    f1 = go.Figure()
    f1.add_bar(x=m.month, y=m.late_pct, name="Late rate %", marker_color=[RED if o else BLUE for o in m.over_ceiling])
    f1.add_hline(y=8.0, line_dash="dash", line_color=GREY, annotation_text="ceiling 8.0%")
    layout(f1, "KPI-01 / KPI-02 Late % by purchase month (OTD = 100 - late %; REAL, Olist)")
    f1.update_yaxes(title="late %")

    st = reg[(reg.level == "state")].sort_values(["late_pct", "key"], ascending=[False, True])
    f2 = go.Figure(go.Bar(x=st.key, y=st.late_pct, marker_color=[ORANGE if k in ("MA", "BA", "CE", "PE", "PI", "RN", "PB", "AL", "SE") else BLUE for k in st.key],
                          customdata=st.late_orders, hovertemplate="%{x}: %{y:.2f}% (%{customdata} late orders)<extra></extra>"))
    layout(f2, "KPI-03 Late rate by customer state, 2018-01..08 (REAL; orange = Northeast)")
    f2.update_yaxes(title="late %")

    f3 = go.Figure()
    for cid, g in sc.sort_values(["carrier_name", "region"]).groupby("carrier_name"):
        f3.add_bar(x=g.region, y=g.late_pct, name=cid)
    layout(f3, "KPI-11 Carrier late rate within destination region, n at least 300 (SIMULATED carriers)")
    f3.update_layout(barmode="group")
    f3.update_yaxes(title="late %")

    ex = exc[exc.exception_type != "ALL_EXCL_LOST"].sort_values(["exceptions", "exception_type"], ascending=[False, True])
    f4 = go.Figure()
    f4.add_bar(x=ex.exception_type, y=ex.exceptions, name="Exceptions", marker_color=BLUE)
    f4.add_scatter(x=ex.exception_type, y=ex.pct_detected_after_24h, name="% detected after 24 h", yaxis="y2", mode="lines+markers", line=dict(color=ORANGE))
    layout(f4, "KPI-07 Exceptions by type and share detected after 24 h (SIMULATED)")
    f4.update_layout(yaxis2=dict(overlaying="y", side="right", title="% after 24 h", range=[0, 100]))
    f4.update_yaxes(title="count", selector=dict(overlaying=None))

    figs = [f1, f2, f3, f4]
    divs = []
    for i, f in enumerate(figs):
        divs.append(f.to_html(full_html=False, include_plotlyjs="cdn" if i == 0 else False, div_id=f"fig{i+1}"))

    built = dt.datetime.fromtimestamp(WH.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Control Tower KPI dashboard (baseline)</title>
<style>body{{font-family:Arial,sans-serif;margin:0;background:#f4f5f7;color:#222}}.w{{max-width:1180px;margin:0 auto;padding:16px}}
h1{{font-size:20px;margin:6px 0}}.row{{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:12px}}
.tile{{background:#fff;border:1px solid #ccd;border-radius:6px;padding:10px 14px;flex:1;min-width:230px}}.tile .n{{font-size:26px;font-weight:bold;color:#2a6fb0}}
.tile small{{display:block;color:#555}}.tag{{font-size:11px;border:1px solid #889;border-radius:8px;padding:0 6px;color:#445}}
.card{{background:#fff;border:1px solid #ccd;border-radius:6px;margin-bottom:12px;padding:6px}}.half{{flex:1;min-width:480px}}
footer{{font-size:12px;color:#555;margin:14px 0}}</style></head><body><div class="w">
<h1>Atlas Fulfillment Control Tower: KPI dashboard, baseline before go-live</h1>
<p>Baseline vs target. REAL = Olist public data (orders 2017-01..2018-08). SIMULATED = synthetic layer (carriers, tickets, exceptions); it shows design consistency, not operations.</p>
<div class="row">{tile_html}</div>
<div class="card">{divs[0]}</div>
<div class="row"><div class="card half">{divs[1]}</div><div class="card half">{divs[3]}</div></div>
<div class="card">{divs[2]}</div>
<footer>Sources: deliverables/09-kpi/sql/views.sql on data/warehouse.duckdb (schemas raw and syn); definitions in deliverables/09-kpi/kpi-definitions.md; baseline reconciled to deliverables/04-analysis/analysis-report.md.
Late = delivered date after estimated date, day level (D-006). Seller late handover: late rate {sel.loc[True,'late_pct']:.2f}% vs {sel.loc[False,'late_pct']:.2f}% (association, not causation, D-041). Review score late vs on time: {rev.loc['late','avg_score']:.2f} vs {rev.loc['on time or early','avg_score']:.2f}.
Warehouse snapshot built: {built} (the data snapshot time is shown instead of the run time so that the same data always produces the same file). Build: python src/dashboard/build_dashboard.py.</footer></div></body></html>"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"dashboard written: {OUT} ({OUT.stat().st_size} bytes); months over ceiling={over}; late window={win.loc['window 2018-01..08','late_pct']}")


if __name__ == "__main__":
    main()

"""T12: build low-fidelity HTML wireframes (static, one file per screen, no external libraries).

Sample values come from data/samples/*.csv (SIMULATED synthetic layer, seed 42) and from
deliverables/04-analysis/results/*.csv (REAL Olist aggregates, SIMULATED carriers). Run from repo root:
    python src/design/build_wireframes.py
Output: deliverables/07-design/wireframes/*.html
"""
import html
import os
import pandas as pd

OUT = os.environ.get("WF_OUT", "deliverables/07-design/wireframes")
os.makedirs(OUT, exist_ok=True)
S = "data/samples/"
R = "deliverables/04-analysis/results/"
sh = pd.read_csv(S + "shipment.csv")
ev = pd.read_csv(S + "shipment_event.csv")
ex = pd.read_csv(S + "delivery_exception.csv")
car = pd.read_csv(S + "carrier.csv")
hub = pd.read_csv(S + "hub.csv")
tk = pd.read_csv(S + "support_ticket.csv")
cnames = dict(zip(car.carrier_id, car.carrier_name))
reg = pd.read_csv(R + "12_late_volume_by_region.csv")
perf = pd.read_csv(R + "08_carrier_performance.csv")
otd = pd.read_csv(R + "01_otd_by_month.csv")
pri = pd.read_csv(R + "14_priority_states_spike_split.csv")
e = html.escape

CSS = """
*{box-sizing:border-box}body{font-family:Arial,Helvetica,sans-serif;margin:0;background:#e9e9e9;color:#333;font-size:13px}
.frame{max-width:1180px;margin:12px auto;background:#fff;border:1px solid #999}
.top{background:#555;color:#fff;padding:8px 14px;display:flex;justify-content:space-between}
.nav{background:#ccc;padding:6px 14px;font-size:12px}.nav span{margin-right:14px;color:#444}.nav b{color:#000}
.main{padding:14px}.row{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:12px}
.tile{border:1px solid #999;background:#f3f3f3;padding:10px 12px;min-width:170px;flex:1}.tile .n{font-size:24px;font-weight:bold}
.tile small{color:#666}.bad{background:#ddd;border-color:#555}
table{border-collapse:collapse;width:100%;margin-bottom:12px}th,td{border:1px solid #aaa;padding:5px 7px;text-align:left}
th{background:#ddd}.pill{border:1px solid #666;padding:1px 6px;border-radius:9px;font-size:11px;background:#eee}
.p1{background:#999;color:#fff}.p2{background:#bbb}.p3{background:#e5e5e5}
.btn{display:inline-block;border:1px solid #444;background:#ddd;padding:5px 12px;margin-right:6px}
.btn.pri{background:#555;color:#fff}.box{border:1px dashed #888;padding:10px;margin-bottom:12px;background:#fafafa}
.input{display:inline-block;border:1px solid #888;background:#fff;min-width:160px;padding:4px 6px;color:#777}
.bar{display:inline-block;background:#777;height:12px;vertical-align:middle}.bar2{display:inline-block;background:#ccc;height:12px;vertical-align:middle}
.ann{border-top:3px solid #555;background:#f7f7e0;padding:10px 14px;font-size:12px}.ann h4{margin:0 0 6px}
.ann ul{margin:4px 0 0 18px;padding:0}.lbl{color:#555;font-size:11px;display:block;margin-bottom:2px}
.timeline{border-left:3px solid #777;margin-left:8px;padding-left:12px}.timeline div{margin-bottom:8px}
.mobile{max-width:380px}.warn{border:1px solid #555;background:#ddd;padding:6px 10px;margin-bottom:10px}
.two{display:flex;gap:12px}.two>div{flex:1}
"""

SCREENS = []


def page(scr, title, persona, us, notes, body, mobile=False, nav="Overview"):
    navs = ["Overview", "Shipments", "Exceptions", "Seller list", "Lanes", "Carriers", "Notifications", "Admin"]
    nv = "".join(f"<span>{('<b>' + n + '</b>') if n == nav else n}</span>" for n in navs)
    nav_html = f'<div class="nav">{nv}</div>' if nav else ""
    cls = "frame mobile" if mobile else "frame"
    notes_html = "".join(f"<li>{e(n)}</li>" for n in notes)
    doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{scr} {e(title)} (wireframe)</title><style>{CSS}</style></head>
<body><div class="{cls}">
<div class="top"><span>Atlas Control Tower (WIREFRAME, low-fidelity)</span><span>{scr}</span></div>
{nav_html}
<div class="main"><h3>{e(title)}</h3>{body}</div>
<div class="ann"><h4>Annotation {scr}</h4>
<div><b>SCR-ID:</b> {scr} &nbsp; <b>Persona:</b> {e(persona)} &nbsp; <b>Related:</b> {e(us)}</div>
<div><b>Behaviour notes:</b><ul>{notes_html}</ul></div>
<div style="margin-top:6px;color:#666">Values read from data/samples (2016 to 2018, SIMULATED synthetic layer) and deliverables/04-analysis/results (real Olist aggregates). Values marked "(example)" or ids starting S-EX are illustrative values written by the BA, not read from any file. It is not live operations data. <a href="index.html">Back to index</a></div>
</div></div></body></html>"""
    with open(f"{OUT}/{scr}.html", "w", encoding="utf-8") as f:
        f.write(doc)
    SCREENS.append((scr, title, persona, us))


def tbl(headers, rows):
    h = "".join(f"<th>{e(str(x))}</th>" for x in headers)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><tr>{h}</tr>{b}</table>"


def pill(t, c=""):
    return f'<span class="pill {c}">{e(t)}</span>'


# ---------- SCR-01 Overview ----------
spike = otd[otd.spike_month.astype(str) == "True"]
last = otd.tail(8)
bars = "".join(
    f"<tr><td>{r.month}</td><td><span class='bar' style='width:{max(4, r.late_pct*14):.0f}px'></span> {r.late_pct:.2f}%</td>"
    f"<td>{pill('over 8.0%','p1') if r.spike_month else ''}</td></tr>"
    for r in last.itertuples()
)
sel = pri[pri.key.isin(["MA", "CE", "RJ", "SP"])] if "key" in pri.columns else pri.head(4)
reg_rows = "".join(
    f"<tr><td>{r.key}</td><td>{int(r.delivered_orders):,}</td><td>{int(r.late_orders):,}</td><td>{r.late_pct:.2f}%</td></tr>"
    for r in reg[reg.level == "region"].itertuples()
)
body = f"""
<div class="warn"><b>Alert:</b> month-to-date late rate by delivery month passed 8.0% with at least 300 delivered orders (BRL-011). Escalation level 1 pending on 3 exceptions (example, BRL-006). <a href="SCR-04.html">Open queue</a></div>
<div class="row">
<div class="tile bad"><small>Late rate this delivery month (MTD)</small><div class="n">9.00%</div><small>ceiling 8.0%; 1,000 delivered, 90 late (example)</small></div>
<div class="tile"><small>AT_RISK shipments</small><div class="n">128</div><small>(example)</small></div>
<div class="tile"><small>Open exceptions (P1 / P2 / P3)</small><div class="n">4 / 9 / 17</div><small>(example)</small></div>
<div class="tile"><small>Seller late handover today</small><div class="n">38</div><small>(example) <a href="SCR-09.html">list</a></small></div>
<div class="tile"><small>Carrier data freshness</small><div class="n">1 stale</div><small>C04 no event for 41 min (NFR-015)</small></div>
</div>
<div class="two"><div><span class="lbl">Late rate by purchase month, ceiling 8.0% (real Olist, src: 01_otd_by_month.csv)</span>
<table><tr><th>Month</th><th>Late rate</th><th>Spike</th></tr>{bars}</table></div>
<div><span class="lbl">Late orders by region, 2018-01..08 (real, src: 12_late_volume_by_region.csv)</span>
<table><tr><th>Region</th><th>Delivered</th><th>Late</th><th>Rate</th></tr>{reg_rows}</table>
<a class="btn" href="SCR-10.html">Open lane report</a></div></div>
<span class="lbl">AT_RISK shipments: not delivered and not past the promised date (BRL-002). Row S0000235 is read from data/samples; rows S-EX are illustrative.</span>
{tbl(["Shipment","Carrier","Destination hub","Promised","SLA","Reason"],
 [[ "S0000235", "Delta Norte (C04)", "H03", "2018-09-18", pill("AT_RISK","p2"), "THRESHOLD"],
  ["S-EX-01", "Delta Norte (C04)", "H06", "2018-09-20", pill("AT_RISK","p2"), "OPEN_EXCEPTION"],
  ["S-EX-02", "Cruzeiro Log (C02)", "H02", "2018-09-19", pill("AT_RISK","p2"), "THRESHOLD"]])}
<span class="lbl">Delivered late (LATE) and lost shipments are not AT_RISK; they appear in SCR-02 with their own status.</span>
<div class="box"><span class="lbl">Peak-month playbook (US-013, DEF-003): <a href="#">Open playbook</a> (document, Phase 1a)</span>
<span class="lbl">Decision record for alert CA-0007 (example): action chosen by the Head of Transportation, with the reason, time and author</span>
{tbl(["Alert","Action","Reason","Decided by","Decided at"],
 [["CA-0007","REROUTE_WITHIN_REGION","Northeast volume spike (example)","Fernanda Costa (SIMULATED)","2027-11-18 14:05"],
  ["CA-0008","(no decision yet)","","",""]])}
<span class="input">Action: REROUTE_WITHIN_REGION / ADD_STAFFING / EARLY_NOTIFY / MONITOR_ONLY</span> <span class="input">Reason (required)</span> <span class="btn pri">Record decision</span></div>
"""
page("SCR-01", "Control Tower overview", "COO (Ricardo), Operator (Gabriel), Hub Ops Manager (Paulo)",
     "US-009, US-010, US-013, US-014, US-017",
     ["Tiles refresh at least every 15 minutes (NFR-003); month-to-date rate recomputed daily at 06:00 America/Sao_Paulo and alert sent before 09:00 (BRL-011, US-010).",
      "Month-to-date tile uses delivery-month cohort; the purchase-month cohort bars are the G-01 KPI (D-045). Months under 300 delivered orders show a small-sample label.",
      "Stale carrier banner appears after 30 minutes without an event (NFR-015). Escalation banner links to SCR-04.",
      "Playbook panel: the link opens the playbook; Record decision needs an action and a reason and is audit logged (US-013 AC-2, FR-014). One decision per alert."],
     body)

# ---------- SCR-02 Shipment search ----------
rows = []
for r in sh.head(8).itertuples():
    st = "LATE" if r.is_late is True or str(r.is_late) == "True" else ("AT_RISK" if r.status == "IN_TRANSIT" else "ON_TRACK")
    rows.append([f'<a href="SCR-03.html">{r.shipment_id}</a>', r.order_id[:10] + "...", "TRK-" + r.shipment_id[1:] + " (ex.)", cnames.get(r.carrier_id, r.carrier_id), r.status, pill(st, "p1" if st == "LATE" else "p2" if st == "AT_RISK" else ""), r.promised_at])
body = f"""
<div class="box"><span class="lbl">Search by order id or carrier tracking id</span>
<span class="input">order id or tracking id</span> <span class="input">SLA status: any</span> <span class="input">Carrier: any</span> <span class="btn pri">Search</span></div>
{tbl(["Shipment","Order","Tracking ref (carrier_tracking_ref)","Carrier","Status","SLA status","Promised (local date)"], rows)}
<span class="lbl">Showing {len(rows)} of {len(sh)} sample shipments; the product pages 50 per page</span>
<div class="box">No match state: "No shipment matches this id. Check the id." (MSG-02)</div>"""
page("SCR-02", "Shipment search and list", "Customer Service Agent (Larissa)", "US-002, US-020",
     ["Result in 3 seconds at p95 for 20 concurrent users (NFR-002).",
      "Order with several sellers shows one row per item and the worst SLA status on the order row (BRL-017).",
      "Customer name and contact are not shown on this list (role-based, NFR-007)."], body, nav="Shipments")

# ---------- SCR-03 Shipment detail ----------
sid = "S0000200"
evs = ev[ev.shipment_id == sid].sort_values("sequence_no")
srow = sh[sh.shipment_id == sid].iloc[0]
tl = "".join(f"<div><b>{r.event_type}</b> {r.event_at} <span class='pill'>{r.source}</span> {('hub ' + str(r.hub_id)) if isinstance(r.hub_id, str) else ''}</div>" for r in evs.itertuples())
body = f"""
<div class="row"><div class="tile"><small>Shipment</small><div class="n">{sid}</div><small>order {srow.order_id[:12]}...</small></div>
<div class="tile"><small>Status</small><div class="n">{srow.status}</div><small>carrier {cnames.get(srow.carrier_id, srow.carrier_id)}</small></div>
<div class="tile"><small>SLA status</small><div class="n">ON_TRACK</div><small>delivered {srow.delivered_at}</small></div>
<div class="tile"><small>Promised (local date)</small><div class="n">{srow.promised_at}</div><small>BRL-001: late if delivered date is after promised date</small></div></div>
<div class="two"><div><span class="lbl">Timeline (chronological, source shown)</span><div class="timeline">{tl}</div></div>
<div><span class="lbl">Open items</span><div class="box">Exceptions: none<br>Seller late flag: no<br>Data quality flag: NONE</div>
<span class="btn pri">Send level 1 notification</span><span class="btn">Open exception</span></div></div>"""
page("SCR-03", "Shipment detail and timeline", "Customer Service Agent (Larissa), Operator (Gabriel)", "US-001, US-020, US-011",
     ["All events from all sources appear in one timeline with the standard event type and the source (CARRIER_API, CARRIER_FILE, HUB_SCAN, MANUAL).",
      "Times are shown in America/Sao_Paulo (BRL-012); sample times are the stored sample values.",
      "Events with out-of-order timestamps show a DQ flag and are excluded from KPIs (BRL-016)."], body, nav="Shipments")

# ---------- SCR-04 Exception queue ----------
pr = {"LOST": "P1", "DAMAGED": "P2", "MISROUTED": "P2"}
rows = []
due_ex = ["overdue 3h", "1h", "5h", "9h", "20h", "30h", "12h", "40h", "2h", "26h"]
for i, r in enumerate(ex.sort_values("exception_type").head(10).itertuples()):
    p = pr.get(r.exception_type, "P3")
    over = due_ex[i].startswith("overdue")
    rows.append([f'<a href="SCR-05.html">{r.exception_id}</a>', r.shipment_id, r.exception_type, pill(p, p.lower()),
                 "unassigned" if r.exception_id[-1] in "02468" else "Gabriel", due_ex[i],
                 "1 (to Hub Ops Manager)" if over else "0", str(r.detection_lag_hours) + " h"])
body = f"""
<div class="box"><span class="lbl">Filters</span><span class="input">Hub: all</span> <span class="input">Carrier: all</span> <span class="input">Region: all</span> <span class="input">Owner: any</span> <span class="input">Unassigned only</span></div>
{tbl(["Exception","Shipment","Type","Priority","Owner","Due in (working hours)","Escalation level","Detection lag"], rows)}
<div class="warn">First row is overdue: escalated to level 1 (MSG-06). Owner, due and escalation values are illustrative; id, type and detection lag are read from data/samples.</div>
<span class="lbl">Ranked by priority, then nearest due time (BRL-005, BRL-006). Overdue rows show the escalation level.</span>"""
page("SCR-04", "Exception queue", "Operator (Gabriel), Hub Ops Manager (Paulo)", "US-014, US-015, US-016, US-017",
     ["Open exceptions ranked P1 then P2 then P3, then by nearest due time; due time counts working hours only (BRL-013).",
      "NO_SCAN exceptions are created automatically when a stage threshold is exceeded (BRL-003, US-016).",
      "Overdue exceptions show escalation level 1 or 2 and the recipient (BRL-006, US-017)."], body, nav="Exceptions")

# ---------- SCR-05 Exception detail ----------
x = ex[ex.exception_type == "MISROUTED"].iloc[0]
xev = ev[ev.shipment_id == x.shipment_id].sort_values("sequence_no")
xev = xev[xev.event_at <= x.detected_at]
xtl = "".join(f"<div><b>{r.event_type}</b> {r.event_at} <span class='pill'>{r.source}</span></div>" for r in xev.itertuples())
xtl += f"<div><b>Exception {x.exception_type}</b> occurred {x.occurred_at}, detected {x.detected_at}</div>"
t0 = pd.Timestamp(x.detected_at)
hist = [[str((t0 + pd.Timedelta(minutes=m)).floor("min")), who, act] for m, who, act in [(25, "Gabriel", "ASSIGN"), (50, "Gabriel", "CONTACT_CARRIER")]]
body = f"""
<div class="row"><div class="tile"><small>Exception</small><div class="n">{x.exception_id}</div><small>{x.exception_type}, shipment {x.shipment_id}</small></div>
<div class="tile"><small>Priority / status</small><div class="n">P2 / IN_PROGRESS</div><small>owner Gabriel; escalation level 0 (illustrative)</small></div>
<div class="tile"><small>Detected</small><div class="n">{x.detection_lag_hours} h</div><small>after occurrence ({x.occurred_at})</small></div></div>
<div class="two"><div><span class="lbl">Actions</span>
<div class="box"><span class="btn">Assign to me</span><span class="btn">Contact carrier</span><span class="btn">Schedule reattempt</span>
<span class="btn">Propose reroute</span><span class="btn">Decide return</span><span class="btn">Resolve</span><span class="btn pri">Close</span></div>
<div class="box">Delivery attempts: not applicable to a MISROUTED exception. For DELIVERY_ATTEMPT_FAILED the screen shows "n of 2 failed" and a third attempt needs approval (BRL-004, MSG-05).</div>
<div class="box"><b>Reroute proposal (awaiting Head of Transportation)</b><br>Proposed carrier: Cruzeiro Log (C02) (example)<br><span class="btn pri">Approve</span><span class="btn">Reject (reason required)</span></div></div>
<div><span class="lbl">Shipment timeline up to detection (from data/samples)</span><div class="timeline">{xtl}</div>
<span class="lbl">Action history (illustrative times)</span>{tbl(["When","Who","Action"], hist)}</div></div>"""
page("SCR-05", "Exception detail and resolution", "Operator (Gabriel), Hub Ops Manager (Paulo), Head of Transportation (Fernanda)",
     "US-015, US-017, US-018, US-019",
     ["Reroute approval is available only to the Head of Transportation role (BRL-007).",
      "A third delivery attempt is blocked without approval; after the second failed attempt Hub Ops decides return (BRL-004, BRL-007).",
      "Every action writes the audit log with old and new value (NFR-009)."], body, nav="Exceptions")

# ---------- SCR-06 Carrier scorecard ----------
rows = []
for r in perf[perf.region == "ALL"].itertuples():
    if r.carrier_id == "ALL":
        continue
    rows.append([r.carrier_name + f" ({r.carrier_id})", f"{int(r.delivered):,}", f"{r.otd_pct:.2f}%", f"{r.late_pct:.2f}%", f"{r.first_attempt_success_pct:.2f}%"])
ne = perf[(perf.region == "Northeast")]
nrows = [[f"{r.carrier_name} ({r.carrier_id})", f"{int(r.delivered):,}", f"{r.late_pct:.2f}%"] if r.delivered >= 30 else [f"{r.carrier_name} ({r.carrier_id})", str(int(r.delivered)), "insufficient sample"] for r in ne.itertuples()]
body = f"""
<div class="warn">SIMULATED carriers and results. Compare carriers only within the same region or state, with the shipment count (BRL-014).</div>
<span class="lbl">All regions (src: 08_carrier_performance.csv, SIMULATED)</span>{tbl(["Carrier","Shipments","OTD","Late","First-attempt success"], rows)}
<span class="lbl">Northeast only (cells under 30 shipments are not ranked)</span>{tbl(["Carrier","Shipments","Late rate"], nrows)}
<div class="box"><span class="btn pri">Send warning with evidence</span><span class="btn">Open carrier responses</span> A penalty can only be recorded after Finance approval (BRL-015).</div>"""
page("SCR-06", "Carrier scorecard", "Carrier Relationship Manager (Renata)", "US-025, US-026, US-027",
     ["Cells with fewer than 30 shipments show 'insufficient sample' and are not ranked (BRL-014).",
      "Warning gives the carrier 5 working days to respond, then 'no response' is recorded (BRL-015).",
      "Carrier users see only their own scorecard and shipments (NFR-007)."], body, nav="Carriers")

# ---------- SCR-07 Rule configuration ----------
body = f"""
<div class="box"><b>Tab: Rule parameters</b> | Status mapping | History</div>
{tbl(["Rule","Parameter","Current","Range","Source","Effective from"],[
["BRL-003 NO_SCAN","Hours after PICKED_UP","72","12 to 336","p95 of stage gap (SIMULATED)","2027-03-29"],
["BRL-003 NO_SCAN","Hours after HUB_IN","60","12 to 336","p95 of stage gap (SIMULATED)","2027-03-29"],
["BRL-006 Escalation","P1 due (working hours)","4","1 to 24","assumption D-044","2027-03-29"],
["BRL-009 Notification","Max per shipment","2","1 to 4","assumption D-044","2027-03-29"],
["BRL-011 Ceiling","Late-rate ceiling","8.0 %","1 to 20","G-01","2027-03-29"]])}
<div class="two"><div class="box"><b>Edit parameter</b><br><span class="lbl">New value</span><span class="input">60</span><br><span class="lbl">Reason (required)</span><span class="input">tune after pilot</span><br>
<span class="btn">Simulate on last 30 days</span><span class="btn pri">Submit for approval</span></div>
<div class="box"><b>Simulation result (example)</b><br>Exceptions that would change: +14 NO_SCAN in 30 days<br>Approver: Head of Transportation</div></div>
<div class="box"><b>Status mapping queue</b> (US-005): 2 unmapped carrier codes waiting. {tbl(["Carrier","Code","Seen","Map to"],[["C04","ENTRADA_FILIAL","7","(select event type)"],["C03","RETIDO","2","(select event type)"]])}</div>"""
page("SCR-07", "SLA and alert rule configuration, status mapping", "System Administrator, Head of Transportation (approver)", "US-005, US-032",
     ["Out-of-range values are rejected with the permitted range (MSG-07).",
      "Changes to thresholds or due times need approval and write the old and new value to the audit log (FR-036, NFR-009).",
      "The status mapping tab lists carrier codes without a mapping and notifies the Administrator within 15 minutes (US-005 AC-2)."], body, nav="Admin")

# ---------- SCR-08 Customer tracking (mobile) ----------
c = sh[sh.shipment_id == "S0000235"].iloc[0]
ce = ev[ev.shipment_id == "S0000235"].sort_values("sequence_no")
lab = {"PICKED_UP": "Picked up", "HUB_IN": "At hub", "HUB_OUT": "Left hub", "LINEHAUL_DEPART": "On the way to your city",
       "ARRIVED_DEST_HUB": "Arrived at your city hub", "OUT_FOR_DELIVERY": "Out for delivery"}
ctl = "".join(f"<div><b>{lab[r.event_type]}</b> {pd.Timestamp(r.event_at).strftime('%d %b %H:%M')}</div>" for r in ce.itertuples())
body = f"""
<div class="box"><b>Order {c.order_id[:8]}...</b><br>Status: Out for delivery<br>Expected delivery: {pd.Timestamp(c.promised_at).strftime('%d %b %Y')}</div>
<div class="warn">Your order may be delayed. We are monitoring it and will tell you if the date changes.</div>
<div class="timeline">{ctl}</div>
<span class="btn pri">Contact support</span>
<div class="box" style="margin-top:10px">Message sent only with an approved legal basis; shows first name, order id, status and new date (BRL-019). Customer pages show no internal menu.</div>"""
page("SCR-08", "Customer tracking page (mobile)", "End Customer (Mariana)", "US-021, US-022, US-024",
     ["Level 1 message wording: 'may be delayed'; level 2: 'will be delayed' (BRL-008). Language pt-BR in the real product (NFR-013); English here for review.",
      "No personal data beyond the allowed fields (BRL-019, NFR-008).",
      "This screen is optional for R1 (Should); US-024 (Must) only gates whether any notification may be sent. If the date changes, the expected date shows the new value and the original date stays visible (BRL-020)."], body, mobile=True, nav=None)

# ---------- SCR-09 Seller late list ----------
body = f"""
<div class="box"><span class="lbl">Orders past the seller handover deadline without a pickup event (BRL-010), grouped by seller</span></div>
{tbl(["Seller","Orders","Oldest overdue","Contact result","Action"],[
["3442f895...","3","2 days","not contacted","<span class='btn'>Log contact</span>"],
["8648b1e8...","2","1 day","appointment set","<span class='btn'>Log contact</span>"],
["974cf2cb...","1","4 hours","not contacted","<span class='btn'>Log contact</span>"]])}
<div class="box">Flag is a supporting signal only: precision 22.43%, recall 24.77% (rule R1, src: 11_early_warning_feasibility.csv). It does not make a shipment AT_RISK by itself (BRL-002).</div>
<div class="box">Orders with no handover deadline are excluded and counted in the weekly data-quality report (UC-08 E1).</div>"""
page("SCR-09", "Seller late handover list", "Seller Success Manager (Beatriz)", "US-006",
     ["List built at the start of each working day and refreshed hourly; an order leaves the list within 15 minutes of a pickup event.",
      "Contact result is stored with time and user."], body, nav="Seller list")

# ---------- SCR-10 Lane report ----------
rows = []
for k in ["SP", "RJ", "MG", "BA", "MA", "CE", "PA"]:
    d = pri[pri.key == k] if "key" in pri.columns else pri.iloc[0:0]
    rr = reg[(reg.level == "state") & (reg.key == k)]
    if len(rr):
        rr = rr.iloc[0]
        rows.append([k, f"{int(rr.delivered_orders):,}", f"{int(rr.late_orders):,}", f"{rr.late_pct:.2f}%"])
body = f"""
<div class="box"><span class="lbl">Period</span><span class="input">2018-01 to 2018-08</span> <span class="btn pri">Apply</span></div>
<span class="lbl">Late rate and late order count by state (real, src: 12_late_volume_by_region.csv). Both are shown so a high rate on a small lane is not mistaken for a large problem.</span>
{tbl(["State","Delivered","Late orders","Late rate"], rows)}
<span class="lbl">Spike and non-spike split (real, src: 14_priority_states_spike_split.csv)</span>
{tbl(pri.columns.tolist()[:6], [[str(v) for v in r][:6] for r in pri.head(5).values.tolist()])}
<div class="box">States with fewer than 30 orders in the period show 'insufficient sample'.</div>"""
page("SCR-10", "Lane report: rate, count, spike split", "Head of Transportation (Fernanda), COO (Ricardo)", "US-029, US-030",
     ["Shows late rate, number of late orders, and late rates inside and outside spike months for each state (BRL-011).",
      "The promised-date gap report (US-030, Could) is a second tab; there is no function to change a promised date (BRL-020)."], body, nav="Lanes")

# ---------- SCR-11 Manual event entry ----------
body = f"""
<div class="box"><b>Standard form for carriers without a digital channel</b></div>
<div class="two"><div><span class="lbl">Carrier tracking id = shipment.carrier_tracking_ref (required)</span><span class="input">BR123456789C03</span><br><br>
<span class="lbl">Carrier status code (required)</span><span class="input">ENTRADA_FILIAL</span><br><br>
<span class="lbl">Event time (required, America/Sao_Paulo)</span><span class="input">2018-08-19 14:20</span><br><br>
<span class="lbl">Hub (required for hub events)</span><span class="input">H03</span><br><br><span class="btn pri">Save event</span><span class="btn">Cancel</span></div>
<div class="box">Saved events carry source MANUAL. If a required field is missing the form shows the field name (MSG-04).<br>Duplicate events are rejected (FR-006).</div></div>"""
page("SCR-11", "Manual event entry form", "Operator (Gabriel)", "US-004", ["Used only when the carrier has no digital channel (FR-004).",
     "No new free-text fields beyond a short note, to avoid adding data entry (F-12)."], body, nav="Shipments")

# ---------- SCR-12 Notifications ----------
body = f"""
<span class="lbl">Level 1 messages waiting for Customer Service approval (PENDING_APPROVAL, pilot period, BRL-008). S0000235 is read from data/samples; S-EX ids are illustrative.</span>
{tbl(["Notification","Shipment","Level","Reason","Action"],[
["N-2001","S0000235","1","AT_RISK for more than 24 hours","<span class='btn pri'>Approve</span><span class='btn'>Reject</span>"],
["N-2002","S-EX-01","1","AT_RISK for more than 24 hours","<span class='btn pri'>Approve</span><span class='btn'>Reject</span>"]])}
<span class="lbl">Log (illustrative)</span>
{tbl(["Notification","Shipment","Level","Status","Sent at"],[["N-1990","S-EX-03","2","SENT","08:02"],["N-1991","S-EX-04","1","CANCELLED (delivered first)","-"],["N-1992","S-EX-05","1","BLOCKED (legal basis revoked before sending)","-"]])}
<div class="box">Legal basis status: <b>APPROVED for the first channel (example; the real approval is still an open question, OQ-06)</b>. The gate is checked when a notification is created and again before sending. If the basis is missing or revoked, the notification is BLOCKED, nothing is sent and the attempt is logged (BRL-019, US-024). False-alarm report: notified shipments later delivered on time (US-023).</div>"""
page("SCR-12", "Notifications: approval queue, log, legal gate", "Customer Service Agent (Larissa), CS Lead (Camila), Legal / DPO", "US-021, US-022, US-023, US-024",
     ["Level 1 requires CS approval in the first 4 weeks; level 2 does not.", "Sending window 08:00 to 21:00 America/Sao_Paulo; at most 1 per level and 2 per shipment (BRL-009)."], body, nav="Notifications")

# ---------- SCR-13 KPI dictionary and audit ----------
n_dq = int((sh.data_quality_flag != "NONE").sum())
body = f"""
<div class="box"><b>KPI dictionary</b> (US-031): Late = delivered date is after estimated date, day level, America/Sao_Paulo (BRL-001, D-006).
Records with out-of-order timestamps are excluded from numerator and denominator: <b>{n_dq} of {len(sh)} sample shipments</b> carry a data quality flag.</div>
<span class="lbl">Audit log (immutable, NFR-009)</span>
{tbl(["When (UTC)","User","Entity","Action","Old","New"],[["2027-03-03 11:20","U-007","exception X-004512","ESCALATE","level 0","level 1"],["2027-03-03 09:05","U-021","alert_rule R-NOSCAN-PICKUP","UPDATE","72","60"]])}
<div class="box">Roles: Operator, Hub Ops Manager, CS, Carrier Manager, Executive, Admin, Finance, Legal, Carrier User. Executive sees no customer name or contact (NFR-007).</div>"""
page("SCR-13", "KPI dictionary, roles and audit log", "Data Analyst (Lucas), Legal / DPO, Admin", "US-031, US-033",
     ["No edit or delete control exists on the audit log (NFR-009).", "KPI dictionary shows the definition, time zone and source for each KPI (FR-029)."], body, nav="Admin")

# ---------- index ----------
items = "".join(f'<tr><td><a href="{s}.html">{s}</a></td><td>{e(t)}</td><td>{e(p)}</td><td>{e(u)}</td></tr>' for s, t, p, u in SCREENS)
idx = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Control Tower wireframes</title><style>{CSS}</style></head><body>
<div class="frame"><div class="top"><span>Atlas Control Tower wireframes (low-fidelity, SIMULATED data)</span><span>Index</span></div><div class="main">
<p>{len(SCREENS)} screens. Click a screen to open it. Sample values come from data/samples (SIMULATED) and from the Olist analysis results (real aggregates); none is live data.</p>
<table><tr><th>Screen</th><th>Title</th><th>Persona</th><th>Related user stories</th></tr>{items}</table>
<p>Screen inventory, field specifications and messages: <code>deliverables/07-design/ui-spec.md</code>. User flows: <code>deliverables/07-design/user-flows.md</code>.</p>
</div></div></body></html>"""
with open(f"{OUT}/index.html", "w", encoding="utf-8") as f:
    f.write(idx)
print("built", len(SCREENS), "screens")

"""T15: scripted walkthrough of the wireframes against the test cases of type Walkthrough-Wireframe.

A check passes when every required phrase is present in the text of the screen (style and tags removed, case-insensitive).
This shows that the DESIGN contains the element the acceptance criterion needs. It does not show that a running system behaves correctly.
Writes deliverables/10-uat/results/wireframe_walkthrough.csv (TC_ID, screens, required, missing, passed). Always exits 0.
    python src/uat/wireframe_walkthrough.py
"""
import csv
import os
import re
from pathlib import Path

ROOT = Path(os.environ.get("BA_ROOT", Path(__file__).resolve().parents[2]))
WF = ROOT / "deliverables" / "07-design" / "wireframes"
OUT = Path(os.environ.get("UAT_RESULTS", ROOT / "deliverables" / "10-uat" / "results"))

# TC -> list of (screen, [required phrases])
CHECKS = {
    "TC-020": [("SCR-02", ["order id or carrier tracking id", "MSG-02", "No shipment matches"])],
    "TC-021": [("SCR-03", ["Timeline (chronological, source shown)", "Promised (local date)", "BRL-001"])],
    "TC-022": [("SCR-11", ["Carrier tracking id = shipment.carrier_tracking_ref (required)", "Carrier status code (required)", "Event time (required", "MSG-04"])],
    "TC-023": [("SCR-04", ["Priority", "Owner", "Due in", "Escalation level", "Ranked by priority, then nearest due time"])],
    "TC-024": [("SCR-05", ["Assign to me"]), ("SCR-04", ["Due in (working hours)"])],
    "TC-025": [("SCR-05", ["Propose reroute", "Approve", "Reject (reason required)"])],
    "TC-026": [("SCR-01", ["ceiling 8.0%", "purchase month", "small-sample label", "delivery-month cohort"])],
    "TC-027": [("SCR-01", ["at least 300 delivered orders", "06:00", "before 09:00", "Open queue"])],
    "TC-028": [("SCR-10", ["Late rate", "spike"])],
    "TC-029": [("SCR-09", ["seller", "Contact result"])],
    "TC-030": [("SCR-12", ["Approve", "Legal basis status", "BLOCKED"])],
    "TC-031": [("SCR-13", ["KPI dictionary", "D-006", "America/Sao_Paulo"])],
    "TC-032": [("SCR-13", ["Executive sees no customer name", "No edit or delete control"])],
    "TC-033": [("SCR-07", ["Approve", "range", "reason"])],
    "TC-034": [("SCR-01", ["playbook"])],
    "TC-035": [("SCR-12", ["False-alarm report"])],
}


def text(scr):
    h = (WF / f"{scr}.html").read_text(encoding="utf-8")
    h = re.sub(r"<style.*?</style>", " ", h, flags=re.S)
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", h).lower()


def main():
    cache = {}
    rows = []
    for tc, parts in CHECKS.items():
        missing, req, scr_list = [], 0, []
        for scr, phrases in parts:
            scr_list.append(scr)
            t = cache.setdefault(scr, text(scr))
            for p in phrases:
                req += 1
                if p.lower() not in t:
                    missing.append(f"{scr}: {p}")
        rows.append([tc, ";".join(scr_list), req, " | ".join(missing), not missing])
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "wireframe_walkthrough.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["TC_ID", "screens", "phrases_required", "missing", "passed"])
        w.writerows(rows)
    bad = [r for r in rows if not r[4]]
    print(f"walkthrough checks: {len(rows)}, passed: {len(rows) - len(bad)}, failed: {[r[0] for r in bad]}")


if __name__ == "__main__":
    main()

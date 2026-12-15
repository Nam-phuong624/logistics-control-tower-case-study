"""Tests for the UAT outputs (T15), the traceability matrix and the OpenAPI contract (T11, T16).
They read committed deliverables and do not need the warehouse."""
import csv
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
UAT = ROOT / "deliverables" / "10-uat"


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def test_traceability_matrix_is_consistent():
    r = subprocess.run([sys.executable, "scripts/trace_check.py", "--require-tests"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout
    assert "TRACE_OK" in r.stdout


def test_test_cases_are_unique_and_complete():
    tcs = rows(UAT / "test-cases.csv")
    ids = [t["TC_ID"] for t in tcs]
    assert len(ids) == len(set(ids)) >= 50
    for t in tcs:
        assert t["Expected Result"].strip() and t["Steps"].strip(), t["TC_ID"]
        assert t["Execution"] in {"Executed-Data", "Walkthrough-Wireframe", "Not executable - no build"}


def test_rule_checks_only_report_known_findings():
    res = rows(UAT / "results" / "rule_checks.csv")
    failed = {r["TC_ID"] for r in res if r["passed"] != "True"}
    assert failed <= {"TC-007"}, failed  # TC-007 is DEF-001 (NO_SCAN volume above the assumed capacity)


def test_wireframe_walkthrough_passes():
    res = rows(UAT / "results" / "wireframe_walkthrough.csv")
    assert res and all(r["passed"] == "True" for r in res), [r["TC_ID"] for r in res if r["passed"] != "True"]


def test_every_defect_points_to_a_test_case():
    tc = {t["TC_ID"] for t in rows(UAT / "test-cases.csv")}
    for d in rows(UAT / "defect-log.csv"):
        assert d["TC_ID"] in tc and d["Status"] in {"Open", "Fixed"}, d["Defect_ID"]


def test_deferred_change_request_is_in_the_rtm():
    deferred = [r for r in rows(ROOT / "deliverables" / "08-delivery" / "rtm.csv") if "CR-001" in r["Status"]]
    assert deferred and all(r["Status"].startswith("Deferred") for r in deferred)


def test_openapi_contract_loads_and_has_public_paths():
    d = yaml.safe_load((ROOT / "deliverables" / "07-design" / "api" / "openapi.yaml").read_text(encoding="utf-8"))
    assert str(d["openapi"]).startswith("3")
    assert "/public/tracking/{token}" in d["paths"] and "/public/tracking/{token}/reschedule" in d["paths"]

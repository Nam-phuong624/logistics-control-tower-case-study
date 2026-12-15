#!/usr/bin/env python3
"""Requirements traceability checker (PROTECTED FILE).

  python scripts/trace_check.py                  # BR/US/PP/UC/FR coverage
  python scripts/trace_check.py --require-tests  # + every active RTM row has existing TC
Prints TRACE_OK or TRACE_FAIL.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "deliverables"
FILES = {
    "brd": D / "06-requirements" / "brd.md",
    "stories": D / "06-requirements" / "user-stories.md",
    "usecases": D / "06-requirements" / "use-cases.md",
    "srs": D / "07-design" / "srs.md",
    "pain": D / "03-as-is" / "pain-points.md",
    "rtm": D / "08-delivery" / "rtm.csv",
    "tests": D / "10-uat" / "test-cases.csv",
}
EXEMPT = {"deferred", "out of scope", "rejected", "won't", "wont"}


def ids(path, pattern):
    if not path.exists():
        return set()
    return set(re.findall(pattern, path.read_text(encoding="utf-8", errors="replace")))


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.DictReader(f)]


def cell_ids(row, col, pattern):
    return set(re.findall(pattern, (row.get(col) or "")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--require-tests", action="store_true")
    a = ap.parse_args()
    errs = []
    for k in ("brd", "stories", "pain", "rtm"):
        if not FILES[k].exists():
            errs.append(f"missing {FILES[k].relative_to(ROOT)}")
    if errs:
        print("\n".join(errs)); print("TRACE_FAIL"); sys.exit(1)

    br = ids(FILES["brd"], r"BR-\d{3}")
    us = ids(FILES["stories"], r"US-\d{3}")
    pp = ids(FILES["pain"], r"PP-\d{2}")
    uc = ids(FILES["usecases"], r"UC-\d{2}")
    fr = ids(FILES["srs"], r"FR-\d{3}")
    rows = read_csv(FILES["rtm"])

    rtm_br, rtm_us, rtm_pp = set(), set(), set()
    for i, r in enumerate(rows, start=2):
        rb, ru = cell_ids(r, "BR_ID", r"BR-\d{3}"), cell_ids(r, "US_ID", r"US-\d{3}")
        rtm_br |= rb; rtm_us |= ru; rtm_pp |= cell_ids(r, "PP_ID", r"PP-\d{2}")
        if not rb:
            errs.append(f"rtm line {i}: empty BR_ID")
        for x in rb - br: errs.append(f"rtm line {i}: {x} not defined in brd.md")
        for x in ru - us: errs.append(f"rtm line {i}: {x} not defined in user-stories.md")
        if uc:
            for x in cell_ids(r, "UC_ID", r"UC-\d{2}") - uc: errs.append(f"rtm line {i}: {x} not in use-cases.md")
        if fr:
            for x in cell_ids(r, "FR_ID", r"FR-\d{3}") - fr: errs.append(f"rtm line {i}: {x} not in srs.md")

    for x in sorted(br - rtm_br): errs.append(f"{x} (brd.md) has no RTM row")
    for x in sorted(us - rtm_us): errs.append(f"{x} (user-stories.md) has no RTM row")
    brd_text = FILES["brd"].read_text(encoding="utf-8", errors="replace")
    for x in sorted(pp):
        if x not in rtm_pp and x not in brd_text:
            errs.append(f"{x} (pain-points.md) not addressed in brd.md or RTM")

    if a.require_tests:
        if not FILES["tests"].exists():
            errs.append("missing deliverables/10-uat/test-cases.csv")
        else:
            trows = read_csv(FILES["tests"])
            tc = {t.get("TC_ID", "").strip() for t in trows}
            for t in trows:
                for x in cell_ids(t, "US_ID", r"US-\d{3}") - us:
                    errs.append(f"test {t.get('TC_ID')}: {x} not in user-stories.md")
            for i, r in enumerate(rows, start=2):
                st = (r.get("Status") or "").strip().lower()
                if any(st.startswith(e) for e in EXEMPT):
                    continue
                rt = cell_ids(r, "TC_ID", r"TC-\d{3}")
                if not rt:
                    errs.append(f"rtm line {i}: active row without TC_ID")
                for x in rt - tc:
                    errs.append(f"rtm line {i}: {x} not in test-cases.csv")

    print(f"BR={len(br)} US={len(us)} PP={len(pp)} UC={len(uc)} FR={len(fr)} RTM_ROWS={len(rows)}")
    if errs:
        for e in errs[:80]:
            print("  [FAIL]", e)
        print("TRACE_FAIL"); sys.exit(1)
    print("TRACE_OK")


if __name__ == "__main__":
    main()

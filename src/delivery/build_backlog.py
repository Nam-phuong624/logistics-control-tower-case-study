"""Build deliverables/08-delivery/backlog-jira.csv and rtm.csv from the baselined documents.

Sources (all parsed, nothing typed by hand except the three spikes and the out-of-scope rows):
  user-stories.md   -> epics, stories, story text, AC, BR, UC, size
  prioritization.md -> MoSCoW, release, sprint
  srs.md            -> US -> FR traceability
  brd.md            -> BR -> PP (Source column)
Story points: Fibonacci mapping S=1, M=3, L=5 (the same relative score as prioritization.md, D-053).
Prints a sprint summary used by release-plan.md.  Run: python src/delivery/build_backlog.py
"""
import csv
import os
import re
from collections import OrderedDict
from pathlib import Path

ROOT = Path(os.environ.get("BA_ROOT", Path(__file__).resolve().parents[2]))
OUT = Path(os.environ.get("BACKLOG_OUT", ROOT / "deliverables" / "08-delivery"))
PTS = {"S": 1, "M": 3, "L": 5}
CR_STATUS = {"US-034": "Deferred (CR-001)"}  # CR-001: customer self-service rescheduling, CCB decision 2027-03-19
PRIO = {"Must": "Highest", "Should": "High", "Could": "Medium"}


def read(p):
    return (ROOT / p).read_text(encoding="utf-8")


def parse_epics(t):
    eps = OrderedDict()
    for m in re.finditer(r"^\| (EP-\d{2}) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|", t, re.M):
        eps[m.group(1)] = dict(name=m.group(2).strip(), goal=m.group(3).strip(), br=m.group(4).strip())
    return eps


def parse_stories(t):
    out = OrderedDict()
    parts = re.split(r"^### (US-\d{3}) (.+)$", t, flags=re.M)
    cur_ep = None
    for i in range(1, len(parts), 3):
        uid, title, body = parts[i], parts[i + 1].strip(), parts[i + 2]
        sm = re.search(r"\*\*Story:\*\*\s*(.+)", body)
        tr = re.search(r"\*\*Traces to:\*\*\s*([^|]+)\|\s*\*\*Size:\*\*\s*(\w)\s*\|\s*\*\*UC:\*\*\s*(.+)", body)
        acs = re.findall(r"^- \*\*(AC-\d):\*\*\s*(.+)$", body, re.M)
        out[uid] = dict(title=title, story=sm.group(1).strip(),
                        br=re.findall(r"BR-\d{3}", tr.group(1)), size=tr.group(2),
                        uc=re.findall(r"UC-\d{2}", tr.group(3)), acs=acs)
    return out


def gherkin(ac):
    s = re.sub(r"\*\*(Given|When|Then)\*\*", r"\1", ac)
    s = re.sub(r"\s+(When|Then|And)\s", lambda m: "\n  " + m.group(1) + " ", s)
    return s.strip()


def parse_prio(t):
    d = {}
    for m in re.finditer(r"^\| (US-\d{3}) \| (EP-\d{2}) \| ([^|]+)\| ([^|]+)\| (\w) \| \*\*(\w+)\*\* \| ([^|]+)\|", t, re.M):
        d[m.group(1)] = dict(ep=m.group(2), moscow=m.group(6), rel=m.group(7).strip())
    return d


def parse_fr(t):
    d = {}
    for m in re.finditer(r"^\| (US-\d{3}) \| ([^|]+)\|$", t, re.M):
        d[m.group(1)] = re.findall(r"FR-\d{3}", m.group(2))
    for m in re.finditer(r"(US-\d{3})(?: và (US-\d{3}))? \(((?:FR-\d{3}(?:, )?)+)\)", t):
        for u in (m.group(1), m.group(2)):
            if u:
                d.setdefault(u, re.findall(r"FR-\d{3}", m.group(3)))
    return d


def parse_br_pp(t):
    d = {}
    for m in re.finditer(r"^\| (BR-\d{3}) \| .*$", t, re.M):
        cells = [c.strip() for c in m.group(0).split("|")]
        if len(cells) == 8 and re.search(r"PP-\d{2}", cells[4]):
            d[m.group(1)] = re.findall(r"PP-\d{2}", cells[4])
    return d


def sprint_of(rel):
    m = re.search(r"Sprint (\d)", rel)
    return int(m.group(1)) if m else None


def release_of(rel):
    if rel.startswith("R1 stretch") or rel.startswith("R1.1"):
        return "R1-stretch"
    if rel.startswith("R1"):
        return "R1"
    if rel.startswith("R2"):
        return "R2"
    return "Backlog"


def main():
    eps = parse_epics(read("deliverables/06-requirements/user-stories.md"))
    us = parse_stories(read("deliverables/06-requirements/user-stories.md"))
    pr = parse_prio(read("deliverables/06-requirements/prioritization.md"))
    fr = parse_fr(read("deliverables/07-design/srs.md"))
    brpp = parse_br_pp(read("deliverables/06-requirements/brd.md"))
    assert len(us) == 34 and len(pr) == 34 and len(eps) == 7, (len(us), len(pr), len(eps))
    missing = [u for u in us if not fr.get(u)]
    assert not missing, ("no FR for", missing)
    assert len(brpp) == 21, len(brpp)

    rows = []
    epic_id = {}
    for n, (eid, e) in enumerate(eps.items(), start=1):
        epic_id[eid] = n
        rows.append([n, "Epic", f"[{eid}] {e['name']}",
                     f"{e['goal']}\nTraces: {e['br']}", "High", f"{eid} Phase1", "", ""])
    nxt = len(eps) + 1
    sprint_pts = {}
    for uid, s in us.items():
        p = pr[uid]
        desc = [f"User story: {s['story']}", "", "Acceptance criteria (Gherkin):"]
        for ac, text in s["acs"]:
            desc.append(f"{ac}: " + gherkin(text))
        frs = fr[uid]
        rel = release_of(p["rel"])
        sp = sprint_of(p["rel"]) if rel == "R1" else None
        ucs = ", ".join(s["uc"]) if s["uc"] else "no UC (data, KPI or security requirement, traced through FR)"
        plan = {"R1": p["rel"], "R1-stretch": "R1.1, after go-live (release-plan.md, D-053)",
                "R2": p["rel"], "Backlog": p["rel"]}[rel]
        desc += ["", f"Traces: {', '.join(s['br'])}, {', '.join(frs)}, {ucs}",
                 f"MoSCoW: {p['moscow']}. Plan: {plan}", "Personas and carriers are SIMULATED (fictional)."]
        labels = [{"R1-stretch": "R1.1"}.get(rel, rel), p["moscow"], p["ep"]] + ([f"Sprint-{sp}"] if sp else (["Sprint-3"] if uid == "US-013" else []))
        pts = PTS[s["size"]]
        rows.append([nxt, "Story", f"[{uid}] {s['title']}", "\n".join(desc),
                     PRIO[p["moscow"]], " ".join(labels), epic_id[p["ep"]], pts])
        if sp:
            sprint_pts.setdefault(sp, []).append((uid, s["size"], pts))
        nxt += 1
    spikes = [
        ("SPIKE-01", "Kiểm kê kênh dữ liệu của từng carrier (API, CSV, email) và tần suất cập nhật",
         "Trả lời OQ-03 / DEP-1 trước khi chốt phạm vi US-003 đến US-005. Đầu ra: bảng carrier và kênh, ước lượng lại US-003 nếu cần.\nTraces: BR-002, DEP-1", "EP-01", 2),
        ("SPIKE-02", "Xin phê duyệt căn cứ pháp lý LGPD của Legal / DPO cho thông báo chủ động",
         "Điều kiện bật US-021 đến US-023 (DEP-3, OQ-06). Đầu ra: văn bản phê duyệt hoặc từ chối kênh đầu tiên.\nTraces: BR-013, BR-014, DEP-3", "EP-04", 2),
        ("SPIKE-03", "Thử lại quy tắc cờ AT_RISK trên dữ liệu thật của Atlas khi có",
         "Đo recall và precision của BRL-002 trên dữ liệu thật (G-03 mới là giả thuyết). Đầu ra: số recall, precision, quyết định giữ hay đổi ngưỡng.\nTraces: BR-007, BRL-002", "EP-02", 3),
    ]
    for sid, title, d, ep, pts in spikes:
        rows.append([nxt, "Task", f"[{sid}] {title}", d, "High", f"Spike {ep} " + ("R1.1" if sid == "SPIKE-03" else "Sprint-3"), epic_id[ep], pts])
        nxt += 1
    order = ["Highest", "High", "Medium"]
    for r in rows:
        if r[1] == "Epic":
            kids = [PRIO[pr[u]["moscow"]] for u in us if pr[u]["ep"] == r[2][1:6]]
            r[4] = min(kids, key=order.index)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "backlog-jira-import.csv", "w", encoding="utf-8", newline="") as f:
        # same data, one label per Labels column (Jira CSV import reads repeated Labels columns)
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["Issue Id", "Issue Type", "Summary", "Epic Name", "Description", "Priority", "Labels", "Labels", "Labels", "Labels", "Parent", "Story Points"])
        for r in rows:
            lab = (r[5].split() + [""] * 4)[:4]
            w.writerow([r[0], r[1], r[2], r[2] if r[1] == "Epic" else "", r[3], r[4], *lab, r[6], r[7]])
    with open(OUT / "backlog-jira.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["Issue Id", "Issue Type", "Summary", "Description", "Priority", "Labels", "Parent", "Story Points"])
        w.writerows(rows)

    # RTM: one row per story, plus rows for out-of-scope pain-point parts
    rtm = []
    for uid, s in us.items():
        p = pr[uid]
        status = "Approved" if (p["moscow"] == "Must" or release_of(p["rel"]) in ("R1", "R1-stretch")) else "Deferred"
        if uid in CR_STATUS:  # T16: change requests recorded in the RTM Status column
            status = CR_STATUS[uid]
        pps = []
        for b in s["br"]:
            for x in brpp[b]:
                if x not in pps:
                    pps.append(x)
        rtm.append([";".join(s["br"]), ";".join(sorted(pps)), uid, ";".join(s["uc"]), ";".join(fr[uid]), "", status])
    tcf = OUT.parent / "10-uat" / "test-cases.csv"  # T15 fills TC_ID; keep it when this script is re-run
    if tcf.exists():
        by_us = {}
        for t in csv.DictReader(open(tcf, encoding="utf-8")):
            by_us.setdefault(t["US_ID"], []).append(t["TC_ID"])
        for r in rtm:
            r[5] = ";".join(by_us.get(r[2], []))
    rtm.append(["BR-019", "PP-07", "", "", "", "", "Out of Scope"])
    rtm.append(["BR-008", "PP-05", "", "", "", "", "Out of Scope"])
    with open(OUT / "rtm.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["BR_ID", "PP_ID", "US_ID", "UC_ID", "FR_ID", "TC_ID", "Status"])
        w.writerows(rtm)

    print(f"backlog rows={len(rows)} (epics={len(eps)}, stories={len(us)}, tasks={len(spikes)}); rtm rows={len(rtm)}")
    tot = 0
    for sp in sorted(sprint_pts):
        pts = sum(x[2] for x in sprint_pts[sp]); tot += pts
        sz = {k: sum(1 for x in sprint_pts[sp] if x[1] == k) for k in "SML"}
        print(f"Sprint {sp}: {pts} points {sz} stories={[x[0] for x in sprint_pts[sp]]}")
    print("R1 Must total points:", tot)
    by = {}
    for uid in us:
        p = pr[uid]; by.setdefault(release_of(p["rel"]), []).append((uid, PTS[us[uid]['size']]))
    for k, v in by.items():
        print(k, len(v), "stories", sum(x[1] for x in v), "points", [x[0] for x in v])


if __name__ == "__main__":
    main()

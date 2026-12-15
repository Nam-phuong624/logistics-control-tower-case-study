"""T15: build deliverables/10-uat/uat-execution-report.md from test-cases.csv, results/rule_checks.csv,
results/wireframe_walkthrough.csv and defect-log.csv, so that the status of every test case comes from a result file.
Status rules: Executed-Data -> Pass or Fail (finding) from rule_checks.csv; Walkthrough-Wireframe -> Pass or Fail from the
walkthrough; Not executable - no build -> Not run. Nothing is reported as Passed unless a result row says so.
    python src/uat/build_execution_report.py
"""
import csv
import os
from collections import Counter
from pathlib import Path

ROOT = Path(os.environ.get("BA_ROOT", Path(__file__).resolve().parents[2]))
U = ROOT / "deliverables" / "10-uat"


def rd(p):
    return list(csv.DictReader(open(p, encoding="utf-8")))


def main():
    tcs = rd(U / "test-cases.csv")
    rc = {r["TC_ID"]: r for r in rd(U / "results" / "rule_checks.csv")}
    ww = {r["TC_ID"]: r for r in rd(U / "results" / "wireframe_walkthrough.csv")}
    defs = rd(U / "defect-log.csv")
    by_tc = {}
    for d in defs:
        by_tc.setdefault(d["TC_ID"], []).append(d["Defect_ID"])
    rows, status = [], {}
    for t in tcs:
        tc, ex = t["TC_ID"], t["Execution"]
        if ex == "Executed-Data":
            r = rc[tc]
            st = "Pass" if r["passed"] == "True" else "Fail"
            ev = r["observation"]
        elif ex == "Walkthrough-Wireframe":
            r = ww[tc]
            st = "Pass" if r["passed"] == "True" else "Fail"
            ev = f"{r['screens']}: {r['phrases_required']} phrases checked" + (f"; missing: {r['missing']}" if r["missing"] else "; all present")
        else:
            st, ev = "Not run", "needs a running system"
        status[tc] = (ex, st)
        rows.append((tc, t["US_ID"], t["Priority"], ex, st, ev.replace("|", "/"), ", ".join(by_tc.get(tc, [])) or "-"))
    cnt = Counter(status.values())
    mode = Counter(v[0] for v in status.values())
    r2 = {t["TC_ID"] for t in tcs if t["US_ID"] == "US-034"}  # CR-001: R2 scope, not in the R1 exit criteria
    crit = [r for r in rows if r[2] == "Critical" and r[0] not in r2]
    crit_run = [r for r in crit if r[4] != "Not run"]
    L = []
    L += ["---", "id: UATR-001", "title: UAT Execution Report (data level and design walkthrough)", "version: 1.1", "status: Draft", "author: Lead BA",
          "date: 2027-03-19", "related: [UAT-001, RTM-001, BRL-DOC-001, UI-001]", "---", "", "# UAT Execution Report", ""]
    L += ["> **Phạm vi trung thực:** dự án chưa có bản build. Báo cáo này ghi kết quả của hai việc đã làm được: (1) chạy quy tắc nghiệp vụ trên dữ liệu (`src/uat/run_rule_checks.py`, dữ liệu thật Olist và lớp giả lập SIMULATED), (2) duyệt wireframe bằng script (`src/uat/wireframe_walkthrough.py`, chỉ chứng minh thiết kế có phần tử cần thiết). "
          "**Không** có TC nào được ghi Pass cho hành vi của hệ thống thật; các TC cần hệ thống chạy ghi \"Not run\". Mọi con số do script sinh, xem file kết quả trong `results/`.", ""]
    L += ["## Summary", "", f"Tổng số test case: **{len(tcs)}**.", "", "| Loại thực thi | Số TC | Pass | Fail (phát hiện) | Not run |", "|---|---|---|---|---|"]
    for m in ("Executed-Data", "Walkthrough-Wireframe", "Not executable - no build"):
        L.append(f"| {m} | {mode[m]} | {cnt[(m, 'Pass')]} | {cnt[(m, 'Fail')]} | {cnt[(m, 'Not run')]} |")
    p = sum(v for (m, s), v in cnt.items() if s == "Pass"); f = sum(v for (m, s), v in cnt.items() if s == "Fail"); n = cnt[("Not executable - no build", "Not run")]
    L += [f"| **Tổng** | {len(tcs)} | {p} | {f} | {n} |", ""]
    L += [f"- Test case Critical của phạm vi R1 (không tính TC của US-034, R2): {len(crit)}, đã chạy {len(crit_run)}, Pass {sum(1 for r in crit if r[4] == 'Pass')}, chưa chạy {len(crit) - len(crit_run)}. Tiêu chí Exit \"100% Critical Pass\" của UAT-001 **chưa thể đánh giá** vì {len(crit) - len(crit_run)} TC Critical cần bản build.",
          f"- Pass của Walkthrough-Wireframe nghĩa là thiết kế có phần tử mà tiêu chí chấp nhận cần, không phải hệ thống đúng.",
          f"- Defect mở từ các lần chạy này: {sum(1 for d in defs if d['Status'] == 'Open')}; đã sửa: {sum(1 for d in defs if d['Status'] == 'Fixed')} (xem Defects).", ""]
    L += ["## Results by Test Case", "", "| TC | US | Ưu tiên | Loại thực thi | Trạng thái | Bằng chứng | Defect |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append("| " + " | ".join(r) + " |")
    L += ["", "**Ghi chú về kết quả.**", "",
          "- TC-007 Fail là phát hiện về yêu cầu, không phải lỗi script: khối lượng NO_SCAN trung bình 27.5 mỗi ngày nhưng ngày thứ 95 là 110 và đỉnh 163, so với năng lực Operator **giả định** 100 mỗi ngày (D-056). Fail là hệ quả cấu trúc của N = p95 của khoảng cách nội suy (D-025) và của việc lớp giả lập không có loại NO_SCAN (D-047); không phải bằng chứng về carrier thật (DEF-001).",
          "- TC-034 Pass sau khi sửa: lần chạy 2027-03-12 Fail vì SCR-01 không có liên kết playbook và chỗ ghi quyết định (DEF-003); lần chạy lại 2027-03-19 Pass sau khi SCR-01 được sửa (ui-spec UI-001 v1.2, `change-log.md`).",
          "- TC-052 đến TC-057 thuộc US-034 (R2, hoãn theo CR-001): nằm ngoài phạm vi UAT R1 và được tính vào \"Not run\" cho đến UAT của R2.",
          "- TC-013 Pass nghĩa là tái lập đúng số recall và precision đã báo cáo (T07); số đó **không đạt** mục tiêu G-03 (DEF-004).",
          "- TC-016 và TC-005 Pass nhờ vector đầu vào cố định; dữ liệu giả lập không kích hoạt hai quy tắc này (không có đơn nào có trạng thái lô lẫn lộn, và chỉ 1 tháng giao dưới 300 đơn), nên cần dựng dữ liệu thử ở UAT.",
          "- TC-010 so sánh hàm Python với một cài đặt SQL CASE độc lập trên mọi exception. Quan sát tải hàng đợi: P1 chiếm 53.9% (3,982 trên 7,381) với hạn 4 giờ làm việc (BRL-006), nên có thể quá tải Operator; liên quan DEF-001.",
          "- TC-006 (ranh giới NO_SCAN) phát hiện BRL-003 chưa nói rõ trường hợp đúng bằng N; đã làm rõ ở BRL-003 v1.1 (DEF-002).",
          "- TC-006, TC-008, TC-009, TC-012, TC-017, TC-018, TC-019 kiểm tra hàm quy tắc với vector đầu vào, tức là kiểm cách hiểu quy tắc, **không phải hệ thống cuối**; chúng chỉ có giá trị để làm rõ yêu cầu và làm bộ test hồi quy khi có bản build.", ""]
    L += ["## Defects", "", "Nguồn: `defect-log.csv`. Mỗi defect có TC nguồn.", "", "| Defect | TC | Mức | Trạng thái | Mô tả |", "|---|---|---|---|---|"]
    for d in defs:
        L.append(f"| {d['Defect_ID']} | {d['TC_ID']} | {d['Severity']} | {d['Status']} | {d['Description'].replace('|', '/')} |")
    L += ["", "DEF-003 (thiết kế) đã sửa ở T16 (2027-03-19) bằng thay đổi SCR-01 và được xác minh bằng lần chạy lại walkthrough. DEF-001 và DEF-004 là rủi ro cần quyết định của chủ sở hữu, không sửa bằng mã.", ""]
    L += ["## Sign-off Recommendation", "",
          "**Khuyến nghị (lập 2027-03-12, cập nhật 2027-03-19 sau khi sửa DEF-003): no-go cho go-live 2027-03-29 cho tới khi vòng UAT ở Sprint 6 đạt Exit Criteria của UAT-001; conditional go cho việc dùng baseline quy tắc và thiết kế hiện tại làm cơ sở UAT.** Chưa có bản build được giao cho UAT, nên chưa có cơ sở nào cho go-live.", "",
          "Lý do:",
          f"1. {p} trên {p + f} TC đã chạy Pass; {f} Fail đều là phát hiện có defect và chủ sở hữu. Không có defect Sev1.",
          f"2. {n} TC (trong đó {len(crit) - len(crit_run)} Critical) cần bản build; không thể kết luận gì về chúng.",
          "3. Hai rủi ro cần quyết định: DEF-001 (khối lượng exception NO_SCAN so với năng lực Operator, đang là giả định) và DEF-004 (cờ AT_RISK không đạt G-03). Đề xuất: giữ cờ AT_RISK ở R1.1 (đã là kế hoạch của REL-001) và chạy thử khối lượng NO_SCAN ở vòng 1 để chỉnh N.",
          "4. DEF-003 đã sửa bằng thay đổi thiết kế (xem change-log) và được xác minh ở mức wireframe; chưa xác minh trên bản build.",
          "", "**Điều kiện để vào UAT Sprint 6** (đối chiếu Entry Criteria của UAT-001): bản build có đủ story Must, môi trường UAT và dữ liệu đặc biệt, quyết định về DEF-001 và DEF-004. Điều kiện để chuyển thành go cho go-live: thỏa Exit Criteria, đặc biệt 100% Critical Pass trên hệ thống thật.", ""]
    (U / "uat-execution-report.md").write_text("\n".join(L), encoding="utf-8")
    print(f"report written: Pass {p}, Fail {f}, Not run {n}")


if __name__ == "__main__":
    main()

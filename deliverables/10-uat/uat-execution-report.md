---
id: UATR-001
title: UAT Execution Report (data level and design walkthrough)
version: 1.1
status: Draft
author: Lead BA
date: 2027-03-19
related: [UAT-001, RTM-001, BRL-DOC-001, UI-001]
---

# UAT Execution Report

> **Phạm vi trung thực:** dự án chưa có bản build. Báo cáo này ghi kết quả của hai việc đã làm được: (1) chạy quy tắc nghiệp vụ trên dữ liệu (`src/uat/run_rule_checks.py`, dữ liệu thật Olist và lớp giả lập SIMULATED), (2) duyệt wireframe bằng script (`src/uat/wireframe_walkthrough.py`, chỉ chứng minh thiết kế có phần tử cần thiết). **Không** có TC nào được ghi Pass cho hành vi của hệ thống thật; các TC cần hệ thống chạy ghi "Not run". Mọi con số do script sinh, xem file kết quả trong `results/`.

## Summary

Tổng số test case: **57**.

| Loại thực thi | Số TC | Pass | Fail (phát hiện) | Not run |
|---|---|---|---|---|
| Executed-Data | 19 | 18 | 1 | 0 |
| Walkthrough-Wireframe | 16 | 16 | 0 | 0 |
| Not executable - no build | 22 | 0 | 0 | 22 |
| **Tổng** | 57 | 34 | 1 | 22 |

- Test case Critical của phạm vi R1 (không tính TC của US-034, R2): 15, đã chạy 11, Pass 11, chưa chạy 4. Tiêu chí Exit "100% Critical Pass" của UAT-001 **chưa thể đánh giá** vì 4 TC Critical cần bản build.
- Pass của Walkthrough-Wireframe nghĩa là thiết kế có phần tử mà tiêu chí chấp nhận cần, không phải hệ thống đúng.
- Defect mở từ các lần chạy này: 2; đã sửa: 2 (xem Defects).

## Results by Test Case

| TC | US | Ưu tiên | Loại thực thi | Trạng thái | Bằng chứng | Defect |
|---|---|---|---|---|---|---|
| TC-001 | US-031 | Critical | Executed-Data | Pass | late 4078 of 52777 = 7.73% | - |
| TC-002 | US-031 | High | Executed-Data | Pass | flagged and excluded 1350 of 96455 = 1.4% ; late rate 6.77% before and 6.84% after (pandas = SQL 6.84%); denominator 96455 -> 95105 | - |
| TC-003 | US-009 | Critical | Executed-Data | Pass | months over 8.0%: ['2017-11', '2018-02', '2018-03'] | - |
| TC-004 | US-010 | High | Executed-Data | Pass | alert months (delivery cohort, n>=300): ['2017-12', '2018-01', '2018-03', '2018-04'] | - |
| TC-005 | US-009 | High | Executed-Data | Pass | 5 fixed vectors (250 orders at 12% is a small sample and no alert; 300 orders at 8.01% alerts; exactly 8.0% does not); data: 1 delivery months under 300 orders, 0 of them over 8.0% | - |
| TC-006 | US-016 | Critical | Executed-Data | Pass | 10 vectors incl. exact N (72 h is not a breach) and just above N; exact-N behaviour was undefined before BRL-003 v1.1 (DEF-002) | DEF-002 |
| TC-007 | US-016 | High | Executed-Data | Fail | 20320 of 521690 gaps (3.90%) exceed N in 11016 shipments; average 27.5 new NO_SCAN per calendar day over 739 days, 95th percentile day 110, peak day 163 vs assumed capacity 100 per day (D-056); n_violations = days over capacity. Structural: N is the p95 of interpolated gaps (D-025) so about 5% breach by design, and syn.delivery_exception has 0 NO_SCAN rows (type absent, D-047); this is not evidence about real carriers | DEF-001 |
| TC-008 | US-015 | Critical | Executed-Data | Pass | Mon 10:00 +24h = Wed 10:00; Sat 18:00 +24h = Tue 18:00; Thu 08:00 +48h across Good Friday = Tue 20:00; Sunday 10:00 +4h starts Monday 08:00 | - |
| TC-009 | US-017 | Critical | Executed-Data | Pass | level 1 at 1x due and level 2 at 2x due, working hours only | - |
| TC-010 | US-014 | Critical | Executed-Data | Pass | 7 fixed vectors and SQL CASE vs Python on 7381 exceptions: 0 mismatches. Queue load observation: P1 = 3982 of 7381 (53.9%) with a 4 working-hour due time (BRL-006), P2 870, P3 2529; P2 for AT_RISK shipments not computable (no snapshot in syn) | - |
| TC-011 | US-019 | High | Executed-Data | Pass | 2619 shipments with failed attempts; max failed attempts 2; 182 shipments reached 2 | - |
| TC-012 | US-011 | Critical | Executed-Data | Pass | boundary days_left = R is ON_TRACK (strict less-than); seller late flag alone stays ON_TRACK | - |
| TC-013 | US-012 | High | Executed-Data | Pass | R2 recall/precision (15.55, 32.82), R4 (65.79, 14.32); targets 80/40 NOT met by either rule (G-03 feasibility risk); real data, in-sample, pickup-time proxy | DEF-004 |
| TC-014 | US-006 | High | Executed-Data | Pass | flagged 8711 of 96469 = 9.03%; late 20.82% vs 5.38%; orders without a handover deadline: 0 | - |
| TC-015 | US-029 | High | Executed-Data | Pass | 27 states; states under 30 orders (not enough sample): ['AC', 'RR']; spike plus non-spike equals total in every state: True | - |
| TC-016 | US-020 | Medium | Executed-Data | Pass | 4 fixed vectors (2 items, one LATE and one ON_TRACK -> LATE). Data: 1275 orders with several delivered shipments, 0 with mixed status, so the data does not exercise the rule | - |
| TC-017 | US-022 | Critical | Executed-Data | Pass | window 08:00 to 21:00; 1 per level, 2 per shipment | - |
| TC-018 | US-024 | Critical | Executed-Data | Pass | no approval -> BLOCKED; four allowed fields only | - |
| TC-019 | US-001 | High | Executed-Data | Pass | local date differs from the UTC date; the last vector shows the UTC date would wrongly give late | - |
| TC-020 | US-002 | High | Walkthrough-Wireframe | Pass | SCR-02: 3 phrases checked; all present | - |
| TC-021 | US-001 | High | Walkthrough-Wireframe | Pass | SCR-03: 3 phrases checked; all present | - |
| TC-022 | US-004 | High | Walkthrough-Wireframe | Pass | SCR-11: 4 phrases checked; all present | - |
| TC-023 | US-014 | Critical | Walkthrough-Wireframe | Pass | SCR-04: 5 phrases checked; all present | - |
| TC-024 | US-015 | High | Walkthrough-Wireframe | Pass | SCR-05;SCR-04: 2 phrases checked; all present | - |
| TC-025 | US-018 | High | Walkthrough-Wireframe | Pass | SCR-05: 3 phrases checked; all present | - |
| TC-026 | US-009 | Critical | Walkthrough-Wireframe | Pass | SCR-01: 4 phrases checked; all present | - |
| TC-027 | US-010 | High | Walkthrough-Wireframe | Pass | SCR-01: 4 phrases checked; all present | - |
| TC-028 | US-029 | High | Walkthrough-Wireframe | Pass | SCR-10: 2 phrases checked; all present | - |
| TC-029 | US-006 | High | Walkthrough-Wireframe | Pass | SCR-09: 2 phrases checked; all present | - |
| TC-030 | US-021 | High | Walkthrough-Wireframe | Pass | SCR-12: 3 phrases checked; all present | - |
| TC-031 | US-031 | Medium | Walkthrough-Wireframe | Pass | SCR-13: 3 phrases checked; all present | - |
| TC-032 | US-033 | High | Walkthrough-Wireframe | Pass | SCR-13: 2 phrases checked; all present | - |
| TC-033 | US-032 | Medium | Walkthrough-Wireframe | Pass | SCR-07: 3 phrases checked; all present | - |
| TC-034 | US-013 | High | Walkthrough-Wireframe | Pass | SCR-01: 1 phrases checked; all present | DEF-003 |
| TC-035 | US-023 | Medium | Walkthrough-Wireframe | Pass | SCR-12: 1 phrases checked; all present | - |
| TC-036 | US-003 | Critical | Not executable - no build | Not run | needs a running system | - |
| TC-037 | US-003 | High | Not executable - no build | Not run | needs a running system | - |
| TC-038 | US-003 | High | Not executable - no build | Not run | needs a running system | - |
| TC-039 | US-005 | Critical | Not executable - no build | Not run | needs a running system | - |
| TC-040 | US-005 | High | Not executable - no build | Not run | needs a running system | - |
| TC-041 | US-002 | High | Not executable - no build | Not run | needs a running system | - |
| TC-042 | US-011 | High | Not executable - no build | Not run | needs a running system | - |
| TC-043 | US-016 | Critical | Not executable - no build | Not run | needs a running system | - |
| TC-044 | US-010 | High | Not executable - no build | Not run | needs a running system | - |
| TC-045 | US-017 | High | Not executable - no build | Not run | needs a running system | - |
| TC-046 | US-021 | Medium | Not executable - no build | Not run | needs a running system | - |
| TC-047 | US-022 | High | Not executable - no build | Not run | needs a running system | - |
| TC-048 | US-033 | Critical | Not executable - no build | Not run | needs a running system | - |
| TC-049 | US-032 | Medium | Not executable - no build | Not run | needs a running system | - |
| TC-050 | US-018 | High | Not executable - no build | Not run | needs a running system | - |
| TC-051 | US-012 | Medium | Not executable - no build | Not run | needs a running system | - |
| TC-052 | US-034 | High | Not executable - no build | Not run | needs a running system | - |
| TC-053 | US-034 | High | Not executable - no build | Not run | needs a running system | - |
| TC-054 | US-034 | Critical | Not executable - no build | Not run | needs a running system | - |
| TC-055 | US-034 | High | Not executable - no build | Not run | needs a running system | - |
| TC-056 | US-034 | High | Not executable - no build | Not run | needs a running system | - |
| TC-057 | US-034 | Critical | Not executable - no build | Not run | needs a running system | - |

**Ghi chú về kết quả.**

- TC-007 Fail là phát hiện về yêu cầu, không phải lỗi script: khối lượng NO_SCAN trung bình 27.5 mỗi ngày nhưng ngày thứ 95 là 110 và đỉnh 163, so với năng lực Operator **giả định** 100 mỗi ngày (D-056). Fail là hệ quả cấu trúc của N = p95 của khoảng cách nội suy (D-025) và của việc lớp giả lập không có loại NO_SCAN (D-047); không phải bằng chứng về carrier thật (DEF-001).
- TC-034 Pass sau khi sửa: lần chạy 2027-03-12 Fail vì SCR-01 không có liên kết playbook và chỗ ghi quyết định (DEF-003); lần chạy lại 2027-03-19 Pass sau khi SCR-01 được sửa (ui-spec UI-001 v1.2, `change-log.md`).
- TC-052 đến TC-057 thuộc US-034 (R2, hoãn theo CR-001): nằm ngoài phạm vi UAT R1 và được tính vào "Not run" cho đến UAT của R2.
- TC-013 Pass nghĩa là tái lập đúng số recall và precision đã báo cáo (T07); số đó **không đạt** mục tiêu G-03 (DEF-004).
- TC-016 và TC-005 Pass nhờ vector đầu vào cố định; dữ liệu giả lập không kích hoạt hai quy tắc này (không có đơn nào có trạng thái lô lẫn lộn, và chỉ 1 tháng giao dưới 300 đơn), nên cần dựng dữ liệu thử ở UAT.
- TC-010 so sánh hàm Python với một cài đặt SQL CASE độc lập trên mọi exception. Quan sát tải hàng đợi: P1 chiếm 53.9% (3,982 trên 7,381) với hạn 4 giờ làm việc (BRL-006), nên có thể quá tải Operator; liên quan DEF-001.
- TC-006 (ranh giới NO_SCAN) phát hiện BRL-003 chưa nói rõ trường hợp đúng bằng N; đã làm rõ ở BRL-003 v1.1 (DEF-002).
- TC-006, TC-008, TC-009, TC-012, TC-017, TC-018, TC-019 kiểm tra hàm quy tắc với vector đầu vào, tức là kiểm cách hiểu quy tắc, **không phải hệ thống cuối**; chúng chỉ có giá trị để làm rõ yêu cầu và làm bộ test hồi quy khi có bản build.

## Defects

Nguồn: `defect-log.csv`. Mỗi defect có TC nguồn.

| Defect | TC | Mức | Trạng thái | Mô tả |
|---|---|---|---|---|
| DEF-001 | TC-007 | Sev2 | Open | The NO_SCAN thresholds of BRL-003 would create an average of 27.5 exceptions per calendar day on the synthetic event history (20,320 gaps over N in 11,016 shipments), with a 95th percentile day of 110 and a peak day of 163, against an assumed Operator capacity of 100 new exceptions per day (D-056). The capacity figure is an assumption; no real Operator capacity number exists yet (src: src/uat/run_rule_checks.py TC-007). |
| DEF-002 | TC-006 | Sev3 | Fixed | BRL-003 did not say whether a gap exactly equal to N hours creates NO_SCAN; US-016 AC-1 and AC-2 only test 73 and 71 hours. |
| DEF-003 | TC-034 | Sev2 | Fixed | SCR-01 has an alert banner with a link to the exception queue but no link to the approved peak-month playbook and no place to record the playbook decision, so US-013 AC-1 and AC-2 (FR-014) are not visible in the design. |
| DEF-004 | TC-013 | Sev2 | Open | The two simplest AT_RISK rules at pickup reach recall 15.55% with precision 32.82% (R2) or recall 65.79% with precision 14.32% (R4); neither meets the G-03 targets of 80% recall and 40% precision. This is a feasibility finding for the flag, not a coding fault. |

DEF-003 (thiết kế) đã sửa ở T16 (2027-03-19) bằng thay đổi SCR-01 và được xác minh bằng lần chạy lại walkthrough. DEF-001 và DEF-004 là rủi ro cần quyết định của chủ sở hữu, không sửa bằng mã.

## Sign-off Recommendation

**Khuyến nghị (lập 2027-03-12, cập nhật 2027-03-19 sau khi sửa DEF-003): no-go cho go-live 2027-03-29 cho tới khi vòng UAT ở Sprint 6 đạt Exit Criteria của UAT-001; conditional go cho việc dùng baseline quy tắc và thiết kế hiện tại làm cơ sở UAT.** Chưa có bản build được giao cho UAT, nên chưa có cơ sở nào cho go-live.

Lý do:
1. 34 trên 35 TC đã chạy Pass; 1 Fail đều là phát hiện có defect và chủ sở hữu. Không có defect Sev1.
2. 22 TC (trong đó 4 Critical) cần bản build; không thể kết luận gì về chúng.
3. Hai rủi ro cần quyết định: DEF-001 (khối lượng exception NO_SCAN so với năng lực Operator, đang là giả định) và DEF-004 (cờ AT_RISK không đạt G-03). Đề xuất: giữ cờ AT_RISK ở R1.1 (đã là kế hoạch của REL-001) và chạy thử khối lượng NO_SCAN ở vòng 1 để chỉnh N.
4. DEF-003 đã sửa bằng thay đổi thiết kế (xem change-log) và được xác minh ở mức wireframe; chưa xác minh trên bản build.

**Điều kiện để vào UAT Sprint 6** (đối chiếu Entry Criteria của UAT-001): bản build có đủ story Must, môi trường UAT và dữ liệu đặc biệt, quyết định về DEF-001 và DEF-004. Điều kiện để chuyển thành go cho go-live: thỏa Exit Criteria, đặc biệt 100% Critical Pass trên hệ thống thật.

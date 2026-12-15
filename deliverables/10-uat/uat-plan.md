---
id: UAT-001
title: UAT Plan
version: 1.1
status: Draft
author: Lead BA
date: 2027-03-19
related: [BRD-001, US-DOC-001, BRL-DOC-001, NFR-DOC-001, SRS-001, UI-001, REL-001, RTM-001]
---

# UAT Plan

> **SIMULATED / giả định:** vai trò người tham gia, lịch và ngưỡng chấp nhận là đề xuất của BA chờ xác nhận. Dự án này **chưa có bản build**: UAT thật chạy ở Sprint 6 (2027-03-15 đến 03-28). Phần đã làm đến nay là kiểm tra mức dữ liệu và duyệt thiết kế (xem `uat-execution-report.md`); kế hoạch này mô tả cả phần đã làm và phần còn lại. Test case nằm ở `test-cases.csv` (TC-001 đến TC-051); file này định nghĩa cách chạy chúng, không định nghĩa lại TC.

## Scope

**Trong phạm vi UAT của R1** (REL-001): 18 story Must (US-001 đến US-006, 009, 010, 014 đến 018, 020, 024, 029, 031, 033) và US-013. Các story R1.1 (US-011, 012, 021, 022, 023, 032) đã có test case để chuẩn bị nhưng chỉ chạy khi R1.1 được build. Story Deferred (R2, Backlog) chỉ có test case dữ liệu khi quy tắc tính được (ví dụ TC-011 cho BRL-004).

**Thêm ở v1.1 (CR-001):** US-034 (khách tự đổi lịch qua link) được CCB hoãn sang R2 nên TC-052 đến TC-057 đã được viết nhưng thuộc UAT của R2, không tính vào Exit Criteria của R1.

**Ngoài phạm vi:** kiểm thử hiệu năng tải ở quy mô 3 lần đỉnh (NFR-011) ngoài các test NFR đã liệt kê, kiểm thử xuyên tạo ở carrier thật, chức năng đổi ngày hứa (Won't), penetration test (thuộc IT).

**Ba loại thực thi** (cột Execution của `test-cases.csv`):

| Loại | Ý nghĩa | Số TC |
|---|---|---|
| Executed-Data | Quy tắc nghiệp vụ chạy trên dữ liệu trong DuckDB hoặc bằng hàm quy tắc với vector đầu vào cố định (`src/uat/run_rule_checks.py`) | 19 |
| Walkthrough-Wireframe | Kiểm tra bằng script rằng wireframe có phần tử mà tiêu chí chấp nhận cần (`src/uat/wireframe_walkthrough.py`); chỉ chứng minh thiết kế, không chứng minh hành vi | 16 |
| Not executable - no build | Cần hệ thống chạy thật; chưa chạy | 16 |

## Entry Criteria

Trạng thái tại 2027-03-12 (ngày lập kế hoạch này): chưa có bản build được giao cho UAT; Sprint 5 kết thúc 2027-03-14.

1. Sprint 5 xong: mọi story Must đã build và qua kiểm thử đơn vị của đội kỹ thuật. **[Chưa đạt: chưa có bản build]**
2. Môi trường UAT sẵn sàng, tách khỏi môi trường phát triển, có dữ liệu thử nạp xong (xem Environment and Data). **[Chưa đạt: môi trường UAT chưa dựng]**
3. `rtm.csv` có TC_ID cho mọi dòng Approved; `trace_check.py --require-tests` cho TRACE_OK. **[Đạt: `trace_check.py --require-tests` cho TRACE_OK]**
4. Tài khoản thử cho từng vai trò (Operator, CS, Hub Ops Manager, Head of Transportation, Seller Success, Data Analyst, Admin, Executive, Legal) đã tạo. **[Chưa đạt: tài khoản thử chưa tạo]**
5. Phê duyệt căn cứ pháp lý (DEP-3) có kết quả, hoặc nhóm TC thông báo (TC-030, 046, 047) chạy ở chế độ chặn (BLOCKED) có chủ đích. **[Chưa đạt: DEP-3 còn mở (OQ-06)]**
6. Danh sách lỗi mở của bước kiểm tra dữ liệu và thiết kế (DEF-001 đến DEF-004) đã được xem xét; không có DEF Sev1 mở. **[Đạt: DEF-001 đến DEF-004 đã được xem xét ở `uat-execution-report.md`, không có Sev1]**

## Exit Criteria

1. **100% test case ưu tiên Critical Pass** và không còn defect Sev1 mở.
2. Ít nhất 95% test case ưu tiên High Pass; mỗi TC High không Pass có defect Sev2 hoặc Sev3 với kế hoạch sửa và chủ sở hữu.
3. Mọi defect Sev2 mở có quyết định bằng văn bản của Product Owner (chấp nhận rủi ro hoặc sửa trước go-live).
4. Các test không chức năng NFR-001, NFR-002, NFR-003, NFR-004 đạt p95 theo mục tiêu (TC-036, 041, 042, 047).
5. Mọi TC có trạng thái thực: không TC nào ghi Pass nếu chưa chạy.
6. Product Owner (SH-02) và đại diện CS (SH-05) ký nghiệm thu; Legal (SH-13) xác nhận phần cổng pháp lý.

Nếu không đạt tiêu chí 1 hoặc có Sev1: no-go cho go-live 2027-03-29.

## Roles

| Vai trò | Người (SH-xx) | Việc trong UAT |
|---|---|---|
| Product Owner, người ký | Head of Transportation (SH-02) | Nghiệm thu, quyết định rủi ro Sev2 |
| Tester nghiệp vụ, CS | CS Lead (SH-05) và Larissa | TC tra cứu lô, WISMO, thông báo |
| Tester nghiệp vụ, vận hành | Hub Operations Manager (SH-03) và Operator Gabriel | TC exception, leo thang, nhập tay |
| Tester nghiệp vụ, seller | Seller Success Manager (SH-08) | TC danh sách bàn giao muộn |
| Tester dữ liệu và KPI | Data Analyst (SH-09) | TC KPI, trần 8.0%, dữ liệu thử |
| Carrier Relationship Manager | SH-04 | Scorecard (khi R2 được build) |
| Pháp lý và dữ liệu cá nhân | Legal / DPO (SH-13) | TC cổng pháp lý, nhật ký thông báo |
| Môi trường và bảo mật | IT Lead (SH-07) | Môi trường, phân quyền, NFR |
| Điều phối UAT, quản lý lỗi | Lead BA | Kế hoạch, theo dõi TC, defect log, báo cáo |
| Bên bảo trợ | COO (SH-01) | Quyết định go hoặc no-go cuối cùng |

## Environment and Data

- **Môi trường:** UAT riêng, cấu hình giống production (múi giờ America/Sao_Paulo, danh sách ngày lễ 2027 của BRL-013).
- **Dữ liệu:** (1) dữ liệu public Olist (REAL) nạp thành đơn thử, (2) lớp giả lập SIMULATED sinh bằng generator với **seed 42** (`src/synthetic/`, seed 42 theo D-028 và D-030) cho carrier, sự kiện, exception, ticket. Dữ liệu giả lập chỉ chứng minh tính nhất quán thiết kế, không phải hiệu năng thật của carrier.
- **Dữ liệu đặc biệt cần dựng thêm:** 3 lô có dấu thời gian sai thứ tự (US-031 AC-3), 10 đơn quá hạn bàn giao (US-006 AC-1), lô có sự kiện cuối PICKED_UP cách 71 và 73 giờ (US-016), carrier C03 im lặng 30 phút (US-003 AC-3), khách không có kênh liên hệ (US-021 AC-3).
- **Dữ liệu cá nhân:** dùng dữ liệu đã ẩn danh; không dùng dữ liệu khách thật (LGPD, NFR-007).
- **Kết quả kiểm tra dữ liệu** đã có: `results/rule_checks.csv` và `results/wireframe_walkthrough.csv`.

## Schedule

| Mốc | Thời gian (giả định) | Nội dung |
|---|---|---|
| Chuẩn bị | 2027-03-08 đến 03-12 | Dựng dữ liệu đặc biệt, tài khoản, họp khởi động UAT |
| Vòng 1 | 2027-03-15 đến 03-19 | Chạy TC Critical và High, ghi defect |
| Sửa lỗi | 2027-03-18 đến 03-24 | Đội kỹ thuật sửa Sev1 và Sev2; BA phân loại |
| Vòng 2 (hồi quy) | 2027-03-22 đến 03-25 | Chạy lại TC lỗi và TC liên quan |
| Họp go hoặc no-go | 2027-03-25 | Đánh giá theo Exit Criteria; không họp ngày 2027-03-26 vì là lễ Sexta-feira Santa (BRL-013) |
| Go-live | 2027-03-29 | Nếu go hoặc conditional go |

## Defect Management

Mức độ: **Sev1** chặn chức năng Must hoặc làm sai KPI chính thức hoặc gửi thông báo sai pháp lý; **Sev2** chức năng chính chạy nhưng sai ở một tình huống, hoặc rủi ro khả thi cần quyết định; **Sev3** lỗi nhỏ, khuyết thiếu thiết kế có cách tránh. Mỗi defect có TC nguồn, chủ sở hữu và trạng thái (Open, Fixed, Verified, Accepted). Defect ghi ở `defect-log.csv`; thay đổi yêu cầu do defect đi qua change request (T16).

## UAT Risks

| Rủi ro | Giảm thiểu |
|---|---|
| Chưa có bản build đúng hạn Sprint 5 | Nhóm 16 TC "Not executable" dời; nếu build trễ quá 3 ngày thì no-go hoặc dời go-live |
| Dữ liệu giả lập tạo cảm giác an toàn giả | Mọi kết quả trên lớp SIMULATED ghi nhãn, và chạy lại trên dữ liệu thật của Atlas khi có (DEP-8) |
| Người dùng nghiệp vụ bận ngày 2027-03-26 (lễ) và ngày giao ban | Lịch tránh ngày lễ, tester dự phòng |
| Thông báo khách bị chặn bởi Legal | Chạy TC ở chế độ BLOCKED, chỉ bật gửi thật sau phê duyệt |
| Ngưỡng NO_SCAN sinh quá nhiều exception (DEF-001) | Chạy thử khối lượng exception trong vòng 1, chỉnh N trước vòng 2 |
| Ngưỡng cờ AT_RISK không đạt G-03 (DEF-004) | Tách khỏi tiêu chí Exit của R1; R1.1 chỉ bật cờ khi SPIKE-03 có số trên dữ liệu thật |

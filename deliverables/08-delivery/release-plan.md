---
id: REL-001
title: Release Plan and Sprint Plan
version: 1.2
status: Draft
author: Lead BA
date: 2027-03-19
related: [PRIO-001, US-DOC-001, BRD-001, SRS-001, CHARTER-001, BACKLOG-001, RTM-001]
---

# Release Plan

> **SIMULATED / giả định:** velocity, thành phần đội và ngày phát hành là giả định lập kế hoạch (D-053), chưa có velocity thật của đội. Điểm story theo dãy Fibonacci: **S = 1, M = 3, L = 5**, cùng thang với "điểm tương đối" của PRIO-001, nên 22 và 26 điểm của Sprint 4 và 5 khớp tài liệu ưu tiên. Số điểm và số story dưới đây do `src/delivery/build_backlog.py` tính từ `user-stories.md` và `prioritization.md`; backlog nằm ở `backlog-jira.csv` (43 dòng: 7 Epic, 33 Story, 3 Task dạng spike) và bản `backlog-jira-import.csv` có cột Labels lặp lại để import (cùng dữ liệu). Priority của Epic bằng mức cao nhất của story con (Must là Highest, Should là High, Could là Medium). Tài liệu này **định nghĩa** kế hoạch phát hành; ID story, BR, FR là upstream.

## Release Roadmap

| Release | Nội dung | Story | Điểm | Thời điểm (giả định) | Điều kiện |
|---|---|---|---|---|---|
| **R1 (MVP)** | Toàn bộ Must (18 story, 48 điểm) cộng US-013 (playbook, tài liệu Phase 1a, 1 điểm) | 19 | 49 | Go-live 2027-03-29 | Cổng tuần 6 chọn OPT-C cho các story cần công cụ (D-042); nếu chỉ OPT-A thì xem mục Rủi ro |
| **R1.1** (R1 stretch) | Cờ AT_RISK, thông báo chủ động hai mức, cấu hình quy tắc: US-011, 012, 021, 022, 023, 032 | 6 | 22 | Sprint 7 và 8 sau go-live, sớm nhất 2027-04-12 | Phê duyệt Legal / DPO (DEP-3, SPIKE-02) và kết quả SPIKE-03 |
| **R2** | Đo thời gian chờ hub, ghi nhận từng lần giao, scorecard carrier công bằng, cảnh báo trước chế tài và khách tự đổi lịch giao (CR-001): US-007, 019, 025, 026, 027, 034 | 6 | 22 | Từ Q2 2027, sau khi R1 chạy ổn định | Finance và Carrier Manager duyệt quy trình (BRL-015); US-034 cần thêm phê duyệt Legal / DPO cho tin nhắn có link (DEP-3, BRL-019) |
| **Backlog** | Could: cờ dữ liệu sai thứ tự hiển thị, báo cáo chi phí trễ hợp nhất, báo cáo khoảng đệm ngày hứa: US-008, 028, 030 | 3 | 7 | Chưa lên lịch | Xem lại sau 3 tháng |

Tổng 34 story, 100 điểm (49 + 22 + 22 + 7; US-034 thêm theo CR-001). Won't (6 hạng mục, PRIO-001) không có trong backlog.

**Vì sao R1 stretch thành R1.1.** PRIO-001 v1.0 gọi các story này là "R1 stretch" (làm nếu còn năng lực); PRIO-001 v1.1 đã đổi cột Release thành R1.1 (ghi ở `change-log.md`). Kế hoạch dưới đây không còn năng lực: Sprint 4 còn 6 điểm trống nhưng US-011 (5 điểm) cần sự kiện và dòng thời gian của US-003 đến US-005 xong trước, Sprint 5 chỉ còn 2 điểm, Sprint 6 dành cho UAT và sửa lỗi (không thêm story). Vì vậy các story stretch được lên lịch thành R1.1 thay vì hứa trong R1 (D-053). Thông báo chủ động còn bị chặn bởi căn cứ pháp lý (DEP-3) nên dù có năng lực cũng chưa bật được.

```mermaid
gantt
    title Release Roadmap (giả định, SIMULATED)
    dateFormat  YYYY-MM-DD
    axisFormat  %d/%m
    section R1 MVP
    Sprint 4 Build 1 (22 điểm)          :s4, 2027-02-15, 14d
    Sprint 5 Build 2 (26 điểm)          :s5, 2027-03-01, 14d
    Sprint 6 UAT và sửa lỗi             :s6, 2027-03-15, 14d
    Go-live R1                          :milestone, m1, 2027-03-29, 0d
    section Sau go-live
    R1.1 (22 điểm, chờ DEP-3)           :r11, 2027-04-12, 28d
    R2 (22 điểm)                        :r2, 2027-05-10, 28d
```

## Sprint Plan

**Giả định năng lực (SIMULATED, D-053):** đội build 5 người, velocity **28 điểm mỗi sprint** (khoảng 24 đến 32). Đây là giả định để kiểm tra khả thi, thay bằng velocity thật sau Sprint 4.

| Sprint | Thời gian | Nội dung | Story | Điểm | Tải so với 28 |
|---|---|---|---|---|---|
| 1 | W1-2, 2027-01-04 | Charter, dữ liệu, elicitation | Không (BA) | n/a | n/a |
| 2 | W3-4, 2027-01-18 | As-Is, phân tích, To-Be, gap | Không (BA) | n/a | n/a |
| 3 | W5-6, 2027-02-01 đến 02-14 | BRD, yêu cầu, SRS, wireframe, **backlog này**; cổng tuần 6; SPIKE-01 và SPIKE-02 (4 điểm, ngoài velocity của đội build); US-013 (playbook, tài liệu) | US-013 | 1 | n/a (BA) |
| 4 | W7-8, 2027-02-15 | Build 1: nhận sự kiện carrier, dòng thời gian, cờ seller, định nghĩa KPI, phân quyền | US-001, 002, 003, 004, 005, 006, 031, 033 | 22 (2 S, 5 M, 1 L) | 79% |
| 5 | W9-10, 2027-03-01 | Build 2: trần tháng, danh sách exception, leo thang, WISMO, căn cứ pháp lý, báo cáo lane | US-009, 010, 014, 015, 016, 017, 018, 020, 024, 029 | 26 (2 S, 8 M) | 93% |
| 6 | W11-12, 2027-03-15 | UAT, sửa lỗi, sẵn sàng go-live; không thêm story | Không | n/a | n/a |

Cộng Sprint 4 và 5 là **48 điểm = toàn bộ Must**, khớp bảng tổng hợp của PRIO-001 (src: `python src/delivery/build_backlog.py`).

**Thứ tự phụ thuộc trong sprint.**

| Story | Phụ thuộc | Hệ quả cho sprint |
|---|---|---|
| US-003, 004, 005 | SPIKE-01 (kênh dữ liệu từng carrier, DEP-1) | SPIKE-01 phải xong ở Sprint 3; nếu chưa, US-003 (5 điểm) có thể phải tách |
| US-001, 002, 006 | US-005 (từ điển mã trạng thái) cho dòng thời gian chuẩn | Làm US-005 trước trong Sprint 4 |
| US-031 | Không (từ điển KPI) | Phải xong trước US-009 và US-029 (cùng định nghĩa trễ BRL-001) |
| US-033 | Không | Làm đầu Sprint 4 vì mọi story sau ghi nhật ký kiểm toán |
| US-016 | US-003, 004, 005 (sự kiện) | Tạo exception NO_SCAN cần dòng thời gian |
| US-014, 015, 017, 018 | US-016 và BRL-005 | Làm sau US-016 trong Sprint 5 |
| US-024 | DEP-3 (Legal) | Là điều kiện cho US-021 đến US-023 ở R1.1 |
| US-009, 010, 029 | US-031 | Cần định nghĩa trễ thống nhất |

**Điểm spike.** SPIKE-01 và SPIKE-02 (2 điểm mỗi spike) chạy ở Sprint 3 do BA và IT Lead, không tính vào velocity 28 của đội build; SPIKE-03 (3 điểm) chạy sau go-live cùng R1.1 khi có dữ liệu thật. Spike không đạt thì xem phần Rủi ro: SPIKE-01 trễ làm US-003 có thể phải tách.

**Nếu velocity thật thấp hơn kế hoạch** (cắt theo thứ tự đã chốt ở PRIO-001): US-018, rồi phần hiển thị của US-029 (giữ phần số lượng), rồi US-017. Với velocity 24 (cận dưới), Sprint 5 thiếu 2 điểm: cắt US-018 (3 điểm) đủ bù. Ở velocity 32 (cận trên), Sprint 5 còn 6 điểm trống: có thể kéo US-011 (5 điểm) vào vì phụ thuộc của nó đã xong ở Sprint 4; khi đó R1.1 giảm còn 17 điểm.

## Definition of Ready

Một story được đưa vào sprint khi đủ **tất cả**:

1. Có dạng "As a … I want … so that …" và vai trò khớp persona hoặc SH-xx.
2. Có ít nhất hai tiêu chí chấp nhận Given / When / Then, dùng số đo và tên trạng thái cụ thể; tham số lấy từ BRL và NFR.
3. Truy được đến BR, UC và FR (một dòng trong `rtm.csv`).
4. Có điểm Fibonacci; story L (5 điểm) đã xem xét tách nhỏ.
5. Phụ thuộc đã xong hoặc có chủ sở hữu và ngày (ví dụ DEP-1, DEP-3).
6. Có wireframe hoặc trường dữ liệu tham chiếu (SCR-xx, DD-001) khi story có giao diện.
7. Product Owner (SH-02 hoặc người được ủy quyền) đã xác nhận ưu tiên MoSCoW.
8. Với story chạm dữ liệu cá nhân: yêu cầu LGPD đã nêu (BRL-019, NFR-007, NFR-009).

## Definition of Done

Một story xong khi đủ **tất cả**:

1. Mọi tiêu chí chấp nhận có test case tương ứng (TC-xxx) và test **Pass**; mỗi story có ít nhất một dòng trong `rtm.csv` với TC_ID đã điền (T15).
2. Không còn defect mức Cao hoặc Nghiêm trọng mở liên quan story (`defect-log.csv`).
3. Đáp ứng NFR gắn với story (hiệu năng, phân quyền, kiểm toán) hoặc ghi ngoại lệ có chủ sở hữu.
4. Quy tắc nghiệp vụ dùng tham số cấu hình, không gắn cứng trong mã. **R1:** tham số (trần 8.0%, hạn leo thang, ngưỡng R, ngưỡng NO_SCAN) nằm trong một bảng cấu hình do Admin sửa; US-033 phủ phần tối thiểu của FR-036 (lưu giá trị kèm lịch sử, kiểm tra miền hợp lệ, nhật ký bất biến giá trị cũ và mới) và FR-035; phê duyệt của Head of Transportation làm ngoài hệ thống theo quy trình. **R1.1:** màn hình cấu hình có phê duyệt trong hệ thống và mô phỏng 30 ngày (US-032, phần còn lại của FR-036, SCR-07).
5. Nhật ký truy cập dữ liệu cá nhân hoạt động với story chạm dữ liệu khách (NFR-009).
6. Tài liệu người dùng hoặc ghi chú vận hành cập nhật; `rtm.csv` và `decision-log.md` cập nhật.
7. Product Owner nghiệm thu trên môi trường UAT và ký theo mẫu của UAT plan.
8. Số liệu hiển thị khớp định nghĩa KPI (BRL-001) và baseline BC-001 khi áp dụng.

## Rủi ro của kế hoạch

| Rủi ro | Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Velocity 28 điểm chưa kiểm chứng | Sprint 5 tải 93% có thể trượt | Cắt theo thứ tự US-018, US-029 (phần hiển thị), US-017; đo velocity thật sau Sprint 4 và lập lại kế hoạch |
| Cổng tuần 6 chọn dừng ở OPT-A | Phần lớn Must cần công cụ không được xây trong Phase 1 | Phase 1a chỉ phủ US-006, 013, 017, 018, 031 (PRIO-001); R1 thu hẹp tương ứng |
| Chưa có phê duyệt Legal (DEP-3) | Không bật được thông báo chủ động | R1.1 chỉ khởi động sau SPIKE-02; hàng đợi nội bộ (US-014 đến 018) không phụ thuộc |
| Tham số chỉ sửa được qua Admin ở R1 (US-032 thuộc R1.1) | Đổi ngưỡng chậm, nguy cơ sửa không phê duyệt | Nhật ký kiểm toán của US-033 và phê duyệt ngoài hệ thống ghi trong RACI |
| Kênh dữ liệu carrier khác giả định (DEP-1) | US-003 phình to | SPIKE-01 ở Sprint 3; kênh tệp và biểu mẫu (US-004) là phương án dự phòng |

## Jira import notes

Chưa import thử trên một Jira thật (không có tài khoản trong dự án này), nên các bước dưới đây theo tài liệu import CSV của Jira Cloud và cần kiểm tra khi làm thật.

1. Mở **Settings (hoặc Projects) → System → External system import → CSV**, chọn `deliverables/08-delivery/backlog-jira.csv`. Tệp UTF-8, dấu phẩy, mọi ô đặt trong dấu nháy kép nên dấu phẩy và xuống dòng trong Description không làm vỡ cột.
2. Chọn dự án đích (ví dụ khóa `CTW`), bỏ chọn "Map field value" cho cột không dùng.
3. Ánh xạ cột:

| Cột CSV | Trường Jira | Ghi chú |
|---|---|---|
| Issue Id | Issue Id | Số nguyên, dùng làm khóa để nối Parent |
| Issue Type | Issue Type | Epic, Story, Task đều có sẵn trong dự án mặc định |
| Summary | Summary | Bắt đầu bằng `[US-xxx]`, `[EP-xx]` hoặc `[SPIKE-xx]` để truy ngược về tài liệu |
| Description | Description | Chứa story, tiêu chí Gherkin và dòng `Traces:` |
| Priority | Priority | Highest (Must), High (Should), Medium (Could) |
| Labels | Labels | `backlog-jira.csv` giữ một cột Labels với các nhãn cách nhau bằng khoảng trắng (đúng cột chuẩn của task); Jira CSV import đọc mỗi cột Labels là một nhãn nên **import `backlog-jira-import.csv`**, tệp cùng dữ liệu với 4 cột Labels lặp lại |
| Epic Name | Epic Name | Chỉ có trong `backlog-jira-import.csv` (bằng Summary của Epic); dự án company-managed bắt buộc trường này cho Epic. Nếu dùng `backlog-jira.csv`, ánh xạ cột Summary vào Epic Name hoặc điền tay |
| Parent | Epic Link (dự án company-managed) hoặc Parent (team-managed) | Giá trị là Issue Id của Epic |
| Story Points | Story point estimate (hoặc Story Points) | Chỉ có ở Story và Task |

4. Sau khi import, tạo 6 sprint trong bảng Scrum, kéo story theo nhãn `Sprint-4` và `Sprint-5` vào đúng sprint (nhãn là gợi ý; Jira CSV import không tự tạo sprint).
5. Chụp ảnh backlog và board cho portfolio; ghi rõ dữ liệu là **SIMULATED**.

## Tài liệu liên quan

- US-012, US-031 và US-033 không gắn UC vì là yêu cầu cấu hình, KPI và bảo mật không có luồng người dùng riêng; chúng truy theo FR trong `rtm.csv`.
- Backlog và RTM sinh bằng `src/delivery/build_backlog.py` (chạy lại được, kết quả giống nhau).
- RTM (`rtm.csv`): cột TC_ID để trống đến T15; hai dòng `Out of Scope` ghi phần của PP-05 và PP-07 mà BRD đã loại khỏi Phase 1.

---
id: PRIO-001
title: Prioritisation (MoSCoW)
version: 1.2
status: Draft
author: Lead BA
date: 2027-03-19
related: [BRD-001, US-DOC-001, GAP-REG-001, OPT-ANALYSIS-001, ELS-001, CHARTER-001]
---

# Prioritisation

> **SIMULATED / giả định:** giá trị (H, M, L) là đánh giá của BA dựa trên mục tiêu G-xx và mức pain point; "điểm tương đối" là đơn vị ước lượng phụ (S = 1, M = 3, L = 5), không phải velocity. Phân bổ sprint là đề xuất, kiểm tra với năng lực đội ở T13. Ưu tiên story kế thừa ưu tiên BR ở BRD-001 (D-043). Xem D-044.

## MoSCoW

**Quy tắc kế thừa:** story nhận mức cao nhất trong các BR **Must** mà nó là story duy nhất hoặc chính phục vụ; story phục vụ BR Should nhận Should; story phục vụ BR Could nhận Could. Story cấu hình (US-032) là Should vì giá trị ban đầu có thể đặt khi triển khai.

| US | Epic | BR | Giá trị | Size | MoSCoW | Release / Sprint |
|---|---|---|---|---|---|---|
| US-001 | EP-01 | BR-001 | H (G-04) | M | **Must** | R1, Sprint 4 |
| US-002 | EP-01 | BR-001, BR-012 | H (G-04) | S | **Must** | R1, Sprint 4 |
| US-003 | EP-01 | BR-002 | H (G-03, R-01) | L | **Must** | R1, Sprint 4 |
| US-004 | EP-01 | BR-002 | H (R-02) | M | **Must** | R1, Sprint 4 |
| US-005 | EP-01 | BR-002 | H | M | **Must** | R1, Sprint 4 |
| US-006 | EP-01 | BR-003 | H (G-01, G-02) | M | **Must** | R1, Sprint 4 |
| US-007 | EP-01 | BR-004 | M | M | **Should** | R2 |
| US-008 | EP-01 | BR-005 | L | S | **Could** | Backlog |
| US-009 | EP-02 | BR-006 | H (G-01) | M | **Must** | R1, Sprint 5 |
| US-010 | EP-02 | BR-006, BR-008 | H (G-01) | M | **Must** | R1, Sprint 5 |
| US-011 | EP-02 | BR-007 | H (G-03), rủi ro khả thi | L | **Should** | R1.1 (trước đây R1 stretch, D-053) |
| US-012 | EP-02 | BR-007 | H (G-03) | M | **Should** | R1.1 (trước đây R1 stretch, D-053) |
| US-013 | EP-02 | BR-008 | M (G-01, G-02) | S | **Should** | R1 (tài liệu, Phase 1a) |
| US-014 | EP-03 | BR-009 | H (G-01) | M | **Must** | R1, Sprint 5 |
| US-015 | EP-03 | BR-009 | H | S | **Must** | R1, Sprint 5 |
| US-016 | EP-03 | BR-009 | H | M | **Must** | R1, Sprint 5 |
| US-017 | EP-03 | BR-010 | H | M | **Must** | R1, Sprint 5 |
| US-018 | EP-03 | BR-010 | M | M | **Must** | R1, Sprint 5 |
| US-019 | EP-03 | BR-011 | M | M | **Should** | R2 |
| US-020 | EP-04 | BR-012 | H (G-04) | S | **Must** | R1, Sprint 5 |
| US-021 | EP-04 | BR-013 | M (G-04) | L | **Should** | R1.1 (trước đây R1 stretch, D-053) |
| US-022 | EP-04 | BR-013 | M (G-04) | M | **Should** | R1.1 (trước đây R1 stretch, D-053) |
| US-023 | EP-04 | BR-013 | M | M | **Should** | R1.1 (trước đây R1 stretch, D-053) |
| US-024 | EP-04 | BR-014 | H (điều kiện pháp lý) | M | **Must** | R1, Sprint 5 |
| US-025 | EP-05 | BR-015 | M | L | **Should** | R2 |
| US-026 | EP-05 | BR-016 | M | M | **Should** | R2 |
| US-027 | EP-05 | BR-016 | M | M | **Should** | R2 |
| US-028 | EP-05 | BR-017 | L | M | **Could** | Backlog |
| US-029 | EP-06 | BR-018 | H (G-01, G-02) | M | **Must** | R1, Sprint 5 |
| US-030 | EP-06 | BR-019 | L | M | **Could** | Backlog |
| US-031 | EP-06 | BR-020 | H (D-006) | S | **Must** | R1, Sprint 4 |
| US-032 | EP-07 | BR-007, BR-009, BR-013 | M | M | **Should** | R1.1 (trước đây R1 stretch, D-053) |
| US-033 | EP-07 | BR-010, BR-014 | H (LGPD, kiểm toán) | M | **Must** | R1, Sprint 4 |
| US-034 | EP-04 | BR-021 | L (G-04 trần thấp, CR-001) | L | **Should** | R2 (CR-001, hoãn) |

### Won't have (trong Phase 1)

| Hạng mục | Lý do | Nguồn |
|---|---|---|
| Mô hình dự đoán học máy cho cờ rủi ro | Dữ liệu thật của Atlas chưa có; quy tắc đơn giản là bước đầu | RC-02, D-038 |
| Phạt carrier tự động | Cần Finance và quan hệ carrier; chỉ có quy trình ba bước | BRL-015, C-02 |
| Chức năng đổi ngày hứa cho khách | Quyết định của COO và Vận tải | BRL-020, C-05 |
| Kênh thông báo thứ hai (ngoài kênh đầu tiên Legal phê duyệt) | Mở rộng sau khi có kết quả giai đoạn thử | BR-013, OQ-06 |
| Ứng dụng mobile, WMS, tối ưu tuyến, billing | Ngoài phạm vi charter | CHARTER-001, BRD-001 |
| Nhiều client marketplace | Phase 2 | BRD-001 |

### Tổng hợp

| Mức | Số story | Điểm tương đối (S = 1, M = 3, L = 5) |
|---|---|---|
| Must | 18 (US-001, 002, 003, 004, 005, 006, 009, 010, 014, 015, 016, 017, 018, 020, 024, 029, 031, 033) | 48 (4 S, 13 M, 1 L) |
| Should | 13 (US-007, 011, 012, 013, 019, 021, 022, 023, 025, 026, 027, 032, 034) | 45 (1 S, 8 M, 4 L) |
| Could | 3 (US-008, 028, 030) | 7 (1 S, 2 M) |
| Won't | 6 hạng mục ngoài phạm vi | n/a |
| **Tổng** | **34 story** | **100** |

## Rationale

**Giá trị so với effort.** Các Must có giá trị cao (G-01, G-02, G-04) và effort chủ yếu M (13 trong 18 story); chỉ US-003 (nhận sự kiện từ carrier có kênh số) là L. Các Should L (US-011 cờ AT_RISK, US-021 thông báo mức 1, US-025 scorecard) có giá trị trung bình đến cao nhưng effort lớn hoặc rủi ro cao, nên đặt ngoài đường găng của R1.

**Dựa trên bằng chứng.**
- Cờ AT_RISK (US-011, US-012) là **Should** dù G-03 là mục tiêu charter: sáu quy tắc chỉ dùng thông tin pickup không đạt (precision tối đa 32.82%, recall tối đa 65.79%; src: `11_early_warning_feasibility.csv`, Finding 8 của AR-001), nên chưa nên đưa vào đường găng. Danh sách exception theo mức ưu tiên, cờ NO_SCAN và cờ seller muộn (Must) tạo giá trị trước mà không cần chứng minh G-03.
- Cờ seller bàn giao muộn (US-006) là **Must** vì chi phí thấp, tín hiệu sớm và có triệu chứng thật 20.82% so với 5.38% (3.87 lần); không cam kết giảm nhân quả (D-041).
- Báo cáo lane (US-029) là **Must** vì RJ có nhiều đơn trễ nhưng chủ yếu do tháng spike (68.54%), trong khi Northeast trễ cả ngoài spike (9.77%); tỷ lệ một mình dễ gây hiểu sai (src: `14_priority_states_spike_split.csv`).

**Phụ thuộc kỹ thuật và thứ tự.**
- **US-031 không phụ thuộc US-008 (Could):** phần tối thiểu của cờ DQ ở R1, tức loại bản ghi sai thứ tự khỏi KPI ngay khi tiếp nhận (FR-006), được phủ bởi US-031 AC-3 (Must, BR-020); báo cáo DQ hằng tuần và cờ hiển thị là phần của US-008 (Could, BR-005). Không đổi ưu tiên BR-005.
- US-003, US-004, US-005 (nhận và chuẩn hóa sự kiện) phải xong trước US-001, US-011, US-016: không có dòng thời gian thì không có trạng thái SLA và exception NO_SCAN. Đó là lý do Sprint 4 (Build 1) tập trung nhận sự kiện (CHARTER-001).
- US-014 đến US-018 phụ thuộc US-016 (tạo exception) và quy tắc ưu tiên (BRL-005).
- US-021 đến US-023 phụ thuộc US-011 (cờ AT_RISK) **và** US-024 (căn cứ pháp lý, DEP-3); nếu Legal chưa phê duyệt, nhóm thông báo không được bật dù xây xong.
- US-033 (phân quyền và kiểm toán) làm ở Sprint 4 vì mọi story sau đó ghi nhật ký.

**Phân bổ sprint (đề xuất).**

| Sprint | Story | Điểm tương đối |
|---|---|---|
| 4 (W7-8, Build 1) | US-001, 002, 003, 004, 005, 006, 031, 033 | 22 (2 S, 5 M, 1 L) |
| 5 (W9-10, Build 2) | US-009, 010, 014, 015, 016, 017, 018, 020, 024, 029 | 26 (2 S, 8 M) |
| 6 (W11-12) | UAT, sửa lỗi, sẵn sàng go-live; không thêm story mới | n/a |

Hai sprint build mang 48 điểm tương đối (22 ở Sprint 4 và 26 ở Sprint 5) cho **toàn bộ Must**; chưa có velocity thực của đội, nên phải kiểm tra ở T13 và, nếu không đủ, cắt theo thứ tự: US-018, US-029 (giữ phần số lượng), US-017.

**Điều kiện cắt khi chi phí vượt ngưỡng.** BC-001 cho phép chi phí build tối đa R$ 102,856.70 (D-012). Nếu báo giá vượt, **cắt Should trước** (US-011, 012, 021 đến 023, 025 đến 027, 032, 007, 019), rồi Could; giữ Must. Điều này khớp Lean MVP của GAP-REG-001 (Must: GAP-01, 02, 03, 05, 06, 12).

**Phase 1a (OPT-A) và Phase 1b (OPT-C).** US-006 (danh sách thủ công), US-013 (playbook), US-017 và US-018 (quy trình leo thang, thẩm quyền) và US-031 (từ điển KPI) có thể bắt đầu bằng bảng tính và quy trình ở Phase 1a; mọi story còn lại cần công cụ ở Phase 1b (bảng "BR theo phase" ở BRD-001).

**Giải quyết xung đột stakeholder (ELS-001).**

| Xung đột | Cách ưu tiên xử lý |
|---|---|
| C-01 CS và Hub Ops về cảnh báo | Hàng đợi nội bộ chặt (US-014 đến 018) là Must; thông báo khách (US-021 đến 023) là Should với hai mức, CS duyệt ở giai đoạn thử và đo báo sai (US-023) |
| C-02 Phạt và quan hệ carrier | Scorecard và cảnh báo (US-025 đến 027) là Should; không có phạt tự động (Won't); Finance duyệt (BRL-015) |
| C-03 Phạm vi tích hợp | US-003, US-004, US-005 gom nhận sự kiện theo ba kênh (số, tệp, nhập tay biểu mẫu); không tích hợp thêm kênh |
| C-04 KPI tổng và theo lane | US-029 (hai tầng) và US-031 (một định nghĩa) đều là Must |
| C-05 Ngày hứa | US-030 chỉ là báo cáo (Could); Won't với chức năng đổi ngày hứa |

**Rủi ro chính của kế hoạch ưu tiên.** (1) 48 điểm Must trong hai sprint chưa kiểm chứng bằng velocity. (2) Nếu cổng tuần 6 chọn dừng ở OPT-A, các story cần công cụ (phần lớn Must) không được xây trong Phase 1 và Phase 1a chỉ phủ các story ghi ở mục trên. (3) Tham số quy tắc (D-044) là giả định nên các tiêu chí chấp nhận có thể phải đổi sau khi đo trên dữ liệu thật.

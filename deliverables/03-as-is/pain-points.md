---
id: PP-REG-001
title: Pain Point Register (As-Is)
version: 1.3
status: Draft
author: Lead BA
date: 2027-01-19
related: [ASIS-001, ELS-001, STK-001, CHARTER-001]
---

# Pain Point Register

> **SIMULATED:** phần "ai bị ảnh hưởng và cảm nhận" đến từ phỏng vấn SIMULATED (F-xx trong ELS-001). Mỗi pain point còn có cột bằng chứng dữ liệu; nhãn **(thật)** là dữ liệu public Olist, **(SIMULATED)** là dữ liệu sinh ở T03/T04. Một pain point chỉ có bằng chứng SIMULATED là **giả thuyết** cho tới khi dữ liệu thật của Atlas xác nhận.

## Rating Scale

Frequency (F) và Impact (I) chấm 1 đến 3; **Severity = F × I**: High ≥ 6, Medium 3 đến 5, Low ≤ 2. Cột Frequency ghi số đo và ngưỡng tương ứng; áp dụng cùng một tiêu chí cho mọi PP (đã rà lại sau review T06 cycle 1, xem D-037).

| Điểm | Frequency | Impact |
|---|---|---|
| 3 | Xảy ra ở ≥ 10% đơn/lô (của nhóm bị ảnh hưởng) hoặc hằng ngày | Làm hỏng cam kết với khách hoặc client, hoặc gây chi phí trực tiếp |
| 2 | 2% đến 10% đơn/lô, hoặc hằng tuần | Làm chậm xử lý hoặc tăng công sức, chưa hỏng cam kết |
| 1 | < 2% đơn/lô, hoặc hằng tháng | Khó chịu nhưng có cách khắc phục |

## Pain Point Register

| ID | Description | Process step | Affected stakeholders | Evidence (F-xx / data) | Frequency | Impact | Severity |
|---|---|---|---|---|---|---|---|
| PP-01 | Exception (giao thất bại, thất lạc, sai tuyến) được phát hiện muộn và thường nhờ carrier hoặc khách báo, không có cảnh báo sớm | 5. Xử lý ngoại lệ (M4) | Hub Ops, CS, khách | F-04; 32.64% exception phát hiện sau 24 giờ, p90 44.58 giờ; LOST trung vị 30.58 giờ (SIMULATED, src: `signals/detection_lag_summary.csv`, `signals/exception_detection_lag.csv`) | 2 (6.63% lô có exception, thuộc 2–10%; src: `metrics/sim_exception_rate.csv`) | 3 | 6, High |
| PP-02 | Không có dòng thời gian chung của một lô; CS mở 3 đến 4 công cụ để trả lời một ticket WISMO | 6. Trả lời WISMO (M5) | CS, khách | F-01, F-05; WISMO 60.64% ticket, 5.89 / 100 đơn (SIMULATED, src: `signals/ticket_mix.csv`, `signals/tickets_per_100_orders.csv`); xử lý ticket WISMO trung vị 36.12 giờ elapsed (SIMULATED, src: `metrics/sim_ticket_handling.csv`). Ghi chú: 5.89 là đầu ra generator, baseline G-04 vẫn là 5.86 (D-035); 5,755 ticket WISMO ở `ticket_mix.csv` là toàn bộ, còn 5,753 ở `sim_ticket_handling.csv` chỉ gồm ticket đã đóng (2 ticket WISMO chưa đóng) | 2 (5.89% đơn có ticket WISMO, thuộc 2–10%) | 2 | 4, Medium |
| PP-03 | Dữ liệu trạng thái từ carrier rời rạc (API, CSV, email, nhập tay); một phần sự kiện phải nhập tay | 2, 4. Hub gốc, last-mile (M1, M3) | Hub Ops, IT, Carrier Manager | F-08; MANUAL 10.35% sự kiện, C04 50.28% last-mile nhập tay (SIMULATED, src: `signals/event_source_mix.csv`, `signals/last_mile_manual_by_carrier.csv`) | 3 (10.35% sự kiện nhập tay, ≥ 10%) | 2 | 6, High |
| PP-04 | Các tháng đột biến không có cảnh báo sớm hoặc kế hoạch năng lực; chỉ một trong ba tháng spike trùng đỉnh sản lượng | Toàn chuỗi, nhất là 2. 3. 4. | COO, Vận tải, client marketplace | F-02, F-14; 2017-11: 12.40% (7,288 đơn, tháng nhiều đơn nhất, nên khớp đỉnh tải); 2018-02: 14.13% và 2018-03: 18.96% (6,555 và 7,003 đơn, thấp hơn 2017-11, nên **không** khớp đỉnh tải) (thật, src: `deliverables/00-project/cost_outputs/late_by_month.csv`); hai tháng 2018 chiếm 55.3% đơn trễ của cửa sổ 2018-01..08. Xác nhận bởi T07 (src: `deliverables/04-analysis/results/13_otd_summary.csv`) (src: `deliverables/00-project/business-case.md`) | 1 (3 trong 20 tháng là spike: 2017-11, 2018-02, 2018-03) | 3 | 3, Medium |
| PP-05 | Các bang Northeast và North trễ cao kéo dài; năng lực carrier vùng không co giãn | 3, 4. Line-haul, last-mile | Vận tải, Carrier Manager, khách vùng đó | F-03, F-14; MA 19.94%, CE 19.12%, PA 16.56%, BA 14.08% so với SP 5.00% (thật, 2018-01..08, src: `signals/late_pct_by_state_window.csv`). **Cập nhật T07:** Northeast trễ 9.77% ngoài tháng spike (thường trực) và 27.36% trong spike; RJ có 871 đơn trễ (21.36%, nhiều hơn Northeast 674) nhưng 68.54% rơi vào hai tháng spike và ngoài spike chỉ 5.96%, nên RJ chủ yếu là hiệu ứng spike (PP-04) chứ không phải lane thường trực (src: `deliverables/04-analysis/results/12_late_volume_by_region.csv`, `14_priority_states_spike_split.csv`) | 3 (Northeast 14.44% trễ, ≥ 10% trong nhóm bị ảnh hưởng; src: `signals/late_pct_by_state_window.csv`) | 2 | 6, High |
| PP-06 | Seller bàn giao cho carrier sau hạn và Atlas không thấy tín hiệu này sớm; đơn bị ảnh hưởng trễ cao gấp 3.87 lần (2.13 đến 4.59 lần theo vùng) | 1. Seller bàn giao | Seller Success, Vận tải, khách | F-16; 9.35% mặt hàng giao sau hạn seller; đơn seller trễ 20.82% (8,711 đơn) so với 5.38% (87,758 đơn) (thật, src: `signals/seller_handover_after_deadline.csv`, `signals/late_pct_by_seller_handover.csv`). **Cập nhật T07:** khoảng cách còn ở mọi vùng và category kiểm tra nhưng hẹp lại ở Northeast (24.55% so với 11.52%, 2.13 lần), ví dụ Southeast 21.13% so với 4.60% (4.59 lần) (src: `deliverables/04-analysis/results/07_seller_handover_vs_late.csv`) | 2 (9.03% đơn: 8,711 / 96,470, thuộc 2–10%) | 3 | 6, High |
| PP-07 | Ngày hứa chưa hiệu chỉnh theo lane; trung vị hứa dài hơn thực tế rất nhiều nên có thể che vấn đề và giảm tính cạnh tranh. **Xung đột:** COO không đồng ý đọc đó là "đệm quá lớn" vì trung vị che đuôi Northeast (C-05, DS-1 trong ELS-001); hiệu chỉnh nên theo hướng giữ hoặc kéo dài ở vùng đuôi dài và chỉ cân nhắc rút ngắn ở vùng nhanh như SP, hướng cụ thể do T07 (AQ-05) xác định. **Cập nhật T07:** p90 thực tế Northeast 33.11 ngày so với ngày hứa trung vị 30.19 ngày, Southeast 19.62 so với 21.27 ngày, nên đệm không đồng đều (src: `deliverables/04-analysis/results/05_promise_buffer.csv`) | Định ngày hứa (ngoài chuỗi vật lý) | COO, Vận tải, marketplace | F-13, C-05; trung vị hứa 23.23 ngày so với giao thực 10.22 ngày (thật, src: `deliverables/01-data/profile_outputs/delivered_lead_times.csv`) | 3 (ảnh hưởng mọi đơn) | 1 | 3, Medium |
| PP-08 | Scorecard carrier làm thủ công từ email và file, tốn nhiều ngày mỗi tháng, hay bị carrier phản bác; so sánh không công bằng theo vùng | Báo cáo carrier (sau bước 4) | Carrier Manager, Finance, Vận tải | F-09; late% theo carrier 4.04 đến 12.91 nhưng vùng phục vụ khác nhau (SIMULATED, src: `signals/late_pct_by_carrier_synthetic.csv`) | 1 (hằng tháng) | 2 | 2, Low |
| PP-09 | **Giả thuyết:** lô nằm chờ ở hub trung chuyển; SP là điểm tập trung (từ phỏng vấn INT-02, INT-05). Không có bằng chứng vận hành: các số bên cạnh chỉ phản ánh tham số thiết kế của generator và thời gian chặng hub là nội suy (D-025, D-036) | 2, 3. Hub, line-haul (M2) | Hub Ops, Vận tải | F-10; SP 70.03% lô xuất phát, 61.91% cross-hub (SIMULATED, src: `signals/origin_hub_share.csv`, `signals/cross_hub_share.csv`) | 2 (giả thuyết, chưa có số đo; chỉ ước lượng theo tỷ lệ cross-hub) | 2 | 4, Medium |
| PP-10 | Khách không được báo chủ động khi đơn sắp trễ; chính sách ngưỡng cảnh báo chưa được thống nhất | 4. Last-mile (sau khi phát hiện) | CS, khách | F-07; điểm review đơn trễ 2.27 so với 4.29 đúng hạn (thật, src: `deliverables/01-data/profile_outputs/review_by_lateness.csv`); 62.42% đơn trễ chấm 1 đến 2 sao | 2 (6.77% đơn trễ, thuộc 2–10%) | 2 | 4, Medium |
| PP-11 | Chi phí của trễ phân tán nhiều sổ, không ai cộng; phạt SLA là giả định lớn nhất | Hậu xử lý, báo cáo tài chính | Finance, COO | F-06; chi phí mô phỏng R$156,286.62 / năm, R$95,116.62 không có phạt SLA (SIMULATED, src: `deliverables/00-project/cost_outputs/cost_of_problem.csv`) | 2 (4,078 đơn trễ / 8 tháng, tức 7.73%) | 2 | 4, Medium |
| PP-12 | Dấu thời gian đầu quy trình không nhất quán: một số đơn có pickup trước approved | 1. Bàn giao (đo lường) | Phân tích, IT | Bằng chứng dữ liệu: 1.40% đơn đã giao (thật, src: `deliverables/03-as-is/metrics/real_pickup_before_approved.csv`); 1,398 lô tương ứng ở dữ liệu giả lập (src: `deliverables/01-data/synthetic_outputs/validation_metrics.csv`, `DQ_PICKUP_BEFORE_APPROVED`) | 1 (1.40% đơn, < 2%) | 2 | 2, Low |

## Pain Point Summary

| Mức | Pain point |
|---|---|
| High (6) | PP-01, PP-03, PP-05, PP-06 |
| Medium (3 đến 5) | PP-02 (4), PP-04 (3), PP-07 (3), PP-09 (4), PP-10 (4), PP-11 (4) |
| Low (≤ 2) | PP-08 (2), PP-12 (2) |

**Phân loại độ tin cậy bằng chứng:**

- **Có triệu chứng trên dữ liệu thật** (kiểm ở T07): PP-04, PP-05, PP-06, PP-07, PP-10 (phần review), PP-12. Triệu chứng thật chưa đồng nghĩa nguyên nhân đã được chứng minh (xem `root-cause.md`).
- **Chỉ dữ liệu SIMULATED hoặc phỏng vấn** (giả thuyết): PP-01, PP-02, PP-03, PP-08, PP-09, PP-11. Với PP-09 không có bằng chứng vận hành nào ngoài lời kể.

PP-04 đạt Medium theo thang vì tần suất thấp (3 trong 20 tháng), nhưng nó tập trung đơn trễ vào vài tháng nên vẫn là ưu tiên cao về giá trị; xử lý ở `root-cause.md` (RC-02, RC-05) và T08. PP-04 và PP-06 là hai pain point có triệu chứng thật mạnh nhất vì chạy trên dữ liệu public không qua sinh dữ liệu.

## Mapping tới Finding và Persona

| PP | Finding (ELS-001) | Persona bị ảnh hưởng (PER-001) |
|---|---|---|
| PP-01 | F-04 | Control Tower Operator, End Customer |
| PP-02 | F-01, F-05 | Customer Service Agent |
| PP-03 | F-08 | Control Tower Operator, Carrier Relationship Manager |
| PP-04 | F-02, F-14 | Control Tower Operator |
| PP-05 | F-03, F-14 | Carrier Relationship Manager, End Customer |
| PP-06 | F-16 | Control Tower Operator |
| PP-07 | F-13 | Control Tower Operator (quản lý) |
| PP-08 | F-09 | Carrier Relationship Manager |
| PP-09 | F-10 | Control Tower Operator |
| PP-10 | F-07 | Customer Service Agent, End Customer |
| PP-11 | F-06 | Quản lý tài chính (SH-06) |
| PP-12 | (dữ liệu) | Phân tích viên |

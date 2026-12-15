---
id: CHARTER-001
title: Project Charter — Shipment Visibility & Exception Management (Control Tower), Phase 1
version: 1.0
status: Draft
author: Lead BA
date: 2026-12-15
related: [DATA-PROFILE-001, DEC-LOG, BC-001]
---

## Background

**Atlas Fulfillment** (công ty **SIMULATED**) là 3PL tại Brazil phục vụ một marketplace client. Mô hình vận hành: (1) *first-mile*: nhận hàng tại seller; (2) *cross-dock*: phân loại tại 1 trong 6 hub (SP, RJ, MG, PR, BA, PE); (3) *line-haul*: chuyển hàng giữa hub; (4) *last-mile*: giao qua 1 trong 5 carrier đối tác (SIMULATED). Lịch sử đơn hàng 2016–2018 của client là Olist Public Dataset (dữ liệu thật, ẩn danh).

Hiện không có góc nhìn thống nhất về trạng thái vận đơn: thông tin tracking nằm ở portal riêng của từng carrier, email và bảng tính. Ngoại lệ (giao thất bại, sai tuyến, hư hỏng) được phát hiện muộn và xử lý thủ công. Sponsor là COO (Ricardo Alves, SIMULATED). Dự án chạy 12 tuần theo Scrum (sprint 2 tuần).

## Problem Statement

**Vấn đề** thiếu khả năng theo dõi vận đơn end-to-end và quản lý ngoại lệ chủ động **ảnh hưởng đến** khách hàng cuối, đội customer service và đội vận hành hub/carrier; **tác động** là các đợt giao trễ đột biến so với ngày hứa hẹn, review thấp và chi phí xử lý phát sinh. **Một giải pháp thành công sẽ** cho một timeline thống nhất cho mỗi shipment, cảnh báo sớm rủi ro SLA để cắt các tháng đột biến, hàng đợi exception có quy trình xử lý và thông báo chủ động cho khách.

Baseline từ dữ liệu thật (đơn delivered, định nghĩa trễ D-006). Tất cả số tháng lấy từ `deliverables/00-project/cost_outputs/late_by_month.csv` và `baseline_metrics.csv` (ghi tắt `co/`):

- **7.73%** đơn giao trễ trong 8 tháng đầy đủ gần nhất (đơn mua 2018-01..2018-08: 4,078/52,777); toàn bộ dữ liệu là **6.77%** (6,534/96,470) (src: `co/baseline_metrics.csv`, `deliverables/01-data/profile_outputs/key_metrics.csv`).
- **Vấn đề do đột biến chi phối, không phải mức trung bình.** Hai tháng 2018-02 (14.13%) và 2018-03 (**18.96%**) chiếm **55.3%** số đơn trễ của cửa sổ; các tháng còn lại trễ **4.65%** và 5 tháng gần nhất (2018-04..08) chỉ **4.42%**. Từ 2017-01 có **3/20** tháng vượt 8.0% (2017-11: 12.40%, 2018-02, 2018-03) (src: `co/late_by_month.csv`, `co/baseline_metrics.csv`). Hệ quả: mục tiêu "giảm trung bình xuống 5%" sẽ chỉ là hồi quy về trung bình (D-011); mục tiêu đúng là **cắt các tháng đột biến**.
- Vùng Northeast trễ **14.44%** trong cửa sổ (12.72% toàn bộ dữ liệu) so với **6.95%** ở Southeast (src: `co/baseline_by_region.csv`).
- **Toàn bộ dữ liệu 2016–2018:** điểm review trung bình đơn trễ **2.27** so với **4.29** đơn đúng hạn; **62.42%** đơn trễ nhận 1–2 sao so với **9.27%** (src: `deliverables/01-data/profile_outputs/review_by_lateness.csv`, `co/baseline_metrics.csv`). **Trong cửa sổ 2018-01..08** các tỷ lệ này là **62.94%** và **9.28%** (src: `co/baseline_metrics.csv`); G-05 dùng số của cửa sổ để nhất quán với G-01.
- Đơn trễ giao chậm trung vị **7.53 ngày** so với ngày hứa, p90 **22.88 ngày** (src: `deliverables/01-data/profile_outputs/key_metrics.csv`).

## Business Objectives

Mỗi mục tiêu theo SMART; T+n = n tháng sau go-live. Cách chọn target: D-011 và D-021 trong decision-log.

| ID | Objective | Specific / Measurable | Time-bound | Rationale cho target |
|---|---|---|---|---|
| G-01 | Cắt các tháng giao trễ đột biến | **Không tháng nào có tỷ lệ trễ > 8.0%** (định nghĩa D-006). Baseline: 3/20 tháng vượt, tệ nhất 18.96% | T+9 (bao gồm đợt cao điểm tháng 11 đầu tiên) | Các tháng không đột biến đã ở 4.65%, nên lợi ích của giải pháp nằm ở đỉnh; trần 8.0% cắt các đỉnh 12–19%; kịch bản độ nhạy 10% và 6% (D-011) |
| G-02 | Giảm tỷ lệ trễ ở Northeast | Từ **14.44%** xuống **≤ 9.4%** | T+6 | Đóng 2/3 khoảng cách tới Southeast (6.95%); không đòi bằng Southeast vì khoảng cách lane (D-021) |
| G-03 | Gắn cờ rủi ro SLA sớm và chính xác | **Recall ≥ 80%** shipment trễ được gắn cờ ≥ 24 giờ trước ngày hứa **và precision ≥ 40%** (tỷ lệ cờ dẫn tới trễ thực). Baseline: chưa có cơ chế gắn cờ (giả định, D-021) | T+3 | Precision ≥ 40% tương đương lift khoảng 5 lần so với tỷ lệ trễ nền 7.73%; không cờ ồ ạt (R-03). Đo trên lớp synthetic (có tracking event) ở T14/T15 vì Olist không có event |
| G-04 | Giảm contact WISMO | Giảm **≥ 30%** tổng ticket WISMO trên 100 đơn so với baseline **5.86** (SIMULATED, D-009), tức **≤ 4.10** | T+6 | Kịch bản base cho 3.62 (−38.2%) gồm cả hiệu ứng giảm trễ (G-01) và visibility cho đơn đúng hạn; lợi ích tiền chỉ tính một lần trong business case (D-021) |

G-05 (chỉ số kéo theo, không phải mục tiêu độc lập): tỷ lệ review 1–2 sao của đơn delivered trong cửa sổ là **13.37%** và kỳ vọng còn khoảng **12.24%** nếu G-01 đạt theo kịch bản base, tính từ tỷ lệ 1–2 sao có điều kiện trong cùng cửa sổ (62.94% ở đơn trễ, 9.28% ở đơn đúng hạn) (src: `co/baseline_metrics.csv`). Sự chênh lệch nhỏ nên chỉ theo dõi, không dùng làm tiêu chí thành công.

## Scope

Trong phạm vi Phase 1:

- Unified tracking timeline cho mỗi shipment (hợp nhất sự kiện từ carrier, hub, first-mile).
- Gắn cờ / dự đoán rủi ro SLA theo shipment và lane.
- Hàng đợi exception và workflow xử lý (phân loại, phân công, đóng).
- Carrier performance scorecard.
- Thông báo chủ động cho khách hàng.
- KPI dashboard cho vận hành và quản lý.

## Out of Scope

Warehouse management (WMS); tối ưu hóa tuyến đường; engine billing/invoicing; ứng dụng mobile cho tài xế. Các mục này thuộc phase sau hoặc dự án khác.

## Assumptions

- Carrier cung cấp được sự kiện tracking qua API/file định kỳ (xác nhận ở T05, rủi ro R-02).
- Dữ liệu lịch sử Olist đại diện cho hành vi đơn hàng của client; lớp dữ liệu vận hành (hub, carrier, event) là **SIMULATED** (D-001).
- Đơn giá chi phí và tỷ lệ WISMO là giả định (D-009, D-010), có phân tích độ nhạy ±50%.
- Sponsor và các owner nghiệp vụ tham gia workshop theo lịch; quyết định go/no-go ở tuần 6.

## Constraints

- **Thời gian:** 12 tuần, sprint 2 tuần (6 sprint).
- **Ngân sách:** trần **R$ 120,000** (SIMULATED, D-012).
- **Dữ liệu:** lịch sử 2016–2018, ẩn danh, không có tracking event thật (xem data-profile); `order_delivered_carrier_date` là mốc bàn giao, không phải pickup thực.
- **Pháp lý:** LGPD (luật bảo vệ dữ liệu cá nhân Brazil): hạn chế dữ liệu cá nhân trong thông báo và log; cần cơ sở pháp lý, lưu trữ tối thiểu.
- **Tích hợp:** năm carrier đối tác có mức trưởng thành API khác nhau.

## Success Metrics

| Metric | Baseline | Target | Source | Linked Goal |
|---|---|---|---|---|
| Số tháng có tỷ lệ trễ > 8.0% (và tháng tệ nhất) | 3/20 tháng từ 2017-01; tệ nhất 18.96% (2018-03) | 0 tháng; tháng tệ nhất ≤ 8.0% | `co/late_by_month.csv` | G-01 |
| Tỷ lệ trễ tổng thể (chỉ số kéo theo của G-01) | 7.73% (2018-01..08) | ≈ 5.5% (kết quả mô hình kịch bản base 5.51%) | `co/benefit_scenario.csv` | G-01 |
| Tỷ lệ trễ Northeast | 14.44% (2018-01..08) | ≤ 9.4% | `co/baseline_by_region.csv`, `co/baseline_metrics.csv` | G-02 |
| Recall cờ SLA ≥ 24 giờ trước hạn | Chưa có cơ chế (giả định D-021) | ≥ 80% | Đo trên lớp synthetic ở T14/T15 | G-03 |
| Precision của cờ SLA | Chưa có cơ chế (giả định D-021) | ≥ 40% | Đo trên lớp synthetic ở T14/T15 | G-03 |
| WISMO ticket trên 100 đơn | 5.86 (SIMULATED, D-009) | ≤ 4.10 (−30%) | `co/baseline_metrics.csv`; thay bằng đo từ `support_ticket` ở T07 | G-04 |
| Tỷ lệ review 1–2 sao (chỉ số kéo theo) | 13.37% (cửa sổ 2018-01..08) | ≈ 12.24% (kỳ vọng, không phải target) | `co/baseline_metrics.csv` | G-01 |

## High-level Stakeholders

Tất cả tên là hư cấu (SIMULATED); phân tích chi tiết ở T05.

| Role | Name | Quan tâm chính |
|---|---|---|
| COO (Sponsor) | Ricardo Alves | Giảm trễ, kiểm soát chi phí, phê duyệt go/no-go |
| Head of Transportation | Fernanda Costa | Hiệu quả carrier và lane |
| Hub Operations Manager (SP hub) | Paulo Mendes | Hàng đợi exception tại hub |
| Carrier Relationship Manager | Juliana Rocha | Scorecard, SLA với carrier |
| Customer Service Lead | Camila Souza | Giảm WISMO, thông báo chủ động |
| Finance Controller | Marcos Lima | Chi phí, payback |
| IT Lead / Solution Architect | André Nogueira | Tích hợp, bảo mật, LGPD |
| Seller Success Manager | Beatriz Martins | First-mile pickup đúng hạn |
| Data Analyst | Lucas Pereira | Dữ liệu và KPI |

## Milestones

12 tuần = 6 sprint x 14 ngày = 84 ngày (2027-01-04 đến 2027-03-28; go-live 2027-03-29). Sprint 1–3 là Discovery và Definition do BA dẫn dắt (T00–T13 trong repo này); Sprint 4–6 là build, UAT và go-live do đội kỹ thuật thực hiện, chi phí nằm trong ngân sách R$ 120,000 (D-012). Cổng **Go/No-Go ở cuối tuần 6** (2027-02-15) quyết định có vào build hay không (điều kiện: D-012).

```mermaid
gantt
    title Control Tower Phase 1 (12 tuần, 6 sprint x 14 ngày = 84 ngày)
    dateFormat  YYYY-MM-DD
    axisFormat  %d/%m
    section Discovery và Definition
    Sprint 1 (W1-2) Charter, data, elicitation      :s1, 2027-01-04, 14d
    Sprint 2 (W3-4) As-Is, analysis, To-Be, gap     :s2, 2027-01-18, 14d
    Sprint 3 (W5-6) BRD, requirements, SRS, wireframes :s3, 2027-02-01, 14d
    Go/No-Go (cuối tuần 6)                          :milestone, m1, 2027-02-15, 0d
    section Build, UAT và go-live
    Sprint 4 (W7-8) Build 1 tracking timeline và carrier ingest :s4, 2027-02-15, 14d
    Sprint 5 (W9-10) Build 2 SLA flag, exception queue, notification, dashboard :s5, 2027-03-01, 14d
    Sprint 6 (W11-12) UAT, defect fix, go-live readiness :s6, 2027-03-15, 14d
    Go-live                                         :milestone, m2, 2027-03-29, 0d
```

## Risks

| ID | Risk | Probability | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| R-01 | Dữ liệu tracking của carrier không đầy đủ hoặc trễ | High | High | Chuẩn hóa mô hình sự kiện, thỏa thuận SLA dữ liệu với carrier, cờ chất lượng dữ liệu | Juliana Rocha |
| R-02 | Carrier không có API, chỉ gửi file/email | Medium | High | Hỗ trợ ingest file (CSV/SFTP) trong MVP, API ở release sau | André Nogueira |
| R-03 | Mô hình/cờ rủi ro SLA cảnh báo sai nhiều, đội vận hành mất tin tưởng | Medium | Medium | Bắt đầu bằng quy tắc dựa trên ngưỡng lead time, đo precision/recall, hiệu chỉnh theo lane | Lucas Pereira |
| R-04 | Vi phạm LGPD khi gửi thông báo cho khách | Low | High | Tối thiểu hóa dữ liệu cá nhân, kiểm tra pháp lý trước khi bật thông báo | André Nogueira |
| R-05 | Phạm vi trượt sang WMS hoặc route optimisation | Medium | Medium | Kiểm soát thay đổi bằng change request, bám danh sách Out of Scope | Lead BA |
| R-06 | Người dùng vận hành không chấp nhận quy trình exception mới | Medium | High | Tham gia sớm của Paulo Mendes và Camila Souza, UAT với dữ liệu thật | Lead BA |
| R-07 | Đột biến sản lượng (Black Friday) vượt khả năng xử lý exception | Medium | High | Thiết kế hàng đợi ưu tiên theo rủi ro và NFR hiệu năng ở T10 | Fernanda Costa |

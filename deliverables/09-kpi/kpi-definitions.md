---
id: KPI-DOC-001
title: KPI Definitions and Reporting Requirements
version: 1.1
status: Draft
author: Lead BA
date: 2027-03-05
related: [CHARTER-001, AR-001, BRD-001, SRS-001, BRL-DOC-001, NFR-DOC-001, RTM-001]
---

# KPI Definitions

> **SIMULATED / giả định:** chủ sở hữu (SH-xx), tần suất và các mục tiêu ghi "đề xuất" là giả định của BA chờ xác nhận; mục tiêu G-01 đến G-04 lấy nguyên từ charter. Mỗi KPI nhãn nguồn dữ liệu **REAL** (Olist) hoặc **SIMULATED** (lớp giả lập, chỉ chứng minh tính nhất quán thiết kế, D-035). Số baseline do `deliverables/09-kpi/sql/views.sql` tính và `src/dashboard/build_dashboard.py` hiển thị; chúng khớp `analysis-report.md` (xem mục Reconciliation). File này **định nghĩa** KPI-01..KPI-12; BR, BRL, G là upstream. Định nghĩa "trễ" theo BRL-001 và D-006 (ngày giao thực tế lớn hơn ngày dự kiến, mức ngày, múi giờ America/Sao_Paulo).

## KPI Catalogue

| KPI | Tên | Baseline | Target | Owner | Linked BR |
|---|---|---|---|---|---|
| KPI-01 | Số tháng vượt trần trễ 8.0% | 3 trên 20 tháng | 0 tháng (G-01) | SH-01 | BR-006, BR-018, BR-020 |
| KPI-02 | OTD và tỷ lệ trễ tổng | 92.27% / 7.73% | Hàng rào: không thấp hơn baseline | SH-02 | BR-018, BR-020 |
| KPI-03 | Tỷ lệ trễ Northeast | 14.44% | ≤ 9.4% (G-02) | SH-02 | BR-008, BR-018 |
| KPI-04 | Recall và precision của cờ AT_RISK | Chưa có cờ | Recall ≥ 80% và precision ≥ 40% (G-03) | SH-02, SH-09 đo | BR-007 |
| KPI-05 | Ticket WISMO trên 100 đơn | 5.86 (D-009); đo 5.47 trên đơn delivered | ≤ 4.10 (G-04) | SH-05 | BR-001, BR-012 |
| KPI-06 | Tỷ lệ giao thành công lần đầu | 97.32% | Theo dõi (đề xuất) | SH-03 | BR-011 |
| KPI-07 | Exception phát hiện sau 24 giờ và thời gian xử lý | 32.64%; p50 20.61 giờ; p90 41.43 giờ | Giảm một nửa (đề xuất) | SH-03 | BR-009, BR-010 |
| KPI-08 | Chênh lệch tỷ lệ trễ theo thời điểm seller bàn giao | 20.82% so với 5.38% | Theo dõi, chưa đặt mục tiêu (D-041) | SH-08 | BR-003 |
| KPI-09 | Điểm review trung bình của đơn trễ | 2.27 (đơn đúng hạn 4.29); 1-2 sao 13.37% (cửa sổ) | Chỉ số kéo theo G-05 | SH-05 | BR-013 |
| KPI-10 | Freight theo % giá trị hàng | 16.63% (Northeast 21.74%) | Theo dõi | SH-06 | BR-017 |
| KPI-11 | Scorecard carrier trong cùng vùng | Northeast: C04 13.63%, C03 7.16% (SIMULATED) | 100% số liệu có số mẫu (đề xuất) | SH-04 | BR-015, BR-016 |
| KPI-12 | Thời gian mua đến giao p90 so với p90 ngày hứa theo vùng | Northeast 33.11 so với 39.01 ngày | Theo dõi | SH-02 | BR-019 |

Mỗi KPI dưới đây có Definition, Formula, Data source, Owner, Baseline, Target, Frequency và Linked BR. Tên view là `kpi_NN_...` trong `sql/views.sql`.

### KPI-01 Số tháng vượt trần trễ 8.0%

- **Definition:** số tháng mua (cohort tháng mua, D-045) có tỷ lệ đơn trễ lớn hơn trần 8.0% (D-011). Đây là KPI chính thức của G-01.
- **Formula:** với mỗi tháng m, `late_pct(m) = 100 × (số đơn delivered của tháng mua m có ngày giao > ngày dự kiến) / (số đơn delivered của tháng mua m)`; KPI = số tháng có `late_pct > 8.0`. Mẫu số chỉ gồm đơn `order_status = 'delivered'` có ngày giao; đơn hủy, chưa giao và bản ghi DQ (BRL-016) bị loại. Tháng dưới 300 đơn hiển thị nhãn mẫu nhỏ (BRL-011).
- **Data source:** `raw.orders` (REAL); view `kpi_01_late_rate_by_month`.
- **Owner:** SH-01 (COO).
- **Baseline:** 3 tháng trên 20 (2017-01 đến 2018-08): 2017-11 (12.40%), 2018-02 (14.13%), 2018-03 (18.96%) (src: `deliverables/04-analysis/results/01_otd_by_month.csv`).
- **Target:** 0 tháng, T+9 (G-01, charter). Cảnh báo sớm trong tháng dùng cohort tháng giao (BRL-011, D-045), không thay KPI này.
- **Frequency:** hằng tháng cho tháng đã đóng; cảnh báo trong tháng tính lại hằng ngày 06:00.
- **Linked BR:** BR-006, BR-018, BR-020.

### KPI-02 OTD và tỷ lệ trễ tổng

- **Definition:** tỷ lệ đơn giao đúng hạn (OTD = 100 − tỷ lệ trễ) trong cửa sổ baseline 2018-01 đến 2018-08 (D-013).
- **Formula:** `late_pct = 100 × Σ đơn trễ / Σ đơn delivered` trên các tháng mua của cửa sổ; `OTD = 100 − late_pct`. Cùng loại trừ như KPI-01.
- **Data source:** `raw.orders` (REAL); view `kpi_02_otd_window`.
- **Owner:** SH-02 (Head of Transportation).
- **Baseline:** 7.73% trễ (4,078 trên 52,777), OTD 92.27%; các tháng không vượt trần 4.65% (src: `13_otd_summary.csv`).
- **Target:** hàng rào, không có mục tiêu riêng: mức trung bình không phải vấn đề, đỉnh mới là vấn đề (D-011); kết quả mong đợi của G-01 nằm ở KPI-01.
- **Frequency:** hằng tháng.
- **Linked BR:** BR-018, BR-020.

### KPI-03 Tỷ lệ trễ Northeast

- **Definition:** tỷ lệ trễ của đơn có khách ở vùng Northeast (MA, PI, CE, RN, PB, PE, AL, SE, BA).
- **Formula:** như KPI-01 nhưng chỉ đơn có `customer_state` thuộc Northeast, theo cửa sổ 2018-01..08; hiển thị kèm số đơn trễ tuyệt đối để không hiểu sai khối lượng (RJ có nhiều đơn trễ hơn nhưng chủ yếu do tháng spike, BR-018).
- **Data source:** `raw.orders`, `raw.customers` (REAL); view `kpi_03_late_by_region_state`.
- **Owner:** SH-02.
- **Baseline:** 14.44% (674 trên 4,669); Southeast 6.95% (src: `12_late_volume_by_region.csv`).
- **Target:** ≤ 9.4%, T+6 (G-02).
- **Frequency:** hằng tuần (xu hướng), chính thức hằng tháng.
- **Linked BR:** BR-008, BR-018.

### KPI-04 Recall và precision của cờ AT_RISK

- **Definition:** chất lượng cờ rủi ro SLA (BRL-002): recall là tỷ lệ lô trễ đã được gắn cờ trước ngày hứa ít nhất 24 giờ; precision là tỷ lệ lô được gắn cờ mà thật sự trễ.
- **Formula:** `recall = TP / (TP + FN)`, `precision = TP / (TP + FP)`, với TP là lô có cờ AT_RISK tạo ≥ 24 giờ trước ngày hứa và giao trễ; mẫu số là lô delivered trong kỳ đo. Lô không bao giờ được gắn cờ và trễ tính là FN. **Lưu ý đo lường:** view `kpi_04` hiện chỉ là **proxy tại thời điểm pickup** (cờ nếu số ngày còn lại tới ngày hứa nhỏ hơn p50 hoặc p90 thời gian vận chuyển của bang), **không** kiểm điều kiện "cờ được ghi ≥ 24 giờ trước ngày hứa" của G-03 và không đo trên lớp synthetic; phép đo đúng định nghĩa G-03 cần cờ thật trong hệ thống (`sla_status_snapshot`, US-012, SPIKE-03). Quyết định này lệch khỏi định nghĩa đầy đủ của charter và ghi ở D-054(f).
- **Data source:** khi có hệ thống: `sla_status_snapshot` (DD-001) và `shipment`. Hiện tại chỉ kiểm tra khả thi bằng quy tắc đơn giản tại thời điểm pickup trên dữ liệu thật; view `kpi_04_at_risk_flag_quality` (REAL, ngưỡng tính trên chính tập đánh giá nên là cận trên lạc quan).
- **Owner:** SH-02 chịu trách nhiệm; SH-09 (Data Analyst) đo.
- **Baseline:** chưa có cờ. Khả thi: R2 (còn ít ngày hơn p50 thời gian vận chuyển của bang) 15.55% recall và 32.82% precision; R4 (p90) 65.79% và 14.32% (src: `11_early_warning_feasibility.csv`). Không quy tắc đơn giản nào đạt cả hai ngưỡng, nên G-03 là rủi ro khả thi (BR-007, SPIKE-03).
- **Target:** recall ≥ 80% **và** precision ≥ 40%, T+3 (G-03).
- **Frequency:** hằng tuần sau khi cờ chạy (R1.1).
- **Linked BR:** BR-007.

### KPI-05 Ticket WISMO trên 100 đơn

- **Definition:** số ticket "where is my order" trên 100 đơn delivered.
- **Formula:** `100 × Σ ticket có ticket_type = 'WISMO' / Σ đơn delivered` trong kỳ; đơn nhiều lô tính một lần.
- **Data source:** `syn.support_ticket`, `syn.shipment` (SIMULATED); view `kpi_05_wismo_per_100_orders`.
- **Owner:** SH-05 (CS Lead).
- **Baseline:** **5.86** là baseline của G-04 (D-009, D-035). Số đo trên đơn delivered là 5.47 (38.97 ở đơn trễ, 3.04 ở đơn đúng hạn), còn 5.89 là đầu ra generator tính trên mọi đơn (src: `10_wismo_late_vs_ontime.csv`, `17_reconcile_misc.csv`). Dashboard hiển thị 5.47 và ghi rõ baseline G-04 là 5.86.
- **Target:** ≤ 4.10 (giảm ≥ 30% so với 5.86), T+6 (G-04). **Rủi ro cần COO và Finance xác nhận:** dashboard đo 5.47 trên đơn delivered, nên 4.10 tương ứng mức giảm hiệu dụng khoảng 25% (4.10 so với 5.47), nhỏ hơn 30% của mục tiêu; hoặc đổi mẫu số về mọi đơn (5.89) để khớp 5.86, hoặc chấp nhận 25% (D-054(g)). Dữ liệu ticket thật thay thế giả định (DEP-8). Tile của dashboard hiển thị cả hai số kèm chú thích mẫu số.
- **Frequency:** hằng tuần.
- **Linked BR:** BR-001, BR-012.

### KPI-06 Tỷ lệ giao thành công lần đầu

- **Definition:** tỷ lệ lô delivered không có sự kiện DELIVERY_ATTEMPT_FAILED.
- **Formula:** `100 × Σ lô delivered có 0 lần thất bại / Σ lô delivered`; chỉ tính lô DELIVERED (lô LOST và RETURNED nằm ngoài mẫu số).
- **Data source:** `syn.shipment`, `syn.shipment_event` (SIMULATED); view `kpi_06_first_attempt_rate`.
- **Owner:** SH-03 (Hub Operations).
- **Baseline:** 97.32% (C04 93.67%, C02 98.34%) (src: `08_carrier_performance.csv`).
- **Target:** theo dõi, chưa đặt mục tiêu (đề xuất); chốt khi có dữ liệu thật.
- **Frequency:** hằng tuần.
- **Linked BR:** BR-011.

### KPI-07 Exception phát hiện sau 24 giờ và thời gian xử lý

- **Definition:** (a) tỷ lệ exception có độ trễ phát hiện lớn hơn 24 giờ; (b) thời gian từ phát hiện đến xử lý xong ở p50 và p90.
- **Formula:** (a) `100 × Σ(detection_lag_hours > 24) / Σ exception`; (b) `quantile(detected_at → resolved_at, 0.5 và 0.9)` tính bằng giờ elapsed. LOST được tách riêng vì không có ngày xử lý.
- **Data source:** `syn.delivery_exception` (SIMULATED, độ trễ sinh từ lognormal, D-025); view `kpi_07_exception_detect_resolve`.
- **Owner:** SH-03.
- **Baseline:** 32.64% phát hiện sau 24 giờ (không tính LOST; LOST 59.62%); p50 20.61 giờ, p90 41.43 giờ (src: `09_exception_detect_resolve.csv`).
- **Target:** giảm một nửa tỷ lệ phát hiện sau 24 giờ, tức khoảng 16.3% (đề xuất, BRD-001 Success Metrics); thời gian xử lý tính theo giờ làm việc khi có hệ thống (BRL-013).
- **Frequency:** hằng tuần.
- **Linked BR:** BR-009, BR-010.

### KPI-08 Chênh lệch tỷ lệ trễ theo thời điểm seller bàn giao

- **Definition:** tỷ lệ trễ của đơn seller bàn giao cho carrier sau hạn bàn giao so với đơn bàn giao đúng hạn.
- **Formula:** `late_pct(seller_late = true)` và `late_pct(seller_late = false)`, `seller_late = ngày bàn giao cho carrier > shipping_limit_date lớn nhất của đơn`; kèm tỷ trọng đơn bàn giao muộn.
- **Data source:** `raw.orders`, `raw.order_items` (REAL); view `kpi_08_seller_handover_late`.
- **Owner:** SH-08 (Seller Success).
- **Baseline:** 20.82% so với 5.38% (3.87 lần); 9.03% đơn bàn giao muộn (8,711 trên 96,469) (src: `07_seller_handover_vs_late.csv`). Là tương quan, không phải nhân quả (D-041).
- **Target:** theo dõi, không đặt mục tiêu giảm trễ do seller vì chưa chứng minh nhân quả.
- **Frequency:** hằng ngày cho danh sách bàn giao muộn (US-006), hằng tháng cho KPI.
- **Linked BR:** BR-003.

### KPI-09 Điểm review trung bình của đơn trễ

- **Definition:** điểm review trung bình (thấp nhất khi có nhiều review) của đơn delivered trễ, đặt cạnh đơn đúng hạn.
- **Formula:** `avg(review_score)` theo nhóm trễ hoặc không trễ, mỗi đơn lấy điểm thấp nhất.
- **Data source:** `raw.order_reviews`, `raw.orders` (REAL); view `kpi_09_review_by_lateness`.
- **Owner:** SH-05.
- **Baseline:** 2.27 so với 4.29 (toàn bộ dữ liệu 2016-2018, review thấp nhất của mỗi đơn; view `kpi_09_review_by_lateness`, src: `04_review_by_lateness.csv`). Trong cửa sổ 2018-01..08 tỷ lệ 1 đến 2 sao là **13.37%** (đơn trễ 62.94%, đơn đúng hạn 9.28%), tính bằng view `kpi_09b_low_review_window` theo review mới nhất của mỗi đơn, khớp `deliverables/00-project/cost_outputs/baseline_metrics.csv` (src: `src/analysis/cost_of_problem.py`). Hai view khác nhau về phạm vi (toàn kỳ và cửa sổ) và cách chọn review (thấp nhất và mới nhất) nên không so trực tiếp.
- **Target:** chỉ số kéo theo, không là mục tiêu độc lập: kỳ vọng tỷ lệ 1 đến 2 sao còn khoảng 12.24% nếu G-01 đạt theo kịch bản base (charter G-05).
- **Frequency:** hằng tháng.
- **Linked BR:** BR-013.

### KPI-10 Freight theo % giá trị hàng

- **Definition:** tổng phí vận chuyển người mua trả chia tổng giá hàng, theo vùng. Đây là proxy của "freight cost % of GMV": là phí khách trả, chưa phải chi phí Atlas trả carrier.
- **Formula:** `100 × Σ freight_value / Σ price` trên các mặt hàng của đơn delivered.
- **Data source:** `raw.order_items`, `raw.orders`, `raw.customers` (REAL); view `kpi_10_freight_pct_by_region`.
- **Owner:** SH-06 (Finance Controller).
- **Baseline:** 16.63% toàn bộ; Northeast 21.74%, North 22.71%, Southeast 15.18% (src: `06_freight_ratio_by_region.csv`).
- **Target:** theo dõi, không có mục tiêu G-xx; chi phí carrier thật chờ dữ liệu Finance (DEP-2).
- **Frequency:** hằng quý.
- **Linked BR:** BR-017.

### KPI-11 Scorecard carrier trong cùng vùng

- **Definition:** OTD, tỷ lệ giao thành công lần đầu và số mẫu của từng carrier trong cùng vùng đích, để so sánh công bằng (BRL-014: số mẫu ≥ 30; dashboard dùng ngưỡng 300 cho baseline).
- **Formula:** theo (carrier, vùng đích): `late_pct`, `otd_pct = 100 − late_pct`, `first_attempt_pct`, `delivered`; chỉ hiển thị khi đủ mẫu.
- **Data source:** `syn.shipment`, `syn.carrier`, `syn.shipment_event`, `raw.customers` (SIMULATED, pattern carrier là thiết kế của SDS-001, không kết luận về carrier thật); view `kpi_11_carrier_scorecard`.
- **Owner:** SH-04 (Carrier Relationship Manager).
- **Baseline:** Northeast: C04 trễ 13.63% (7,691 lô), C03 7.16% (1,438 lô); Southeast: C02 3.39%, C05 9.20% (src: `08_carrier_performance.csv`).
- **Target:** 100% số liệu có số mẫu và scorecard lập trong ≤ 1 ngày (BRD-001 Success Metrics, đề xuất).
- **Frequency:** hằng tháng.
- **Linked BR:** BR-015, BR-016.

### KPI-12 Thời gian từ mua đến giao p90 so với ngày hứa theo vùng

- **Definition:** so p90 thời gian từ mua đến giao thực tế với p90 thời gian từ mua đến ngày hứa, theo vùng, kèm p90 của chặng carrier (từ pickup đến giao). Hai p90 cùng loại nên so được; trung vị ngày hứa không so với p90 thực tế.
- **Formula:** `p90(giao − mua)`, `p90(hứa − mua)` và `p90(giao − pickup)` tính bằng ngày, đơn delivered; kèm tỷ lệ trễ theo BRL-001.
- **Data source:** `raw.orders`, `raw.customers` (REAL); view `kpi_12_transit_p90_by_region`.
- **Owner:** SH-02.
- **Baseline:** Northeast p90 thực tế 33.11 ngày so với p90 ngày hứa 39.01 ngày, p90 chặng carrier 28.74 ngày, tỷ lệ trễ 12.72% toàn kỳ; North 36.56 so với 49.21 và 31.90; Southeast 19.62 so với 31.46 và 14.68 (src: `05_promise_buffer.csv` cho p90 thực tế; p90 ngày hứa và p90 chặng carrier do view tính, chưa có trong `analysis-report.md`). Ở p90 thời gian thực tế thấp hơn p90 ngày hứa khoảng 5.9 ngày nhưng 12.72% đơn Northeast vẫn trễ, vì mỗi đơn so với ngày hứa của chính nó; hai p90 gộp không thay được so sánh từng đơn (BRL-001), nên KPI-12 chỉ để xem đuôi, còn trễ đo bằng KPI-01 đến KPI-03.
- **Target:** theo dõi: đầu vào cho quyết định ngày hứa của COO và Vận tải (C-05); đổi ngày hứa nằm ngoài Phase 1.
- **Frequency:** hằng quý.
- **Linked BR:** BR-019.

## Reconciliation to baseline

Dashboard (`dashboard.html`) và view lấy cùng số với `analysis-report.md`:

| KPI | Số trên dashboard | Nguồn đối chiếu | Ghi chú |
|---|---|---|---|
| KPI-01 | 3 trên 20 tháng | `01_otd_by_month.csv`, charter G-01 | Khớp |
| KPI-02 | 7.73% (4,078 trên 52,777) | `13_otd_summary.csv` | Khớp |
| KPI-03 | 14.44% | `12_late_volume_by_region.csv` | Khớp |
| KPI-04 | 15.55% và 32.82%; 65.79% và 14.32% | `11_early_warning_feasibility.csv` | Khớp, in-sample |
| KPI-05 | 5.47 | `10_wismo_late_vs_ontime.csv` | Lệch 5.86 (G-04) và 5.89 do mẫu số; xem KPI-05 |
| KPI-06 | 97.32% | `08_carrier_performance.csv` | Khớp |
| KPI-07 | 32.64%, 20.61 giờ | `09_exception_detect_resolve.csv` | Khớp; p90 41.43 giờ là số mới của view |
| KPI-08 | 20.82% và 5.38% | `07_seller_handover_vs_late.csv` | Khớp |
| KPI-09 | 2.27 và 4.29; 13.37% | `04_review_by_lateness.csv`; `baseline_metrics.csv` | Khớp; hai view khác phạm vi và cách chọn review (xem KPI-09) |
| KPI-10 | 16.63%; Northeast 21.74% | `06_freight_ratio_by_region.csv` | Khớp |
| KPI-11 | Northeast C04 13.63%, C03 7.16% | `08_carrier_performance.csv` | Khớp (ngưỡng n ≥ 300 theo vùng) |
| KPI-12 | Northeast p90 thực tế 33.11 ngày | `05_promise_buffer.csv` | Khớp p90 thực tế; p90 ngày hứa (39.01) và p90 chặng carrier (28.74) là số mới của view |

**Hiển thị trên dashboard.** Tile: KPI-01, 02, 03, 04, 05, 06, 07, 09. Biểu đồ: KPI-01 và KPI-02 (late % theo tháng mua), KPI-03 (theo bang), KPI-07 (loại exception và % phát hiện sau 24 giờ), KPI-11 (carrier theo vùng). **Cố ý không hiển thị:** KPI-08 (chỉ có ở footer, vì là tương quan, D-041), KPI-10 và KPI-12 (theo dõi hằng quý, chưa có mục tiêu; xem view trong `views.sql`).

## Reporting Requirements

| Báo cáo | Người xem | Tần suất | Nội dung | Drill-down | Cảnh báo |
|---|---|---|---|---|---|
| Executive view | COO (SH-01), Finance (SH-06) | Hằng tháng, cảnh báo hằng ngày | KPI-01, KPI-02, KPI-05, KPI-09 so với trần 8.0% và mục tiêu | Tháng đến lane đến lô | Tỷ lệ trễ tích lũy của tháng giao vượt 8.0% với ít nhất 300 đơn: gửi trước 09:00 (BRL-011) |
| Lane view | Head of Transportation (SH-02) | Hằng tuần | KPI-03, KPI-12, tỷ lệ và số đơn trễ theo bang, tách tháng spike | Bang đến lane đến carrier | Northeast trên 9.4% hai tuần liên tiếp (đề xuất) |
| Exception view | Hub Ops (SH-03), Operator | Hằng ngày | KPI-06, KPI-07, danh sách exception quá hạn | Loại exception đến lô | Exception quá hạn leo cấp 1 và 2 (BRL-006) |
| Carrier scorecard | Carrier Manager (SH-04) | Hằng tháng | KPI-11 theo vùng kèm số mẫu | Carrier đến vùng đến lô | Carrier dưới ngưỡng nhận cảnh báo trước chế tài (BRL-015) |
| Customer service | CS Lead (SH-05) | Hằng tuần | KPI-05, KPI-09, ticket WISMO theo kênh | Kênh đến đơn | WISMO trên 100 đơn tăng trên 10% so với tuần trước (đề xuất) |
| Seller view | Seller Success (SH-08) | Hằng ngày | KPI-08, danh sách bàn giao muộn | Seller đến đơn | Seller bàn giao muộn nhiều lần (BRL-010) |

**Quy tắc chung.** Mọi con số kèm số mẫu; số liệu dưới ngưỡng mẫu có nhãn "mẫu nhỏ" (BRL-014). Tất cả báo cáo dùng một định nghĩa trễ (BRL-001, D-006). Dữ liệu cũ hơn 30 phút của một carrier có kênh số hiển thị cảnh báo (NFR-015). KPI nhãn SIMULATED không dùng để kết luận về carrier thật. Dashboard baseline (`dashboard.html`) dựng từ views bằng `python src/dashboard/build_dashboard.py` và có footer ghi nguồn.

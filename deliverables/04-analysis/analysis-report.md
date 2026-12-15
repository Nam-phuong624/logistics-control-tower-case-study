---
id: AR-001
title: Analysis Report – Data validation of findings and baseline KPIs
version: 1.1
status: Draft
author: Lead BA
date: 2027-01-22
related: [ELS-001, PP-REG-001, RCA-001, CHARTER-001, SDS-001, SVR-001]
---

# Analysis Report

> Báo cáo này trả lời các câu hỏi nghiệp vụ của Discovery bằng dữ liệu. Mọi con số nằm trong `results/*.csv` (sinh bởi `src/analysis/run_analysis.py` từ `sql/*.sql`). Nhãn **[REAL DATA]** = dữ liệu public Olist; **[SIMULATED DATA]** = lớp dữ liệu giả lập do dự án sinh (SDS-001). Theo D-035, kết quả [SIMULATED DATA] chỉ kiểm tra tính nhất quán của thiết kế, **không phải bằng chứng về vận hành thật**.

## Analysis Questions

| AQ | Câu hỏi nghiệp vụ | Dữ liệu | SQL | Kết quả |
|---|---|---|---|---|
| AQ-01 | Tỷ lệ giao đúng hạn (OTD) tổng và theo tháng? | REAL | `01_otd_by_month.sql`, `13_otd_summary.sql` | `results/01_otd_by_month.csv`, `13_otd_summary.csv` |
| AQ-02 | Thời gian dồn ở chặng nào? | REAL | `02_stage_time_split.sql`, `07_seller_handover_vs_late.sql` | `02_stage_time_split.csv`, `07_seller_handover_vs_late.csv` |
| AQ-03 | Trễ theo bang khách và theo lane? Khối lượng tuyệt đối ở đâu? | REAL | `03_late_by_state_lane.sql`, `12_late_volume_by_region.sql` | `03_late_by_state_lane.csv`, `12_late_volume_by_region.csv` |
| AQ-04 | Trễ ảnh hưởng review_score thế nào? | REAL | `04_review_by_lateness.sql` | `04_review_by_lateness.csv` |
| AQ-05 | Ngày hứa có "đệm" bao nhiêu so với thực tế? | REAL | `05_promise_buffer.sql` | `05_promise_buffer.csv` |
| AQ-06 | Freight chiếm bao nhiêu % giá trị hàng theo vùng? | REAL | `06_freight_ratio_by_region.sql` | `06_freight_ratio_by_region.csv` |
| AQ-07 | Hiệu suất carrier (OTD, first-attempt success)? | SIMULATED | `08_carrier_performance.sql` | `08_carrier_performance.csv` |
| AQ-08 | Loại exception, thời gian phát hiện và xử lý? | SIMULATED | `09_exception_detect_resolve.sql` | `09_exception_detect_resolve.csv` |
| AQ-09 | Ticket WISMO / 100 đơn: trễ vs đúng hạn? | SIMULATED | `10_wismo_late_vs_ontime.sql` | `10_wismo_late_vs_ontime.csv` |
| AQ-10 | Cờ rủi ro SLA chỉ dùng thông tin lúc pickup có đạt mục tiêu G-03 không? (bổ sung, kiểm RC-02) | REAL | `11_early_warning_feasibility.sql` | `11_early_warning_feasibility.csv` |
| AQ-03b | RJ, ES và Northeast cao do tháng spike hay thường trực? (bổ sung, câu hỏi treo ở INT-02) | REAL | `14_priority_states_spike_split.sql`, `16_priority_states_by_month.sql` | `14_priority_states_spike_split.csv`, `16_priority_states_by_month.csv` |
| DS-3 | Khoảng cách seller bàn giao muộn có còn khi kiểm soát loại hàng? (bổ sung) | REAL | `15_seller_handover_by_category.sql` | `15_seller_handover_by_category.csv` |
| (đối soát) | Chất lượng dấu thời gian, tỷ lệ trễ toàn bộ, đối soát WISMO | REAL và SIMULATED | `17_reconcile_misc.sql` | `17_reconcile_misc.csv` |

AQ-10, AQ-03b, DS-3 và dòng đối soát không nằm trong danh sách tối thiểu của task; thêm vào vì G-03 (CHARTER-001) là mục tiêu khó nhất và RC-02 cần kiểm, vì INT-02 giao T07 kiểm RJ có do tháng đột biến không, và vì INT-08 (DS-3) yêu cầu kiểm soát theo loại hàng.

## Method

- **Công cụ:** DuckDB (`data/warehouse.duckdb`, kết nối read-only), schema `raw` (Olist) và `syn` (giả lập). Chạy lại bằng `python src/analysis/run_analysis.py`; script chạy mọi `sql/*.sql`, ghi CSV và vẽ chart.
- **Định nghĩa trễ (D-006):** `CAST(delivered_customer AS DATE) > CAST(estimated AS DATE)`, trên đơn `delivered` có ngày giao. Tháng theo ngày mua. Spike month là tháng có tỷ lệ trễ > 8.0% (D-011).
- **Cửa sổ:** theo tháng dùng 2017-01..2018-08; phân tích theo bang, lane, vùng dùng cửa sổ 2018-01..08 (D-013, 52,777 đơn); các phân tích còn lại dùng toàn bộ đơn delivered. Mỗi mục ghi rõ phạm vi.
- **Vùng:** macro-region theo bang khách (Northeast gồm MA, PI, CE, RN, PB, PE, AL, SE, BA; North gồm AC, AM, AP, PA, RO, RR, TO; Southeast gồm SP, RJ, MG, ES; South gồm PR, SC, RS; còn lại Central-West).
- **Giới hạn:** (1) tương quan không phải nhân quả; (2) Olist không có carrier, sự kiện hub hay line-haul; (3) lớp giả lập được sinh với các pattern cố ý (carrier, exception, ticket), nên [SIMULATED DATA] không dùng để kết luận về thực tế; (4) **các file dùng mẫu khác nhau và không được trộn trong một câu:** `12_late_volume_by_region.csv` và `14_*`, `16_*` dùng mọi đơn delivered trong cửa sổ 2018-01..08 (RJ 6,342 đơn; 13.73%); `03_late_by_state_lane.csv` chỉ gồm đơn có đúng một seller (RJ 6,249 đơn; 13.91%) và chỉ dùng cho lane; `05_promise_buffer.csv` dùng mọi đơn delivered 2016 đến 2018 (khác cửa sổ); `02_stage_time_split.csv` có n = 95,105 vì loại pickup trước approved. Các số theo bang trong báo cáo này lấy từ `12` trừ khi ghi khác.

## Findings

### Finding 1: Trễ do các tháng đột biến, và có ba tháng chứ không phải hai [REAL DATA]

- Trong cửa sổ 2018-01..08, tỷ lệ trễ là **7.73%** (4,078 / 52,777), tức OTD 92.27% (`13_otd_summary.csv`).
- Các tháng spike (> 8.0%) trong cả kỳ 2017-01..2018-08 là **2017-11 (12.40%, 7,288 đơn), 2018-02 (14.13%) và 2018-03 (18.96%)** (`01_otd_by_month.csv`). Hai tháng 2018 chiếm 2,254 / 4,078 = **55.27%** đơn trễ của cửa sổ, với tỷ lệ trễ gộp 16.62%; các tháng còn lại chỉ 4.65% (`13_otd_summary.csv`). Gộp cả kỳ, tháng không spike trễ 4.48% so với 6.79% chung.
- **Xác nhận F-02, PP-04.** Hiệu chỉnh F-14 ("đỉnh tải"): chỉ 2017-11 trùng tháng sản lượng cao nhất (7,288 đơn). 2018-02 và 2018-03 có 6,555 và 7,003 đơn (`01_otd_by_month.csv`), thấp hơn, nên đỉnh tải **không** giải thích hai spike 2018. Nguyên nhân hai tháng này chưa rõ (giả thuyết RC-05, RC-02).

![Late rate by month](charts/01_late_by_month.png)

### Finding 2: Thời gian dồn ở chặng pickup → customer, nhưng bàn giao cũng chậm hơn ở đơn trễ [REAL DATA]

- Mẫu n = 95,105 đơn (đã loại pickup trước approved, nên khác 96,470 đơn ở các phân tích khác). Toàn bộ: `purchase → approved` trung vị 0.01 ngày, `approved → carrier pickup` 1.85 ngày (p90 6.02), `pickup → customer` 7.11 ngày (p90 18.95) (`02_stage_time_split.csv`).
- **Tỷ trọng theo thời gian trung bình:** `pickup → customer` chiếm **74.20%** tổng thời gian, `approved → pickup` **22.62%**; ở nhóm đơn trễ các tỷ trọng là 82.11% và 16.42%, ở nhóm đúng hạn 72.41% và 24.02% (`02_stage_time_split.csv`, cột `pct_of_total_mean_lead_time`).
- Đơn trễ có `pickup → customer` trung vị **26.20 ngày** so với **6.96 ngày** của đơn đúng hạn (p90 44.75 và 15.28); `approved → pickup` 3.07 so với 1.79 ngày (p90 13.99 và 5.75), tức chậm hơn 1.7 lần.
- **Cảnh báo tautology:** đơn trễ theo định nghĩa có thời gian giao dài hơn ngày hứa, nên so sánh đơn trễ với đơn đúng hạn một phần là hiển nhiên ở chặng vận chuyển; thông tin có giá trị hơn là tỷ trọng chặng bàn giao (khoảng 22.62% thời gian) và việc chặng này cũng chậm hơn ở đơn trễ (PP-06).
- Do Olist không có sự kiện trung gian, không tách được line-haul với last-mile.

![Leg days late vs on-time](charts/02_leg_days_late_vs_ontime.png)

### Finding 3: Northeast có tỷ lệ cao nhất; RJ có nhiều đơn trễ nhất nhưng chủ yếu do hai tháng spike [REAL DATA]

Số theo bang và vùng trong mục này lấy từ `12_late_volume_by_region.csv` (mọi đơn delivered, 2018-01..08); riêng lane lấy từ `03_late_by_state_lane.csv` (chỉ đơn một seller).

- **Tỷ lệ:** Northeast **14.44%** (4,669 đơn), North 12.36%, Central-West 7.93%, Southeast 6.95%, South 6.71%. Bang cao nhất: AL 22.22%, MA 19.94%, CE 19.12%, PI 16.67%, PA 16.56%, BA 14.08%, RJ 13.73%, ES 13.75%.
- **Khối lượng:** Southeast chiếm **62.73%** (2,558 đơn) đơn trễ; Northeast **16.53%** (674 đơn). Riêng **RJ có 871 đơn trễ (21.36% tổng đơn trễ)**, nhiều hơn cả Northeast; SP có 1,167 đơn trễ (28.62%) ở tỷ lệ 5.00%. Lane SP→RJ có 4,076 đơn trễ 15.97% (đơn một seller).
- **Đơn trễ tránh được theo cùng một quy tắc** (đóng 2/3 khoảng cách tới tỷ lệ Southeast 6.95%, như G-02): Northeast ≈ **233** đơn, RJ ≈ **287**, ES ≈ 47 (`12b_avoidable_late_orders.csv`). RJ vẫn lớn hơn Northeast về số đơn, nhưng chênh không lớn như phép tính trước (430) vốn dùng quy tắc khác nhau cho hai nhóm.
- **Tách tháng spike (trả lời câu hỏi treo ở INT-02):** tháng spike trong cửa sổ là 2018-02 và 2018-03. **RJ trễ 34.25% ở hai tháng spike (597 đơn, 68.54% đơn trễ của RJ) và chỉ 5.96% ở các tháng còn lại**; tháng RJ 2018-02 và 2018-03 trễ 34.02% và 34.49% (`14_priority_states_spike_split.csv`, `16_priority_states_by_month.csv`). Northeast trễ 27.36% ở tháng spike và **9.77% ngoài spike** (mức nền của cả nước ngoài spike là 4.65%, tức cao gấp 2.1 lần); ES 9.28% ngoài spike (765 đơn, mẫu nhỏ); North 7.03%.
- **Kết luận:** F-03 xác nhận về tỷ lệ và Northeast là vấn đề **vừa thường trực (9.77% ngoài spike) vừa chịu spike**; RJ có nhiều đơn trễ nhất nhưng chủ yếu là **hiệu ứng spike** (F-02), không phải một lane thường trực: ngoài spike RJ chỉ 5.96%, gần Southeast ngoài RJ (3.93%) hơn là Northeast. Do đó G-02 vẫn nên tập trung vào Northeast (phần thường trực); RJ và ES cần được **theo dõi ở dashboard và có playbook cho tháng spike** (RC-05, RC-02), không phải mở rộng G-02 (xem D-038 sau chỉnh).
- **Chưa biết nguyên nhân của hai tháng spike** (2018-02, 2018-03) ở RJ và Northeast cùng lúc: giả thuyết là nghẽn mạng lưới hoặc sự kiện bên ngoài, cần dữ liệu Atlas.

![Late rate by state](charts/03_late_by_state.png)

![Late volume by region](charts/12_late_volume_by_region.png)

![Spike vs non-spike by group](charts/14_spike_vs_nonspike_by_group.png)

### Finding 4: Trễ làm điểm review tụt mạnh ngay trong tuần đầu [REAL DATA]

- Điểm trung bình: đúng hạn **4.29** (9.31% chấm 1 đến 2 sao); trễ 1 đến 3 ngày **3.29** (32.18%); trễ 4 đến 7 ngày **2.10** (67.68%); trễ 8 đến 14 ngày **1.67** (80.22%); trễ từ 15 ngày **1.72** (78.43%) (`04_review_by_lateness.csv`).
- Mức giảm lớn nhất xảy ra trong 7 ngày đầu; sau 8 ngày điểm gần như phẳng. Hàm ý: thông báo chủ động có giá trị nhất khi báo được trước hoặc ngay khi trễ nhẹ (PP-10, F-07); trễ nhẹ vẫn làm gần một phần ba khách chấm 1 đến 2 sao.

![Review by lateness](charts/04_review_by_lateness.png)

### Finding 5: Ngày hứa dư lớn ở trung vị nhưng không đồng đều, đuôi Northeast và North gần chạm ngày hứa [REAL DATA]

- Toàn bộ: ngày hứa trung vị **23.23 ngày**, thực tế **10.22 ngày**, đệm trung vị **11.95 ngày**; 73.91% đơn giao sớm hơn hứa từ 7 ngày trở lên (`05_promise_buffer.csv`).
- Theo vùng, đệm trung vị 11.22 đến 16.07 ngày, nhưng **p90 thực tế của Northeast là 33.11 ngày so với ngày hứa trung vị 30.19 ngày** (tỷ lệ trễ theo D-006 là 12.72% trên toàn bộ đơn 2016 đến 2018, khác cửa sổ ở Finding 3), và North 36.56 so với 36.30 ngày (8.57%). Ở Southeast p90 thực tế 19.62 ngày thấp hơn ngày hứa trung vị 21.27 ngày (6.12%). Cột `late_pct_d006` theo D-006; `pct_after_promise_timestamp_strict` (8.11% toàn bộ) theo timestamp nghiêm ngặt hơn, chỉ để đối chiếu.
- **Xác nhận F-13 ở trung vị; ủng hộ phản biện của COO (DS-1, C-05).** "Đệm" không đồng đều: vùng đuôi dài đã dùng hết đệm, trong khi Southeast còn dư. Do đó không nên rút ngắn ngày hứa đồng loạt; hiệu chỉnh theo lane là hướng hợp lý (PP-07, RC-06): giữ hoặc kéo dài ở Northeast và North, ứng viên rút ngắn là Southeast.

![Promise vs actual](charts/05_promise_vs_actual.png)

### Finding 6: Freight chiếm tỷ lệ cao hơn ở vùng xa [REAL DATA]

- Freight / giá hàng: North **22.71%**, Northeast **21.74%**, South 17.68%, Central-West 17.59%, Southeast **15.18%**; toàn bộ 16.63%. Cước trung bình North R$ 36.80, Northeast R$ 32.27 và Southeast R$ 17.34 (`06_freight_ratio_by_region.csv`).
- Phù hợp với vùng xa và chi phí cao; ủng hộ PP-05 (khoảng cách và chi phí), không chứng minh nguyên nhân trễ.

### Finding 7: Seller bàn giao muộn đi cùng tỷ lệ trễ cao hơn 2 đến 5 lần, ở mọi vùng và mọi category kiểm tra [REAL DATA]

- Toàn bộ: **20.82%** (8,711 đơn) khi seller bàn giao sau hạn so với **5.38%** (87,758 đơn) khi đúng hạn, gấp **3.87 lần**; 8,711 / 96,470 = 9.03% đơn bị ảnh hưởng (`07_seller_handover_vs_late.csv`).
- **Theo vùng (tỷ số trễ khi giao muộn so với đúng hạn):** Southeast 21.13% so với 4.60% (**4.59 lần**); Central-West 20.98% so với 5.27% (**3.98 lần**); South 16.74% so với 4.86% (**3.44 lần**); North 20.42% so với 7.56% (**2.70 lần**); Northeast 24.55% so với 11.52% (**2.13 lần**). Khoảng cách **hẹp lại ở Northeast và North**, nơi tỷ lệ nền vốn cao, nhưng vẫn lớn.
- **Theo category (DS-3, đơn có đúng một category, 6 category nhiều đơn nhất):** tỷ số từ 3.17 lần (sports_leisure: 18.20% so với 5.75%) đến 5.40 lần (computers_accessories: 23.98% so với 4.44%); bed_bath_table 22.38% so với 6.25%, furniture_decor 22.15% so với 5.28%, health_beauty 25.85% so với 5.77%, housewares 19.70% so với 3.97% (`15_seller_handover_by_category.csv`).
- **Xác nhận F-16; loại trừ nhiễu theo vùng và theo category.** Vẫn là tương quan: chưa kiểm soát đặc điểm seller (quy mô, vị trí), trọng lượng, khoảng cách (INT-08: hàng hết hay cồng kềnh). Hạn chế này ghi ở D-041. Cập nhật bằng chứng cho PP-06 và RC-03.

![Seller handover by region](charts/07_seller_handover_by_region.png)

### Finding 8: Sáu quy tắc đơn giản chỉ dùng thông tin lúc pickup không đạt mục tiêu G-03 (in-sample) [REAL DATA]

Thử 6 quy tắc ngưỡng đơn giản trên 52,777 đơn (2018-01..08), tỷ lệ trễ nền 7.73%, **in-sample nên là cận trên lạc quan** (`11_early_warning_feasibility.csv`). G-03 (CHARTER-001) đòi recall ≥ 80% và precision ≥ 40% cho cờ gắn ≥ 24 giờ trước ngày hứa:

| Quy tắc (biết tại pickup) | Recall | Precision | % đơn bị gắn cờ |
|---|---|---|---|
| R1 seller bàn giao muộn | 24.77% | 22.43% | 8.53% |
| R2 số ngày còn lại < p50 transit của bang | 15.55% | 32.82% | 3.66% |
| R3 số ngày còn lại < p75 transit của bang | 26.88% | 21.23% | 9.78% |
| R4 số ngày còn lại < p90 transit của bang | 65.79% | 14.32% | 35.49% |
| R5 R1 hoặc R2 | 28.42% | 20.36% | 10.79% |
| R6 R1 hoặc R3 | 35.68% | 17.50% | 15.76% |

- **Kết quả:** không quy tắc nào trong sáu quy tắc gần mục tiêu. Precision cao nhất là 32.82% (lift khoảng 4.2 lần so với nền) nhưng recall chỉ 15.55%; muốn recall 65.79% phải gắn cờ 35.49% số đơn với precision 14.32%, tức đúng loại cảnh báo thừa mà Hub Ops lo (C-01, R-03).
- **Giới hạn của bằng chứng:** chỉ thử 6 quy tắc ngưỡng đơn giản, chưa thử mô hình thống kê đơn giản (ví dụ hồi quy logistic theo bang, category, trọng lượng, khoảng cách), và chưa có tập kiểm tra ngoài mẫu; vì vậy **không kết luận G-03 là không thể đạt** bằng dữ liệu tại pickup.
- **Giả thuyết (chưa kiểm được trên Olist):** tín hiệu trong vận chuyển (sự kiện hub, line-haul, last-mile) cần để cải thiện cờ, vì Olist không có các sự kiện này. G-03 vẫn đo trên lớp giả lập ở T14, T15 như đã định (D-021), nhưng kết quả đó phản ánh thiết kế generator; cần ghi vào rủi ro. Phát hiện này **điều chỉnh** giả định ban đầu rằng cờ SLA đơn giản là giải pháp công sức thấp (RC-02 trong RCA-001).

![Early warning feasibility](charts/11_early_warning_feasibility.png)

### Finding 9: Hiệu suất carrier khác nhau ngay cả khi so trong cùng vùng [SIMULATED DATA]

- Tổng thể (giao thành công): C02 Cruzeiro Log trễ **4.04%**, C01 6.15%, C05 8.34%, C03 9.64%, C04 Delta Norte **12.91%**. First-attempt success: C02 98.34%, C04 93.67% (`08_carrier_performance.csv`).
- Trong cùng vùng: Northeast, C04 13.63% so với C03 7.16%; Southeast, C02 3.39%, C01 6.15%, C05 9.20%, C03 10.36%. So sánh không hợp lệ nếu gộp vùng: C04 chỉ phục vụ Northeast và North.
- **Chỉ nhất quán với thiết kế (Y-synth):** pattern carrier là tham số cố ý (D-016, D-026). Dùng để thiết kế scorecard so sánh trong cùng bang (PP-08, F-09), không dùng làm kết luận về carrier.

![Carrier late by region](charts/08_carrier_late_by_region.png)

### Finding 10: Exception phát hiện muộn trong dữ liệu giả lập [SIMULATED DATA]

- Không tính LOST: **32.64%** exception phát hiện sau hơn 24 giờ, trễ phát hiện trung vị **16.88 giờ**, p90 **44.58 giờ**; từ phát hiện đến xử lý trung vị 20.61 giờ. LOST: trung vị 30.58 giờ, 59.62% sau 24 giờ, p90 72.07 giờ (`09_exception_detect_resolve.csv`).
- **Chỉ nhất quán với thiết kế (Y-synth, F-04, PP-01):** trễ phát hiện được sinh từ phân phối lognormal có tham số (D-025); đây là ngưỡng minh họa cho thiết kế KPI (KPI về phát hiện và xử lý), chưa phải đo thực.

![Exception detection lag](charts/09_exception_detection_lag.png)

### Finding 11: Ticket WISMO tập trung ở đơn trễ trong dữ liệu giả lập [SIMULATED DATA]

- Trên đơn của các shipment đã giao (96,469 đơn): **38.97** ticket WISMO / 100 đơn trễ so với **3.04** ở đơn đúng hạn; toàn bộ 5.47 WISMO và 9.05 ticket / 100 đơn (`10_wismo_late_vs_ontime.csv`).
- Chênh lệch với 5.89 trong ELS-001 F-05 (src: `17_reconcile_misc.csv`): 5.89 = toàn bộ 5,755 ticket WISMO chia cho 97,650 đơn (mọi trạng thái); AQ-09 chỉ tính đơn của shipment DELIVERED nên loại 476 ticket WISMO của đơn LOST hoặc hoàn (2 ticket WISMO chưa đóng). Baseline G-04 vẫn là **5.86** (D-009, D-035).
- **Chỉ nhất quán với thiết kế (Y-synth, F-05, PP-02):** tỷ lệ ticket theo trễ là tham số D-009 (0.40 và nhỏ hơn cho đơn đúng hạn).

### Tổng hợp xác nhận, hiệu chỉnh F-xx và cập nhật bằng chứng PP-xx

| F-xx | Kết quả | Chi tiết | PP-xx cập nhật |
|---|---|---|---|
| F-02 | Xác nhận, **hiệu chỉnh** | Có ba tháng spike (thêm 2017-11), không phải hai | PP-04 |
| F-03 | Xác nhận về tỷ lệ; **hiệu chỉnh** | Northeast vừa thường trực (9.77% ngoài spike) vừa chịu spike; RJ có nhiều đơn trễ nhất nhưng 68.54% rơi vào hai tháng spike (ngoài spike 5.96%) | PP-05, PP-04 |
| F-13 | Xác nhận ở trung vị, **hiệu chỉnh** | Đệm không đồng đều; đuôi NE/North gần chạm ngày hứa (ủng hộ DS-1) | PP-07 |
| F-14 | **Hiệu chỉnh** | Đỉnh tải chỉ khớp 2017-11, không khớp 2018-02..03 | PP-04, PP-09 |
| F-16 | Xác nhận; loại trừ nhiễu vùng và category | Tỷ số 3.87 lần gộp; theo vùng 2.13 (NE) đến 4.59 lần (SE); theo category 3.17 đến 5.40 lần; vẫn là tương quan | PP-06 |
| F-04, F-05, F-08, F-09, F-10 | Chỉ nhất quán thiết kế (Y-synth) | Không dùng làm bằng chứng vận hành | PP-01, PP-02, PP-03, PP-08, PP-09 |
| (giả định RC-02) | **Hiệu chỉnh** | 6 quy tắc đơn giản tại pickup không đạt G-03 (in-sample); tín hiệu in-transit là giả thuyết chưa kiểm | PP-01, PP-10 |

Các hiệu chỉnh trên được cập nhật vào `elicitation-summary.md` (v1.3), `pain-points.md` (v1.3) và `root-cause.md` (v1.3), ghi ở `deliverables/11-change/change-log.md`.

## Baseline KPIs

Baseline đo trên dữ liệu thật (REAL) trừ khi ghi SIMULATED. KPI chính thức và ID KPI-xx sẽ được định nghĩa ở T12; bảng này chỉ chốt số baseline.

| Metric | Baseline | Phạm vi | Nguồn SQL / kết quả | Gắn với |
|---|---|---|---|---|
| OTD tổng | 92.27% | 2018-01..08, 52,777 đơn | `13_otd_summary.sql` | G-01 |
| Tỷ lệ trễ tổng | 7.73% | cửa sổ 2018-01..08 | `13_otd_summary.sql` | G-01 |
| Tỷ lệ trễ ở tháng spike / không spike | 16.62% / 4.65% | cửa sổ 2018-01..08 | `13_otd_summary.sql` | G-01 |
| Tỷ lệ trễ cao nhất trong một tháng | 18.96% (2018-03) | 2017-01..2018-08 | `01_otd_by_month.sql` | G-01 (trần 8.0%) |
| Số tháng spike (> 8.0%) | 3 trên 20 tháng | 2017-01..2018-08 | `01_otd_by_month.sql` | G-01 |
| Tỷ lệ trễ Northeast | 14.44% | 2018-01..08 | `12_late_volume_by_region.sql` | G-02 |
| Tỷ lệ trễ Southeast (tham chiếu) | 6.95% | 2018-01..08 | `12_late_volume_by_region.sql` | G-02 |
| Tỷ trọng đơn trễ do RJ / phần RJ rơi vào tháng spike | 21.36% (871 đơn) / 68.54% | 2018-01..08 | `12_late_volume_by_region.sql`, `14_priority_states_spike_split.sql` | theo dõi dashboard; playbook spike |
| Tỷ lệ trễ Northeast ngoài spike / trong spike | 9.77% / 27.36% | 2018-01..08 | `14_priority_states_spike_split.sql` | G-02 (phần thường trực) |
| Tỷ lệ trễ toàn bộ đơn delivered (D-006) | 6.77% | toàn bộ đơn | `17_reconcile_misc.sql` | tham chiếu |
| Thời gian giao trung vị / p90 | 10.22 / 23.10 ngày | toàn bộ đơn delivered | `05_promise_buffer.sql` | tham chiếu |
| Approved → pickup trung vị / p90; tỷ trọng thời gian | 1.85 / 6.02 ngày; 22.62% | n = 95,105 | `02_stage_time_split.sql` | PP-06 |
| Đơn có seller bàn giao muộn | 9.03% (8,711 đơn) | toàn bộ | `07_seller_handover_vs_late.sql` | PP-06 |
| Tỷ lệ trễ khi seller giao muộn / đúng hạn | 20.82% / 5.38% (3.87 lần) | toàn bộ | `07_seller_handover_vs_late.sql` | PP-06 |
| Điểm review đơn đúng hạn / trễ 4 đến 7 ngày | 4.29 / 2.10 | toàn bộ | `04_review_by_lateness.sql` | G-05 (chỉ số kéo theo) |
| Freight / giá hàng | 16.63% (Northeast 21.74%) | toàn bộ | `06_freight_ratio_by_region.sql` | tham chiếu |
| Đơn pickup trước approved | 1.40% | đơn delivered | `17_reconcile_misc.sql` | PP-12 |
| Recall / precision của 6 quy tắc đơn giản tại pickup (R2 và R4 là hai đầu) | 15.55% / 32.82% (R2); 65.79% / 14.32% (R4) | 2018-01..08, in-sample | `11_early_warning_feasibility.sql` | G-03 (mục tiêu 80% / 40%; chỉ so sánh tham chiếu) |
| Trễ phát hiện exception, trung vị / % sau 24 giờ (SIMULATED) | 16.88 giờ / 32.64% | không tính LOST | `09_exception_detect_resolve.sql` | KPI đề xuất cho T12 (chưa gắn mục tiêu) |
| First-attempt success (SIMULATED) | tổng 97.32%; theo carrier C02 98.34%, C04 93.67% | giao thành công | `08_carrier_performance.sql` | PP-08 |
| WISMO / 100 đơn (SIMULATED) | 5.86 baseline G-04; 5.47 đo trên đơn delivered, 5.89 trên mọi đơn | lớp giả lập | `10_wismo_late_vs_ontime.sql`, `17_reconcile_misc.sql`, D-035 | G-04 |

## Implications for Requirements

Các gạch đầu dòng dưới đây sẽ thành BR hoặc BRL ở T09 và T10; chưa gán ID tại đây (BR-xxx và BRL-xxx định nghĩa ở `brd.md` và `business-rules.md`).

- **Trần tỷ lệ trễ theo tháng và tín hiệu spike:** hệ thống phải theo dõi tỷ lệ trễ theo tháng và theo tuần và cảnh báo khi vượt 8.0% (Finding 1; G-01); xử lý như mục tiêu theo tháng, không theo trung bình.
- **Phạm vi lane và spike:** dashboard theo lane phải hiển thị cả tỷ lệ và số lượng đơn trễ, tách tháng spike và ngoài spike; Northeast là mục tiêu thường trực của G-02 (9.77% ngoài spike); RJ và ES được theo dõi và có playbook cho tháng spike vì phần lớn đơn trễ của RJ rơi vào hai tháng spike (Finding 3, D-038).
- **Cờ first-mile:** một quy tắc nghiệp vụ gắn cờ khi quá `shipping_limit_date` của seller mà chưa có sự kiện pickup (R1: precision 22.43% ở recall 24.77%); coi là tín hiệu bổ sung, không phải cờ SLA duy nhất (Finding 7, Finding 8); khoảng cách tỷ lệ trễ hẹp hơn ở Northeast (2.13 lần) nên ngưỡng theo vùng.
- **Cờ AT_RISK dựa trên tiến độ:** sáu quy tắc đơn giản chỉ tại pickup không đạt G-03 (Finding 8); giả thuyết cần kiểm là dùng thêm sự kiện trong vận chuyển, ngưỡng theo p90 transit từng bang (p90 pickup → customer toàn bộ 18.95 ngày); mục tiêu G-03 cần đo lại với dữ liệu thật của Atlas và được xem là rủi ro.
- **Cảnh báo hai tầng và ngưỡng thông báo khách:** thông báo khách phải có ngưỡng và loại "có thể chậm" và "chắc chắn chậm" (C-01); trễ 1 đến 3 ngày đã làm 32.18% khách chấm 1 đến 2 sao nên không nên chờ trễ nặng mới báo (Finding 4).
- **Ngày hứa:** không rút ngắn đồng loạt; cần cho phép cấu hình ngày hứa theo lane và theo dõi khoảng giữa p90 thực tế và ngày hứa (Finding 5; C-05). Đây là quyết định kinh doanh của COO và Vận tải.
- **Scorecard carrier:** chỉ số theo carrier và theo bang, kèm số mẫu, so sánh trong cùng vùng; carrier xem và phản hồi trước chế tài (Finding 9; C-02).
- **Chất lượng dữ liệu đầu vào:** phát hiện dấu thời gian sai thứ tự (pickup trước approved: 1.40% đơn thật, src: `17_reconcile_misc.csv`) và gắn cờ DQ (PP-12; RC-09).
- **KPI phát hiện và xử lý exception (đề xuất cho T12):** đo thời gian từ khi xảy ra đến khi phát hiện, và từ phát hiện đến xử lý; ngưỡng cụ thể đặt sau khi có dữ liệu thật (Finding 10). Không liên kết với G-03, vốn là recall và precision của cờ SLA.
- **Phạm vi tích hợp và mức độ tin cậy dữ liệu giả lập:** mọi yêu cầu dựa trên dữ liệu giả lập phải được ghi là giả định cần xác nhận bằng dữ liệu thật của Atlas (D-035).

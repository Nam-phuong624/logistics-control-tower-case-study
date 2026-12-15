---
id: ELS-001
title: Elicitation Summary
version: 1.3
status: Draft
author: Lead BA
date: 2027-01-14
related: [STK-001, ELP-001, PER-001, CHARTER-001, BC-001, SDS-001]
---

# Elicitation Summary

| Thuộc tính | Giá trị |
|---|---|
| Document ID | ELS-001 |
| Phiên bản | 1.3 (cập nhật bằng chứng sau T07, xem mục Data Validation Update) |
| Ngày (in-world) | 2027-01-14 (tổng hợp sơ bộ) |
| Phạm vi | Chỉ gồm 8 phỏng vấn INT-01..INT-08. **Chưa gồm** job shadowing (2027-01-18), khảo sát và workshop exception; sẽ có bản tổng hợp lần 2 theo ELP-001 |
| Upstream | STK-001, ELP-001, PER-001, CHARTER-001, BC-001, SDS-001 |
| Nguồn | INT-01..INT-08 (tất cả **SIMULATED**) |

> **SIMULATED:** các buổi phỏng vấn là hư cấu. Mỗi phát hiện dưới đây là **giả thuyết cần kiểm chứng**, không phải sự thật. Cột "Verifiable" cho T07 có ba giá trị: **Y-real** = kiểm được trên dữ liệu public thật; **Y-synth** = chỉ kiểm tra tính nhất quán của lớp dữ liệu giả lập do dự án tự thiết kế, **không phải bằng chứng về vận hành thật** (vòng luẩn quẩn nếu dùng để "xác nhận"); **N** = cần nguồn khác (hợp đồng, pháp lý, khảo sát). Số liệu lấy từ `deliverables/02-stakeholders/signals/*.csv` (src: `src/analysis/elicitation_signals.py`) hoặc output upstream.

## Consolidated Findings

Confidence: H = nhiều nguồn độc lập và có số liệu; M = một đến hai nguồn hoặc số liệu giả lập; L = một nguồn, ý kiến.

| ID | Phát hiện | Nguồn | Confidence | Verifiable (T07) | Bằng chứng ban đầu |
|---|---|---|---|---|---|
| F-01 | Không có dòng thời gian chung của một lô; lãnh đạo và CS biết về trễ muộn, qua leo thang của client hoặc khách | INT-01, INT-03, INT-04, INT-08 | M | N | Lời kể; kiểm bằng khảo sát thời gian xử lý ticket |
| F-02 | Trễ tập trung ở vài tháng đột biến hơn là trải đều | INT-01 | H | Y-real | 2018-02: 14.13%, 2018-03: 18.96% (src: `deliverables/00-project/cost_outputs/late_by_month.csv`) |
| F-03 | Các bang Northeast/North trễ nhiều hơn rõ rệt | INT-02 | H | Y-real | MA 19.94%, CE 19.12%, PA 16.56% (src: `signals/late_pct_by_state_window.csv`) |
| F-04 | Exception được phát hiện muộn, thường nhờ carrier hoặc khách báo | INT-05, INT-06 | M | Y-synth | 32.64% sau 24 h, p90 44.58 h; LOST 59.62% sau 24 h (src: `signals/detection_lag_summary.csv`, `exception_detection_lag.csv`) |
| F-05 | WISMO là loại ticket lớn nhất của CS | INT-03 | M | Y-synth | 60.64% ticket; 5.89 / 100 đơn (đầu ra của generator, khác baseline G-04 là 5.86 / 100 đơn theo D-009; baseline của mục tiêu vẫn là 5.86, xem D-035) (src: `signals/ticket_mix.csv`, `tickets_per_100_orders.csv`) |
| F-06 | Chi phí của trễ phân tán trong sổ sách; phạt SLA marketplace là giả định lớn nhất | INT-01, INT-06 | M | N | Cần hợp đồng; business case giữ hai phiên bản (src: `deliverables/00-project/business-case.md`) |
| F-07 | Muốn báo chủ động cho khách nhưng có nguy cơ cảnh báo thừa | INT-03, INT-05 | M | N | Cần thử nghiệm ngưỡng; xem C-01 |
| F-08 | Dữ liệu từ carrier rời rạc; một phần sự kiện phải nhập tay | INT-04, INT-05, INT-07, INT-08 | M | Y-synth | MANUAL 10.35% sự kiện; C04 50.28% last-mile nhập tay (src: `signals/event_source_mix.csv`, `last_mile_manual_by_carrier.csv`) |
| F-09 | Scorecard carrier phải công bằng theo vùng; phạt thô sẽ làm hỏng quan hệ | INT-02, INT-04, INT-06 | M | Y-synth | Late% theo carrier 4.04 đến 12.91, nhưng vùng phục vụ khác nhau (src: `signals/late_pct_by_carrier_synthetic.csv`) |
| F-10 | Hub SP tập trung, nhiều lô qua chuyển hub | INT-02, INT-05 | M | Y-synth | SP 70.03% xuất phát; 61.91% cross-hub (src: `signals/origin_hub_share.csv`, `cross_hub_share.csv`) |
| F-11 | LGPD hạn chế thông báo chủ động và chia sẻ dữ liệu khách cho carrier | INT-03, INT-07 | L | N | Cần ý kiến pháp lý |
| F-12 | Cập nhật 15 đến 30 phút là đủ; công cụ không được thêm việc nhập liệu | INT-05, INT-07 | L | N | Yêu cầu phi chức năng giả thuyết |
| F-13 | Ngày hứa được đệm lớn so với thời gian giao thực | INT-01, INT-02 | H | Y-real | Trung vị hứa 23.23 ngày so với thực tế 10.22 ngày (src: `deliverables/01-data/profile_outputs/delivered_lead_times.csv`) |
| F-14 | Năng lực carrier và hub không co giãn ở đỉnh tải | INT-02, INT-05 | M | Y-real | Liên quan F-02; lượng đơn tháng 2018-01 đến 2018-03: 7,269 / 6,728 / 7,211 (src: `deliverables/01-data/profile_outputs/orders_per_month.csv`), nên đỉnh trễ 2018-02..03 không đi cùng đỉnh sản lượng; T07 cần kiểm giả thuyết "đỉnh tải" bằng dữ liệu khác |
| F-15 | COO muốn một KPI tổng, vận tải cần KPI theo lane | INT-01, INT-02 | M | N | Giải pháp thiết kế dashboard hai tầng; xem C-04 |
| F-16 | Đơn có seller giao cho carrier sau hạn trễ nhiều hơn rõ rệt | INT-08 | H | Y-real | 20.82% (8,711 đơn) so với 5.38% (87,758 đơn); 9.35% mặt hàng giao sau hạn (src: `signals/late_pct_by_seller_handover.csv`, `seller_handover_after_deadline.csv`) |

**Hệ quả cho T07:** chỉ F-02, F-03, F-13, F-14, F-16 được kiểm chứng trên dữ liệu thật. Với F-04, F-05, F-08, F-09, F-10 (Y-synth), T07 chỉ xác nhận pipeline và tính nhất quán với thiết kế SDS-001 (ví dụ C04 50% nhập tay và `quality_factor` của carrier là tham số thiết kế); kết luận vận hành phải chờ dữ liệu thật của Atlas (OQ-03, OQ-07).

**Lưu ý đọc F-16 / F-13:** F-16 là tương quan trên dữ liệu public thật, chưa phải nhân quả; T07 cần kiểm kiểm soát vùng. F-13 dùng toàn bộ đơn đã giao, không tách theo vùng.

**Tín hiệu sớm (từ dữ liệu giả lập):** trong 6,546 lô trễ, chỉ 1,337 có exception phát hiện ≥24 giờ trước ngày hứa, và 2,497 có bất kỳ exception nào (SIMULATED, src: `signals/late_shipments_early_signal.csv`). Điều này giới hạn tỷ lệ trễ mà cảnh báo dựa trên exception có thể bắt, và là đầu vào cho mục tiêu G-03 của Charter.

## Conflicts

| ID | Xung đột | Bên A | Bên B | Hướng xử lý đề xuất (đợi T06-T09) |
|---|---|---|---|---|
| C-01 | Báo chủ động mọi đơn trễ vs cảnh báo thừa | CS Lead (INT-03 Q3, Q5): báo mọi đơn dự kiến trễ | Hub Ops (INT-05 Q5, Q6): chỉ báo lô cần hành động | Cảnh báo hai tầng: nội bộ chặt, khách theo ngưỡng xác suất; thử bằng wireframe ở sprint 3 và thử thật ở sprint 5 (build 2). Liên quan F-07 |
| C-02 | Phạt carrier vs giữ quan hệ | Finance (INT-06 Q4): khấu trừ hóa đơn | Carrier Manager (INT-04 Q6): chỉ phạt có bằng chứng và ngưỡng thỏa thuận | Giai đoạn cảnh báo trước phạt, scorecard so sánh trong cùng bang. Liên quan F-09 |
| C-03 | Phạm vi tích hợp: nhiều định dạng vs kịp 12 tuần | IT (INT-07 Q7): phase 1 chỉ hai carrier có API và một carrier CSV | Carrier Manager (INT-04 Q10) và Vận tải (INT-02 Q10): cần carrier Northeast, và scorecard cần cả 5 carrier | Phase 1 với carrier có API và một CSV; carrier còn lại nhập tay có chuẩn hóa. Liên quan F-08 |
| C-04 | Một KPI tổng vs KPI theo lane | COO (INT-01 Q4) | Head of Transportation (INT-02 Q7) | Dashboard hai tầng. Liên quan F-15 |
| C-05 | Đệm hứa hẹn lớn (ít trễ) vs sức hấp dẫn của marketplace | Vận tải (INT-02 Q1, Q2): đệm bảo vệ khỏi phạt | COO (INT-01 Q5): hứa ngắn hơn là quyết định kinh doanh, và không đồng ý đọc trung vị là "đệm quá lớn" | Ngoài phạm vi Phase 1; ghi vào Open Questions. Liên quan F-13 |

## Open Questions

| ID | Câu hỏi | Chủ sở hữu | Cần cho |
|---|---|---|---|
| OQ-01 | Mức phạt SLA thực trong hợp đồng marketplace là bao nhiêu? | SH-06 Finance | T08, T11 (business case) |
| OQ-02 | Ai quyết định biên hứa hẹn theo lane và có thể đổi không? | SH-02 Vận tải, SH-01 COO | T08 |
| OQ-03 | Carrier nào có API, CSV hoặc chỉ email, và tần suất cập nhật? | SH-07 IT, SH-04 Carrier Manager | T08, T09 |
| OQ-04 | Mốc bắt đầu SLA với đơn boleto (khi thanh toán hay khi tạo đơn)? | SH-02 Vận tải, SH-06 Finance | T09 |
| OQ-05 | Hiển thị gộp thế nào cho đơn nhiều seller? | SH-05 CS, SH-08 Seller Success | T09 |
| OQ-06 | Căn cứ pháp lý LGPD cho thông báo chủ động? | Pháp lý, SH-07 IT | T09 (NFR), T10 |
| OQ-07 | Số liệu ticket thật (thời gian xử lý, kênh) để thay giả định? | SH-05 CS | T07, T11 |
| OQ-08 | Vận tải có là A cho thẩm quyền đổi carrier giữa chặng (RACI-001) không? | SH-02 Vận tải, SH-03 Hub Ops | T09 |

## Data Validation Update (T07)

Cập nhật sau khi chạy `deliverables/04-analysis/analysis-report.md` (AR-001). Chỉ các phát hiện Y-real được kiểm trên dữ liệu thật.

| ID | Kết quả | Hiệu chỉnh |
|---|---|---|
| F-02 | Xác nhận, **hiệu chỉnh** | Có ba tháng spike: 2017-11 (12.40%), 2018-02 (14.13%), 2018-03 (18.96%) (src: `deliverables/04-analysis/results/01_otd_by_month.csv`) |
| F-03 | Xác nhận về tỷ lệ; **hiệu chỉnh** | Northeast 14.44% vừa thường trực (9.77% ngoài tháng spike) vừa chịu spike; RJ có 871 đơn trễ (21.36%, nhiều hơn Northeast 674) nhưng 68.54% đơn trễ của RJ rơi vào hai tháng spike, ngoài spike chỉ 5.96% (src: `results/12_late_volume_by_region.csv`, `results/14_priority_states_spike_split.csv`) |
| F-13 | Xác nhận ở trung vị, **hiệu chỉnh** | Đệm không đồng đều: p90 thực tế Northeast 33.11 ngày so với ngày hứa trung vị 30.19 ngày, trễ theo D-006 là 12.72% (toàn bộ đơn 2016 đến 2018) (src: `results/05_promise_buffer.csv`); ủng hộ DS-1 |
| F-14 | **Hiệu chỉnh** | Chỉ 2017-11 trùng tháng sản lượng cao nhất (7,288 đơn); 2018-02..03 có 6,555 và 7,003 đơn nên không khớp đỉnh tải |
| F-16 | Xác nhận; loại trừ nhiễu vùng và category | Tỷ số trễ 3.87 lần gộp (20.82% vs 5.38%); theo vùng từ 2.13 lần (Northeast) đến 4.59 lần (Southeast); theo category 3.17 đến 5.40 lần; hẹp lại ở Northeast và North; vẫn là tương quan (src: `results/07_seller_handover_vs_late.csv`, `results/15_seller_handover_by_category.csv`); DS-3 một phần |

Các phát hiện Y-synth (F-04, F-05, F-08, F-09, F-10) chỉ nhất quán với thiết kế và không được nâng thành bằng chứng.

## Dissent Log

Bốn chỗ người được phỏng vấn **không đồng ý** hoặc chưa tin số liệu BA đưa ra, và BA không điều chỉnh câu hỏi để ép đồng thuận:

| ID | Phỏng vấn | Bất đồng | Xử lý |
|---|---|---|---|
| DS-1 | INT-01 Q5 | COO không đồng ý đọc chênh lệch 23.23 vs 10.22 ngày là "đệm quá lớn"; trung vị che đuôi Northeast | T07 tính phân bố ngày hứa và thực tế theo bang |
| DS-2 | INT-06 Q3 | Finance cho kịch bản base lạc quan và sẽ dùng kịch bản low | Business case giữ lưới độ nhạy; báo cáo cả kịch bản low |
| DS-3 | INT-08 Q3 | Seller Success không đồng ý rằng seller là nguyên nhân chính của trễ | T07 kiểm soát theo loại hàng và bang trước khi kết luận F-16 là nhân quả |
| DS-4 | INT-04 Q8, INT-05 Q2 | Carrier Manager không xác nhận được 50% nhập tay; Hub Ops nghĩ trễ phát hiện còn tệ hơn ở ca đêm và cuối tuần | Thêm vào OQ-03; đo theo ca khi có dữ liệu thật |

## Traceability tới các task sau

- T06 (As-Is, pain points): F-01, F-04, F-05, F-08 là đầu vào chính.
- T07 (phân tích dữ liệu): kiểm trên dữ liệu thật các phát hiện Y-real: F-02, F-03, F-13, F-14, F-16. Các phát hiện Y-synth (F-04, F-05, F-08, F-09, F-10) chỉ kiểm tính nhất quán của pipeline.
- T08 (To-Be, tùy chọn): C-01 đến C-05, OQ-01 đến OQ-03.

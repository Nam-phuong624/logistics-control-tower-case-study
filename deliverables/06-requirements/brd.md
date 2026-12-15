---
id: BRD-001
title: Business Requirements Document — Shipment Visibility & Exception Management (Control Tower), Phase 1
version: 1.1
status: Baselined
author: Lead BA
date: 2027-03-19
related: [CHARTER-001, BC-001, STK-001, RACI-001, ELS-001, PP-REG-001, RCA-001, AR-001, TOBE-001, GAP-REG-001, OPT-ANALYSIS-001, DEC-LOG]
---

# Business Requirements Document

> **SIMULATED:** Atlas Fulfillment, tên người, carrier, chi phí và đơn giá là hư cấu. Số liệu có nhãn **(thật)** lấy từ dữ liệu public Olist, **(SIMULATED)** từ lớp dữ liệu giả lập hoặc phỏng vấn giả lập; mọi con số ghi nguồn cạnh nó. BRD nói **cái gì** doanh nghiệp cần, không nói **làm thế nào**; thiết kế giải pháp thuộc T11 (SRS). Các ID BRL, FR, NFR, KPI được định nghĩa ở T10, T11, T14; tài liệu này chỉ mô tả nhóm.

## Executive Summary

**Vấn đề.** Atlas không có góc nhìn thống nhất về trạng thái từng lô hàng: thông tin nằm ở portal carrier, email và bảng tính. Ngoại lệ được phát hiện muộn, chủ yếu nhờ carrier hoặc khách báo (PP-01, PP-02, PP-03).

**Bằng chứng chính.**
- Tỷ lệ trễ tổng 7.73% (4,078 / 52,777 đơn, cửa sổ 2018-01..08, thật; src: `deliverables/04-analysis/results/` qua `13_otd_summary.sql`), nhưng **dồn vào các tháng đột biến**: ba tháng vượt 8.0% trên 20 tháng (2017-01..2018-08, khác cửa sổ 8 tháng ở trên) (2017-11: 12.40%, 2018-02: 14.13%, 2018-03: 18.96%; src: `01_otd_by_month.sql`). Hai tháng 2018-02 và 2018-03 chiếm 55.3% đơn trễ của cửa sổ (src: CHARTER-001).
- Northeast trễ 14.44% so với Southeast 6.95%; riêng ngoài tháng spike Northeast vẫn trễ 9.77% (src: `12_late_volume_by_region.sql`, `14_priority_states_spike_split.sql`).
- Đơn có seller bàn giao muộn trễ 20.82% so với 5.38% (3.87 lần; thật, src: `07_seller_handover_vs_late.sql`). Đây vẫn là tương quan, chưa phải quan hệ nhân quả (D-041).
- Điểm review đơn trễ 2.27 so với 4.29 đơn đúng hạn (thật, **toàn bộ dữ liệu 2016-2018**, không phải cửa sổ 8 tháng; src: `deliverables/01-data/profile_outputs/review_by_lateness.csv`).
- Sáu quy tắc đơn giản chỉ dùng thông tin lúc pickup không đạt G-03: precision cao nhất 32.82% (R2) nhưng recall 15.55%; recall cao nhất 65.79% (R4) ở precision 14.32% (in-sample; src: `11_early_warning_feasibility.sql`). Cờ SLA vì vậy là yêu cầu có **rủi ro khả thi**, không phải yêu cầu chắc chắn đạt.

**Mục tiêu.** G-01 đến G-04 (định nghĩa ở CHARTER-001): không tháng nào trễ quá 8.0%, Northeast xuống ≤ 9.4%, cờ SLA recall ≥ 80% và precision ≥ 40%, giảm ≥ 30% ticket WISMO.

**Giá trị và ràng buộc kinh tế (SIMULATED).** Lợi ích hằng năm kịch bản base R$ 47,618.90; chi phí build có thể chấp nhận để hòa vốn ≤ R$ 102,856.70 trong khi trần ngân sách là R$ 120,000 (src: BC-001, D-012). NPV của OPT-C âm ở mọi kịch bản (−43,956.54 ở base; src: `deliverables/05-to-be/cost_benefit.csv`), nên quyết định đầu tư lớn phụ thuộc cổng go/no-go tuần 6.

**Khuyến nghị đã chốt ở T08 (OPT-ANALYSIS-001).** Bắt đầu **OPT-A** (cải tiến quy trình, chi phí R$ 25,000, thua lỗ tối đa bị chặn) và giữ **OPT-C** (tự xây MVP gọn) làm giải pháp đích có điều kiện ở cổng tuần 6; OPT-A không qua bộ lọc must-have của T08 nên chỉ là bước đệm. Khuyến nghị không dựa vào NPV (OPT-A âm ở 7 trên 12 tổ hợp).

**Phạm vi BRD.** 21 yêu cầu nghiệp vụ (BR-001 đến BR-021; BR-021 thêm ở v1.1 theo CR-001) trong 6 capability, độc lập với giải pháp, áp dụng cho cả OPT-A và OPT-C; bảng "BR theo phase" (mục Scope) cho biết yêu cầu nào đạt được ở OPT-A và yêu cầu nào cần OPT-C. Mọi pain point PP-01 đến PP-12 được xử lý hoặc loại khỏi phạm vi có lý do (Phụ lục).

**Trạng thái Baselined có nghĩa gì.** Tập yêu cầu và ưu tiên được đóng băng làm baseline cho T10 đến T13; thay đổi đi qua change request (T16) và `deliverables/11-change/change-log.md`. Cách thực hiện (OPT-A hay OPT-C) vẫn chờ cổng tuần 6; BRD không phụ thuộc vào kết quả đó.

## Business Objectives

Các mục tiêu được **định nghĩa ở CHARTER-001**; bảng này chỉ tham chiếu và gắn BR hỗ trợ.

| Goal | Tham chiếu mục tiêu (CHARTER-001) | Baseline | BR hỗ trợ chính |
|---|---|---|---|
| G-01 | Không tháng nào trễ > 8.0% (T+9) | 3 trên 20 tháng vượt; tệ nhất 18.96% (thật, src: `01_otd_by_month.sql`) | BR-003, BR-006, BR-008, BR-009, BR-018, BR-020 |
| G-02 | Northeast từ 14.44% xuống ≤ 9.4% (T+6) | 14.44% (thật, src: `12_late_volume_by_region.sql`) | BR-003, BR-008, BR-018, BR-019 |
| G-03 | Cờ rủi ro SLA, recall ≥ 80% và precision ≥ 40% ≥ 24 giờ trước hạn (T+3) | Chưa có cơ chế; quy tắc pickup tốt nhất 15.55% / 32.82% (R2), 65.79% / 14.32% (R4) (thật, in-sample) | BR-007, BR-002, BR-004 |
| G-04 | Giảm ≥ 30% ticket WISMO so với 5.86 / 100 đơn (T+6) | 5.86 (SIMULATED, D-009) | BR-001, BR-012, BR-013 |

G-05 (review 1 đến 2 sao) là chỉ số kéo theo, không phải mục tiêu, theo CHARTER-001.

## Scope

### Trong phạm vi Phase 1

| Capability | Nội dung trong phạm vi | Phase |
|---|---|---|
| Visibility | Một dòng thời gian cho mỗi lô; chuẩn hóa trạng thái từ carrier; theo dõi bàn giao của seller; đo thời gian chờ ở hub; kiểm tra chất lượng dấu thời gian | 1a (thủ công) và 1b (công cụ) |
| SLA Risk | Cảnh báo vượt trần tháng; cờ rủi ro SLA; playbook tháng cao điểm | 1a (trần, playbook) và 1b (cờ) |
| Exception Management | Danh sách exception có chủ sở hữu và hạn xử lý; quyền quyết định và leo thang; giao thất bại, giao lại, hoàn hàng | 1a (quy trình ca) và 1b (công cụ) |
| Customer Communication | Tra cứu WISMO một nơi; thông báo chủ động hai mức; tuân thủ LGPD | 1b; thông báo thử bằng tay ở 1a |
| Carrier Performance | Scorecard công bằng theo vùng; giai đoạn cảnh báo trước chế tài; báo cáo chi phí trễ | 1a (bảng tính) và 1b |
| Reporting | Báo cáo hai tầng; báo cáo ngày hứa so với thực tế theo lane; định nghĩa KPI dùng chung | 1a và 1b |

**Phase 1a** là OPT-A: cải tiến quy trình và thủ công có chủ ý (Sprint 1 đến 3 của T08). **Phase 1b** là OPT-C nếu qua cổng tuần 6 (Sprint 4 đến 6, go-live 2027-03-29, theo CHARTER-001). Bảng "BR theo phase" ngay dưới đây cho biết từng BR đạt ở phase nào, nhất quán với bảng "To-Be theo phương án" ở `deliverables/05-to-be/to-be-process.md`.

### BR theo phase

1a = OPT-A (quy trình, bảng tính, họp giao ban); 1b = OPT-C nếu qua cổng tuần 6. "Một phần" nghĩa là đạt bằng thủ công, chưa tự động. Đánh giá nhất quán với bảng "To-Be theo phương án" (`deliverables/05-to-be/to-be-process.md`).

| BR | Phase | Đạt ở 1a | Phần chỉ có ở 1b |
|---|---|---|---|
| BR-001 | 1a (một phần) + 1b | Bảng tính chung cho dòng thời gian, nhập tay | Kho sự kiện chuẩn, tra cứu một nơi tự động |
| BR-002 | 1a (một phần) + 1b | Từ điển mã trạng thái, biểu mẫu chuẩn | Tiếp nhận tự động từ carrier có kênh số |
| BR-003 | 1a + 1b | Danh sách seller muộn hằng ngày (thủ công) | Cờ tự động ngay khi quá hạn |
| BR-004 | 1b | Không | Toàn bộ (cần sự kiện hub chuẩn hóa) |
| BR-005 | 1b | Không | Toàn bộ |
| BR-006 | 1a (một phần) + 1b | Báo cáo tháng bằng bảng tính | Cảnh báo theo tuần tự động |
| BR-007 | 1b (chưa chứng minh) | Không | Toàn bộ; khả thi G-03 là giả thuyết |
| BR-008 | 1a + 1b (một phần) | Playbook và họp, tài liệu | Cảnh báo vượt ngưỡng tự động; quyết định năng lực vẫn do con người |
| BR-009 | 1a (một phần) + 1b | Danh sách đầu ca và họp giao ban | Danh sách ưu tiên, owner, hạn xử lý tự động |
| BR-010 | 1a | Toàn bộ (quy trình, RACI) | Không |
| BR-011 | 1a (một phần) + 1b | Ghi nhận thủ công | Ghi nhận tự động từng lần giao |
| BR-012 | 1a (một phần) + 1b | Bảng tính chung giảm số công cụ | Một nơi trả lời không cần liên hệ carrier |
| BR-013 | 1a (thử thủ công) + 1b | Thông báo gửi tay, giai đoạn thử | Thông báo theo quy tắc |
| BR-014 | 1a + 1b | Toàn bộ (phê duyệt pháp lý; điều kiện trước mọi thông báo) | Không |
| BR-015 | 1a (một phần) + 1b | Scorecard bảng tính hằng tháng | Scorecard tự động kèm số mẫu |
| BR-016 | 1a | Toàn bộ (quy trình) | Không |
| BR-017 | 1a + 1b | Báo cáo bảng tính hằng quý | Hợp nhất tự động |
| BR-018 | 1a (một phần) + 1b | KPI theo lane thủ công | Hai tầng tự động, tách spike |
| BR-019 | 1a | Báo cáo phân tích định kỳ (như AR-001) | Tự động hóa |
| BR-020 | 1a | Toàn bộ (từ điển KPI) | Không |
| BR-021 | 1b (R2, hoãn theo CR-001) | Không | Toàn bộ (cần link tracking, lịch giao lại và căn cứ pháp lý DEP-3) |

Các yêu cầu OPT-A không đạt được (BR-004, BR-005, BR-007) chỉ có ở Phase 1b. Nếu cổng tuần 6 không đạt và dừng ở OPT-A, ba BR này không được thực hiện trong Phase 1.

### Ngoài phạm vi (Out of Scope) và lý do

| Hạng mục | Lý do | Xử lý |
|---|---|---|
| Warehouse management (WMS), tối ưu tuyến, billing và invoicing, ứng dụng mobile cho tài xế | Đã loại ở CHARTER-001 | Phase sau hoặc dự án khác (R-05) |
| Thay đổi ngày hứa cho khách (PP-07) | Quyết định kinh doanh của COO và Vận tải, không thuộc quyền BA (C-05, OQ-02) | Chỉ cung cấp báo cáo đầu vào (BR-019) |
| Cam kết năng lực hoặc hợp đồng carrier mới ở vùng xa | Quyết định của Vận tải và Finance (GAP-13) | BR-008 chỉ yêu cầu playbook và tiêu chí; điều khoản hợp đồng ngoài Phase 1 |
| Mô hình dự đoán học máy cho cờ rủi ro | Dữ liệu thật của Atlas chưa có; quy tắc đơn giản mới là bước đầu (RC-02, D-038) | Xem lại ở Phase 2 khi có sự kiện thật |
| Phạt carrier tự động | Cần phê duyệt Finance và quan hệ carrier (C-02) | BR-016 chỉ yêu cầu giai đoạn cảnh báo |
| Nhiều client marketplace | Phase 1 phục vụ một client | Phase 2 |

## Stakeholders

Chi tiết ở STK-001 (`deliverables/02-stakeholders/stakeholder-register.md`) và RACI-001; bảng này chỉ tham chiếu SH-xx (tên là SIMULATED).

| SH | Vai trò | Quan tâm chính trong BRD | BR liên quan |
|---|---|---|---|
| SH-01 | COO (Sponsor) | Cắt tháng đột biến, một KPI tổng, phê duyệt go/no-go | BR-006, BR-018, BR-020 |
| SH-02 | Head of Transportation | KPI theo lane, giảm trễ Northeast, quyết định đổi carrier và ngày hứa | BR-008, BR-010, BR-018, BR-019 |
| SH-03 | Hub Operations Manager | Danh sách exception không quá tải, quy trình ca | BR-009, BR-010, BR-011 |
| SH-04 | Carrier Relationship Manager | Scorecard công bằng, giai đoạn cảnh báo | BR-015, BR-016 |
| SH-05 | Customer Service Lead | Giảm WISMO, thông báo chủ động hai mức | BR-001, BR-012, BR-013 |
| SH-06 | Finance Controller | Chi phí trễ đo được, phạt SLA xác nhận | BR-017 |
| SH-07 | IT Lead / Solution Architect | Chuẩn hóa tích hợp, không thêm nhập liệu, LGPD | BR-002, BR-005, BR-014 |
| SH-08 | Seller Success Manager | Cờ seller bàn giao muộn | BR-003 |
| SH-09 | Data Analyst | Định nghĩa KPI thống nhất (D-006) | BR-020, BR-005 |
| SH-10 | Đại diện 5 carrier | Giảm yêu cầu báo cáo thủ công, quyền phản hồi | BR-002, BR-016 |
| SH-11 | End customer | Biết đơn đang ở đâu, được báo sớm | BR-012, BR-013 |
| SH-12 | Marketplace client | Cam kết SLA, báo cáo hiệu suất | BR-006, BR-018 |
| SH-13 | Legal / DPO (LGPD) | Căn cứ pháp lý cho thông báo chủ động | BR-014 |

## Business Requirements

Quy ước. **Priority** theo MoSCoW và kế thừa từ GAP-REG-001 (Must là cần cho G-01..G-04 ở Phase 1), với bốn ngoại lệ có lý do: **BR-007 Should** (G-03 là mục tiêu charter nhưng khả thi chưa chứng minh, GAP-04 là Should); **BR-011 Should** dù GAP-03 là Must (GAP-03 chia hai: hàng đợi và ownership là Must ở BR-009 và BR-010; ghi nhận giao lại và hoàn hàng chỉ là mở rộng, dữ liệu là tham số thiết kế SIMULATED, không cản G-01..G-04); **BR-017 Could** (tách khỏi GAP-08 Should vì giá trị trực tiếp thấp nhất); **BR-019 Could** dù GAP-09 là Out (GAP-09 gồm việc đổi ngày hứa, ngoài Phase 1; BR-019 chỉ là báo cáo đầu vào, nên Could chứ không Out). Ngoài ra BR-014 và BR-020 là Must do tính điều kiện, không có GAP riêng. **Source** liệt kê PP, G, F, GAP; **Measure of success** nêu baseline và mục tiêu; **mục tiêu ghi "đề xuất" là giả định của BA, chốt ở T14** (KPI-xx), chưa có xác nhận của sponsor. Mọi BR ghi **cái gì**, không ghi công nghệ hay cách làm.

### Visibility

| ID | Business requirement | Rationale | Source | Priority | Measure of success |
|---|---|---|---|---|---|
| BR-001 | Atlas must be able to see, for every shipment, a single chronological record of its status events from first-mile to delivery or return, available to Customer Service, Hub Operations and Transportation. | CS hiện mở 3 đến 4 công cụ cho một ticket WISMO; không ai sở hữu dòng thời gian của lô (RC-01). | PP-02, PP-01, PP-03; G-04; F-01, F-05; GAP-01 | Must | Số công cụ cần mở cho một ticket WISMO: baseline 3 đến 4 (phỏng vấn SIMULATED, INT-03), mục tiêu 1. Thời gian xử lý WISMO trung vị baseline 36.12 giờ elapsed (SIMULATED, src: `deliverables/03-as-is/metrics/sim_ticket_handling.csv`); mục tiêu đề xuất ≥ 30% giảm, chốt ở T14 |
| BR-002 | Atlas must be able to receive shipment status from every partner carrier, whatever delivery channel the carrier uses, and express it in one agreed set of status meanings, without adding manual data entry for staff. | Một phần sự kiện nhập tay (10.35%; C04 50.28% last-mile, SIMULATED); mã trạng thái khác nhau giữa carrier (RC-04); nhân viên không muốn thêm việc nhập liệu (F-12). | PP-03, PP-08; G-03; F-08, F-12; GAP-02 | Must | Tỷ lệ sự kiện nhập tay: baseline 10.35% (SIMULATED, src: `deliverables/02-stakeholders/signals/event_source_mix.csv`); mục tiêu đề xuất giảm một nửa ở carrier có kênh tự động, chốt ở T14. Độ trễ cập nhật chấp nhận được 15 đến 30 phút (F-12, giả thuyết cần xác nhận) |
| BR-003 | Atlas must be able to know, on the day it happens, when a seller has not handed over an order to the carrier by the agreed handover deadline, and to give Seller Success a short daily list to act on. | Đơn có seller bàn giao muộn trễ 20.82% so với 5.38% (3.87 lần; thật); 9.03% đơn bị ảnh hưởng; Atlas hiện không thấy tín hiệu này. Vẫn là tương quan (D-041). | PP-06; G-01, G-02; F-16; GAP-05 | Must | Tỷ lệ đơn quá hạn bàn giao được gắn cờ trong ngày: baseline 0% (chưa có cơ chế), mục tiêu đề xuất 100%. Tỷ lệ trễ nhóm đơn có cờ so với nền 20.82% (thật, src: `07_seller_handover_vs_late.sql`); mức giảm kỳ vọng chưa biết, đo trong Phase 1a |
| BR-004 | Atlas must be able to measure how long shipments wait at each hub, so that a suspected hub bottleneck can be confirmed or rejected with data. | Chặng hub chỉ là giả thuyết; thời gian hub trong dữ liệu giả lập là nội suy nên không phải bằng chứng (D-025, PP-09). | PP-09; G-03; F-10; GAP-11 | Should | Baseline: không đo được. Mục tiêu: có thời gian chờ trung vị và p90 theo hub trong báo cáo hằng tuần; không đặt ngưỡng cho tới khi có dữ liệu thật |
| BR-005 | Atlas must be able to detect shipment records whose timestamps are inconsistent and flag them for correction before they are used in any KPI. | 1.40% đơn thật có pickup trước approved; KPI sai nếu không loại (RC-09). | PP-12; G-01; GAP-10 | Could | Tỷ lệ đơn có dấu thời gian sai thứ tự: baseline 1.40% (thật, src: `17_reconcile_misc.sql`); mục tiêu: 100% được gắn cờ và báo cáo hằng tuần |

### SLA Risk

| ID | Business requirement | Rationale | Source | Priority | Measure of success |
|---|---|---|---|---|---|
| BR-006 | Atlas must be able to see its late-delivery rate for each month and each week against the 8.0% monthly ceiling, and be alerted when the ceiling is, or is on track to be, exceeded. | Trễ dồn vào ba tháng spike; mục tiêu đúng là cắt đỉnh, không giảm trung bình (D-011). Phát hiện sớm trong tháng cho phép hành động. | PP-04; G-01; F-02; GAP-06 | Must | Số tháng vượt 8.0%: baseline 3 trên 20 (thật, src: `01_otd_by_month.sql`), mục tiêu 0 (G-01). Thời gian từ lúc vượt ngưỡng tuần đến lúc COO nhận cảnh báo: mục tiêu đề xuất trong cùng ngày |
| BR-007 | Atlas must be able to identify, early enough to act, the shipments that are likely to miss their promised delivery date, and to measure how often such flags are correct and how many late shipments they catch. | Mục tiêu G-03; quy tắc đơn giản tại pickup không đạt (precision tối đa 32.82%, recall tối đa 65.79%, không quy tắc nào đạt cả hai). Cờ chỉ có giá trị nếu cả hai chỉ số được đo. | PP-01, PP-10; G-03; F-04, F-07; GAP-04; AR-001 Finding 8 | Should | Recall ≥ 80% và precision ≥ 40% ở ≥ 24 giờ trước ngày hứa (G-03). **Rủi ro:** mục tiêu chưa chứng minh khả thi; chỉ đo được trên dữ liệu giả lập (Y-synth, D-035). Cho phép điều chỉnh mục tiêu nếu dữ liệu thật của Atlas cho thấy giới hạn (D-038). Priority Should theo GAP-04 dù G-03 là mục tiêu charter, vì khả thi chưa được chứng minh |
| BR-008 | Atlas must be able to follow a defined plan for peak-load months and for slow lanes, including when to trigger it, when to reroute volume between carriers in the same region, and who decides. | Northeast trễ 9.77% cả ngoài spike và 27.36% trong spike; hai tháng 2018-02 và 2018-03 chiếm 55.3% đơn trễ; không thấy năng lực carrier vùng xa (RC-05, giả thuyết). | PP-05, PP-04; G-01, G-02; F-03, F-14; GAP-13 | Should | Có playbook được Vận tải phê duyệt trước 2027-11 (đợt cao điểm đầu tiên sau go-live, CHARTER-001, G-01 T+9). Northeast từ 14.44% xuống ≤ 9.4% (G-02; src: `12_late_volume_by_region.sql`) |

### Exception Management

| ID | Business requirement | Rationale | Source | Priority | Measure of success |
|---|---|---|---|---|---|
| BR-009 | Atlas must be able to know, for every shipment exception (failed delivery, lost, misrouted, damaged), how urgent it is, who is responsible for it and by when it must be resolved, and to see all open exceptions ranked by urgency. | Exception thường được phát hiện nhờ carrier hoặc khách; 32.64% phát hiện sau 24 giờ, p90 44.58 giờ (SIMULATED); chưa ai sở hữu (RC-01). Cách làm (xem danh sách đầu ca) thuộc quy trình ca và nhóm "Ưu tiên exception" ở Business Rules Summary. | PP-01; G-01, G-03; F-04; GAP-03 | Must | Tỷ lệ exception phát hiện sau 24 giờ: baseline 32.64% (SIMULATED, src: `deliverables/02-stakeholders/signals/detection_lag_summary.csv`); mục tiêu đề xuất giảm một nửa, chốt ở T14. 100% exception mở có owner và hạn xử lý |
| BR-010 | Atlas must have a clear rule for who may decide to reattempt, reroute or return a shipment, who must be consulted, and when an unresolved exception is escalated. | Trách nhiệm chia giữa Vận tải, Hub Ops, CS (RACI-001); thẩm quyền đổi carrier giữa chặng chưa rõ (OQ-08); Hub Ops lo quá tải. | PP-01, PP-02; G-01; GAP-12 | Must | RACI cho exception được SH-02 và SH-03 phê duyệt trước go-live; tỷ lệ exception quá hạn xử lý mà chưa leo thang: mục tiêu 0% |
| BR-011 | Atlas must be able to record, for each shipment with a failed delivery, every delivery attempt and the final outcome (delivered after reattempt or returned to seller), within the agreed maximum number of attempts. | Dữ liệu giả lập cho thấy 2.68% lô thất bại lần đầu, tối đa 2 lần; 75 lô hoàn về seller (SIMULATED, src: `deliverables/03-as-is/metrics/sim_last_mile.csv`). Các con số là tham số thiết kế, không phải bằng chứng về Atlas. | PP-01; G-03; GAP-03 | Should | Baseline first-attempt success 97.32% (SIMULATED, src: `sim_last_mile.csv`); mục tiêu: 100% lô thất bại có ghi nhận kết quả cuối; KPI giao lần đầu chốt ở T14 |

### Customer Communication

| ID | Business requirement | Rationale | Source | Priority | Measure of success |
|---|---|---|---|---|---|
| BR-012 | Atlas must be able to answer a customer's or client's "where is my order" inquiry from one place, with the current status and the expected delivery date, without contacting the carrier. | WISMO là 60.64% ticket, 5.89 / 100 đơn (SIMULATED); xử lý trung vị 36.12 giờ elapsed. | PP-02; G-04; F-05; GAP-01 | Must | WISMO / 100 đơn: baseline 5.86 (SIMULATED, D-009; generator cho 5.89, D-035), mục tiêu ≤ 4.10 (G-04). Tỷ lệ ticket WISMO trả lời không cần liên hệ carrier: mục tiêu đề xuất ≥ 90%, chốt ở T14 |
| BR-013 | Atlas must be able to tell a customer in advance when their order is likely or certain to be late, distinguishing the two situations, and to control how many wrong notifications reach customers. | Điểm review đơn trễ 2.27 so với 4.29 và 62.42% đơn trễ chấm 1 đến 2 sao (thật, toàn bộ 2016-2018; cửa sổ 2018-01..08 là 62.94%); trễ 1 đến 3 ngày đã có 32.18% 1 đến 2 sao (Finding 4, AR-001). CS và Hub Ops chưa đồng ý ngưỡng (C-01). Hai mức ("có thể chậm", "chắc chắn chậm") và giai đoạn thử do CS duyệt tin đầu là quy tắc, nằm ở nhóm "Thông báo khách". | PP-10, PP-02; G-04; F-07; GAP-07 | Should | Số ticket WISMO của đơn đã được báo trước so với đơn chưa báo: đo trong giai đoạn thử, chưa có baseline. Tỷ lệ thông báo sai (báo trễ nhưng đơn đúng hạn): giới hạn đề xuất chốt ở T14 (R-03). Phụ thuộc BR-014 |
| BR-014 | Atlas must only send proactive customer notifications on a legal basis approved by Legal / DPO, using the minimum personal data, and must be able to show what was sent and to whom. | LGPD hạn chế thông báo và chia sẻ dữ liệu khách cho carrier (F-11, R-04); căn cứ pháp lý chưa xác nhận (OQ-06). | PP-10; G-04; F-11; GAP-07 | Must (điều kiện bật BR-013) | Có văn bản phê duyệt của Legal / DPO trước khi bật thông báo; 100% thông báo có nhật ký gửi. Không có BR-013 nào được bật khi BR-014 chưa thỏa |
| BR-021 | Atlas must be able to let a customer whose first delivery attempt failed choose a new delivery date through a secure personal link, within the maximum number of delivery attempts, without contacting Customer Service. | CR-001 (Customer Service Lead, SIMULATED): dữ liệu giả lập cho thấy 2.68% lô thất bại lần đầu, cao nhất ở Northeast 6.03% và North 5.56%; ticket WISMO / 100 lô là 13.17 khi có lần giao thất bại so với 5.18 khi không (SIMULATED, src: `deliverables/11-change/cr001_evidence.csv`). Phần ticket tăng thêm chỉ khoảng 3.6% trong 5,755 WISMO và đã lẫn hiệu ứng trễ (khi tách theo lô trễ, lần thất bại không tăng WISMO) nên lợi ích trần thấp; CCB hoãn sang R2 (D-057). | PP-01, PP-02; G-04; CR-001 | Should (R2) | Trong R2: tỷ lệ lô thất bại lần đầu có khách đổi lịch qua link (mục tiêu đặt khi kích hoạt R2); ticket WISMO / 100 lô có lần giao thất bại giảm từ 13.17 (SIMULATED) về gần 5.18; 0 lần giao thứ 3 không phép (BRL-004) |

### Carrier Performance

| ID | Business requirement | Rationale | Source | Priority | Measure of success |
|---|---|---|---|---|---|
| BR-015 | Atlas must be able to compare carriers on delivery performance within the same destination region or state, showing the number of shipments behind each figure. | Carrier khác nhau ngay cả trong cùng vùng (Northeast: C04 13.63% so với C03 7.16%; SIMULATED, src: `08_carrier_performance.csv`), nhưng so sánh thô giữa các vùng gây hiểu sai (F-09). Scorecard hiện làm thủ công từ email và file. | PP-08; G-01, G-02; F-09; GAP-08 | Should | Thời gian lập scorecard hằng tháng: baseline "nhiều ngày" (phỏng vấn SIMULATED, INT-04); mục tiêu đề xuất ≤ 1 ngày. 100% số liệu có kèm số mẫu |
| BR-016 | Atlas must ensure that no carrier is penalised for late deliveries without the carrier first knowing the evidence and having the chance to respond, and without Finance agreeing to the penalty. | Phạt thô làm hỏng quan hệ carrier (C-02, F-09); chế tài là quyết định của Finance và Carrier Manager. Các giai đoạn (cảnh báo, phản hồi, phê duyệt) là quy tắc ở nhóm "Chế tài carrier". | PP-08, PP-11; G-01; F-09; GAP-08 | Should | Tỷ lệ cảnh báo carrier có phản hồi ghi nhận: mục tiêu đề xuất 100%; số tranh chấp scorecard: baseline chưa đo, theo dõi |
| BR-017 | Atlas must be able to see the total cost of late deliveries in one report, so that Finance can compare it with the cost of solving the problem. | Chi phí trễ phân tán nhiều sổ; ước tính mô phỏng R$ 156,286.62 / năm, R$ 95,116.62 nếu không có phạt SLA (SIMULATED, src: `deliverables/00-project/cost_outputs/cost_of_problem.csv`); phạt SLA là giả định lớn nhất (OQ-01). | PP-11; G-01; F-06; GAP-08 | Could | Có một báo cáo chi phí trễ hằng quý được Finance xác nhận; phần phạt SLA thay bằng số hợp đồng thật khi OQ-01 được giải quyết. Tách khỏi nhóm Should của GAP-08 vì giá trị trực tiếp thấp nhất |

### Reporting

| ID | Business requirement | Rationale | Source | Priority | Measure of success |
|---|---|---|---|---|---|
| BR-018 | Atlas must be able to give executives one overall view (monthly late rate against the 8.0% ceiling) and give Transportation a lane-level view showing both the late rate and the number of late orders, separating peak months from other months. | COO muốn một KPI tổng, Vận tải cần KPI theo lane (C-04, F-15). RJ có 871 đơn trễ (21.36%) nhưng 68.54% rơi vào hai tháng spike, trong khi Northeast trễ cả ngoài spike (9.77%); tỷ lệ một mình sẽ gây hiểu sai (thật, src: `12_late_volume_by_region.sql`, `14_priority_states_spike_split.sql`). | PP-04, PP-05; G-01, G-02; F-02, F-03, F-15; GAP-06 | Must | Báo cáo hằng tuần và hằng tháng đúng hạn; 100% KPI cấp lane hiển thị tỷ lệ, số lượng và phân tách spike. COO và Vận tải xác nhận ở UAT (T15) |
| BR-019 | Atlas must be able to see, per lane, the gap between the promised delivery date and the actual delivery time (including the slow tail), as input for the business decision on promise dates. | Ngày hứa trung vị 23.23 ngày so với thực tế 10.22 ngày, nhưng p90 thực tế Northeast 33.11 ngày so với ngày hứa 30.19 ngày (thật, src: `05_promise_buffer.sql`); trung vị che đuôi. Quyết định đổi ngày hứa ngoài Phase 1. | PP-07, PP-05; G-02; F-13; GAP-09 | Could | Có báo cáo khoảng đệm theo lane hằng quý; không có mục tiêu thay đổi ngày hứa (quyết định của COO và Vận tải) |
| BR-020 | Atlas must use one agreed definition of "late delivery" and of each reported KPI across all reports and all teams. | Trễ có thể tính ở mức timestamp hoặc mức ngày và cho kết quả khác nhau; định nghĩa thống nhất là D-006 (trễ khi ngày giao thực tế lớn hơn ngày dự kiến, cấp ngày, trên đơn đã giao). Data Analyst và COO cần cùng một số. | PP-04, PP-05; G-01; F-15; GAP-06 | Must | Một từ điển KPI được SH-01 và SH-09 phê duyệt (KPI-xx ở T14); 0 báo cáo dùng định nghĩa khác |

**Tổng kết ưu tiên:** Must: BR-001, 002, 003, 006, 009, 010, 012, 014, 018, 020 (10); Should: BR-004, 007, 008, 011, 013, 015, 016, 021 (8); Could: BR-005, 017, 019 (3). Ưu tiên Must trùng với các GAP Must (GAP-01, 02, 03, 05, 06, 12) cộng BR-014 (điều kiện pháp lý) và BR-020 (định nghĩa KPI).

## Business Rules Summary

Mô tả theo nhóm; **ID BRL-xxx và nội dung chính thức được định nghĩa ở T10** (`business-rules.md`). Các quy tắc dưới đây chỉ là đầu vào, một số tham số còn mở.

| Nhóm quy tắc | Mô tả | Nguồn | Tham số còn mở |
|---|---|---|---|
| Định nghĩa trễ | Đơn trễ khi ngày giao thực tế lớn hơn ngày dự kiến (cấp ngày), tính trên đơn đã giao (D-006) | D-006, BR-020 | Mốc bắt đầu SLA với đơn boleto (OQ-04) |
| Trần và tháng spike | Tháng có tỷ lệ trễ > 8.0% là tháng spike (D-011); tính cảnh báo theo tuần và theo tháng | G-01, BR-006 | Ngưỡng cảnh báo theo tuần |
| Cờ bàn giao seller | Cờ khi quá hạn bàn giao mà chưa có sự kiện pickup | BR-003, F-16 | Cách hiển thị đơn nhiều seller (OQ-05) |
| Cờ rủi ro SLA | Cờ khi tiến độ so với ngày hứa thấp hơn ngưỡng theo lane; recall và precision đo song song | BR-007, G-03 | Ngưỡng theo lane; tín hiệu trong vận chuyển (giả thuyết) |
| Ưu tiên exception | Mức ưu tiên theo loại và mức rủi ro; hạn xử lý theo mức | BR-009 | Hạn xử lý theo loại exception (dữ liệu thật chưa có) |
| Quyền quyết định | Ai quyết định reattempt, reroute, hoàn hàng; khi nào leo thang | BR-010, RACI-001 | Thẩm quyền đổi carrier giữa chặng (OQ-08) |
| Giao lại và hoàn hàng | Số lần giao tối đa trước khi hoàn về seller | BR-011 | Số lần tối đa theo hợp đồng carrier |
| Thông báo khách | Hai mức, kênh khách chọn, CS duyệt ở giai đoạn thử, chỉ gửi khi có căn cứ pháp lý | BR-013, BR-014, C-01 | Ngưỡng hai mức; căn cứ LGPD (OQ-06) |
| So sánh carrier | Chỉ so cùng bang hoặc vùng, kèm số mẫu và cỡ mẫu tối thiểu | BR-015, F-09 | Cỡ mẫu tối thiểu |
| Chế tài carrier | Cảnh báo, quyền phản hồi, rồi mới phạt; phạt cần Finance duyệt | BR-016, C-02 | Mức phạt SLA hợp đồng (OQ-01) |
| Chất lượng dữ liệu | Bản ghi có dấu thời gian sai thứ tự bị gắn cờ và loại khỏi KPI cho tới khi sửa | BR-005, PP-12 | Cách xử lý bản ghi bị loại |

## Assumptions and Constraints

### Giả định

| # | Giả định | Nguồn | Nếu sai |
|---|---|---|---|
| A-1 | Phần lớn carrier gửi được sự kiện qua API hoặc file định kỳ; carrier còn lại dùng biểu mẫu chuẩn (OQ-03) | CHARTER-001, R-01, R-02 | BR-002 chỉ đạt một phần; Northeast phải có mặt trong tích hợp Phase 1 |
| A-2 | Lớp dữ liệu vận hành (hub, carrier, sự kiện, ticket) là **SIMULATED**; kết quả đo trên đó chỉ là kiểm tra tính nhất quán (D-001, D-035) | D-001 | Mọi số về exception, WISMO, carrier cần đo lại bằng dữ liệu thật của Atlas |
| A-3 | Chi phí, đơn giá, tỷ lệ thu lợi và chiết khấu là giả định (D-009, D-010, D-014, D-039, D-040) | BC-001, OPT-ANALYSIS-001 | Quyết định OPT-C đổi theo báo giá thật và phạt SLA thực |
| A-4 | Dữ liệu Olist (2016 đến 2018) đại diện cho hành vi đơn hàng của client | D-001 | Baseline và ngưỡng 8.0% cần hiệu chỉnh |
| A-5 | Sponsor và các owner tham gia workshop; go/no-go ở tuần 6 | CHARTER-001 | Trượt tiến độ 12 tuần |
| A-6 | Quan hệ giữa seller bàn giao muộn và trễ là tương quan; BR-003 không cam kết giảm nhân quả (D-041) | AR-001 Finding 7 | Lợi ích BR-003 thấp hơn kỳ vọng |

### Ràng buộc

| # | Ràng buộc | Nguồn |
|---|---|---|
| K-1 | Thời gian 12 tuần, 6 sprint 2 tuần; go-live 2027-03-29 | CHARTER-001 |
| K-2 | Ngân sách tối đa R$ 120,000 (SIMULATED); build ≤ R$ 102,856.70 để hòa vốn ở kịch bản base (D-012) | CHARTER-001, BC-001 |
| K-3 | LGPD: tối thiểu hóa dữ liệu cá nhân, cần căn cứ pháp lý cho thông báo chủ động | CHARTER-001, F-11 |
| K-4 | Không thêm việc nhập liệu cho vận hành (F-12) | ELS-001 |
| K-5 | Không có dữ liệu tracking thật; Olist không có sự kiện, `order_delivered_carrier_date` là mốc bàn giao, không phải pickup thực | Data profile |
| K-6 | Cờ SLA chưa chứng minh khả thi (Finding 8); G-03 chỉ đo được trên dữ liệu giả lập | AR-001, D-038 |

## Dependencies

| # | Phụ thuộc | Chủ sở hữu | Cần trước | BR bị ảnh hưởng | Rủi ro |
|---|---|---|---|---|---|
| DEP-1 | Danh sách carrier có API, CSV hoặc chỉ email, và tần suất cập nhật (OQ-03) | SH-07, SH-04 | T11 và cổng tuần 6 | BR-002, BR-007 | R-01, R-02 |
| DEP-2 | Mức phạt SLA thực trong hợp đồng marketplace (OQ-01) | SH-06 | Cổng tuần 6 | BR-017, BC-001 | Quyết định OPT-C |
| DEP-3 | Phê duyệt căn cứ pháp lý LGPD cho thông báo chủ động (OQ-06) | SH-13 Legal / DPO | Trước khi bật BR-013 | BR-013, BR-014 | R-04 |
| DEP-4 | Đội CS tham gia thiết kế và giai đoạn thử thông báo | SH-05 | Sprint 5 | BR-012, BR-013 | R-06 |
| DEP-5 | Báo giá thật cho OPT-B và OPT-C | Lead BA, SH-06 | Trước cổng tuần 6 | Quyết định giải pháp | Xem T08 |
| DEP-6 | Mốc bắt đầu SLA với đơn boleto (OQ-04) và hiển thị đơn nhiều seller (OQ-05) | SH-02, SH-06, SH-05, SH-08 | T10 | BR-001, BR-006, BR-003 | Định nghĩa KPI |
| DEP-7 | Quyết định thẩm quyền đổi carrier giữa chặng (OQ-08) | SH-02, SH-03 | T10 | BR-008, BR-010 | Quy trình exception |
| DEP-8 | Dữ liệu ticket thật (kênh, thời gian xử lý) để thay giả định (OQ-07) | SH-05 | T14 | BR-012 | Baseline WISMO |

DEP-xx là nhãn cục bộ của bảng này, không phải ID truy vết trong `docs/conventions.md`.

## Success Metrics

Bảng nối BR với KPI. **KPI-xx được định nghĩa ở T14** (`kpi-definitions.md`); cột KPI ghi tên chỉ số. Mục tiêu "đề xuất" chưa được sponsor xác nhận; số baseline lấy từ AR-001 và CHARTER-001.

| BR | KPI (tên) | Baseline | Target | Nguồn baseline | Mục tiêu từ |
|---|---|---|---|---|---|
| BR-001, BR-012 | WISMO ticket / 100 đơn | 5.86 (SIMULATED) | ≤ 4.10 (−30%) | D-009; CHARTER-001 | G-04 |
| BR-012 | Tỷ lệ ticket WISMO trả lời không cần liên hệ carrier | Chưa đo (OQ-07) | ≥ 90% (đề xuất) | Dữ liệu ticket thật chưa có | Đề xuất |
| BR-001 | Thời gian xử lý WISMO trung vị | 36.12 giờ elapsed (SIMULATED) | Giảm ≥ 30% (đề xuất) | `sim_ticket_handling.csv` | Đề xuất |
| BR-002 | Tỷ lệ sự kiện nhập tay | 10.35% (SIMULATED) | Giảm một nửa ở carrier có kênh tự động (đề xuất) | `event_source_mix.csv` | Đề xuất |
| BR-003 | Tỷ lệ đơn quá hạn bàn giao được gắn cờ trong ngày | 0% (chưa có cơ chế) | 100% (đề xuất) | AR-001 Finding 7 | Đề xuất |
| BR-003 | Tỷ lệ trễ của đơn seller bàn giao muộn | 20.82% (thật) | Theo dõi, chưa đặt mục tiêu | `07_seller_handover_vs_late.sql` | Chưa có |
| BR-006, BR-018, BR-020 | Số tháng có tỷ lệ trễ > 8.0% | 3 trên 20 tháng; tệ nhất 18.96% (thật) | 0 tháng | `01_otd_by_month.sql` | G-01 |
| BR-008, BR-018 | Tỷ lệ trễ Northeast | 14.44% (thật) | ≤ 9.4% | `12_late_volume_by_region.sql` | G-02 |
| BR-007 | Recall và precision của cờ SLA | Chưa có cờ; quy tắc pickup tốt nhất 15.55% / 32.82% hoặc 65.79% / 14.32% | Recall ≥ 80% và precision ≥ 40% (rủi ro khả thi) | `11_early_warning_feasibility.sql` | G-03 |
| BR-009 | Tỷ lệ exception phát hiện sau 24 giờ | 32.64% (SIMULATED) | Giảm một nửa (đề xuất) | `detection_lag_summary.csv` | Đề xuất |
| BR-011 | Tỷ lệ giao thành công lần đầu | 97.32% (SIMULATED) | Theo dõi | `sim_last_mile.csv` | Chưa có |
| BR-013 | Tỷ lệ thông báo sai (báo trễ, đơn đúng hạn) | Chưa đo | Giới hạn chốt ở T14 | Giai đoạn thử | Chưa có |
| BR-004 | Thời gian chờ trung vị và p90 theo hub | Không đo được | Có số trong báo cáo hằng tuần; chưa đặt ngưỡng | AR-001, PP-09 | Chưa có |
| BR-010 | Tỷ lệ exception quá hạn xử lý mà chưa leo thang | Chưa đo | 0% (đề xuất); RACI được SH-02, SH-03 duyệt | RACI-001 | Đề xuất |
| BR-014 | Phê duyệt Legal / DPO và tỷ lệ thông báo có nhật ký gửi | Chưa có phê duyệt (OQ-06) | Có phê duyệt trước khi bật; 100% có nhật ký | Charter R-04 | Đề xuất |
| BR-005 | Tỷ lệ đơn có dấu thời gian sai thứ tự | 1.40% (thật) | 100% được gắn cờ | `17_reconcile_misc.sql` | Đề xuất |
| BR-015 | Thời gian lập scorecard hằng tháng; tỷ lệ số liệu có số mẫu | Nhiều ngày (SIMULATED, INT-04) | ≤ 1 ngày; 100% có số mẫu (đề xuất) | Phỏng vấn | Đề xuất |
| BR-016 | Tỷ lệ cảnh báo carrier có phản hồi ghi nhận; số tranh chấp scorecard | Chưa đo | 100% (đề xuất); số tranh chấp theo dõi | Phỏng vấn INT-04 | Đề xuất |
| BR-017 | Chi phí trễ hằng năm (một báo cáo) | R$ 156,286.62 (SIMULATED) | Số được Finance xác nhận | `cost_of_problem.csv` | Đề xuất |
| BR-019 | Khoảng cách p90 thực tế so với ngày hứa theo lane | Northeast 33.11 so với 30.19 ngày (thật) | Theo dõi | `05_promise_buffer.sql` | Chưa có |
| BR-021 | Tỷ lệ lô thất bại lần đầu được khách đổi lịch qua link; WISMO / 100 lô có lần giao thất bại | WISMO 13.17 trên 100 lô có lần giao thất bại, 5.18 trên 100 lô không có (SIMULATED) | Mục tiêu đặt khi kích hoạt R2 | `deliverables/11-change/cr001_evidence.csv` | Đề xuất (CR-001) |

Chỉ số kéo theo (không phải mục tiêu): tỷ lệ review 1 đến 2 sao 13.37% (cửa sổ 2018-01..08), kỳ vọng 12.24% nếu G-01 đạt ở kịch bản base (src: CHARTER-001, `baseline_metrics.csv`).

## Sign-off

**SIMULATED:** người duyệt là hư cấu và chữ ký chỉ minh họa quy trình; không có phê duyệt thật. Trạng thái Baselined của tài liệu chỉ có nghĩa là tập yêu cầu được đóng băng cho các task sau trong repo này.

| Vai trò | Người duyệt (SIMULATED) | SH | Phạm vi phê duyệt | Quyết định | Ngày |
|---|---|---|---|---|---|
| COO (Sponsor) | Ricardo Alves | SH-01 | Toàn bộ BRD, phạm vi, ưu tiên | Approved (SIMULATED) | 2027-02-03 |
| Head of Transportation | Fernanda Costa | SH-02 | BR-006, 008, 010, 018, 019 | Approved (SIMULATED) | 2027-02-03 |
| Hub Operations Manager | Paulo Mendes | SH-03 | BR-009, 010, 011 | Approved (SIMULATED) | 2027-02-03 |
| Carrier Relationship Manager | Juliana Rocha | SH-04 | BR-015, 016 | Approved with condition: scorecard cùng bang (SIMULATED) | 2027-02-03 |
| Customer Service Lead | Camila Souza | SH-05 | BR-001, 012, 013 | Approved (SIMULATED) | 2027-02-03 |
| Finance Controller | Marcos Lima | SH-06 | BR-017, giả định chi phí A-3 | Approved with condition: phạt SLA xác nhận trước cổng tuần 6 (SIMULATED) | 2027-02-03 |
| IT Lead / Solution Architect | André Nogueira | SH-07 | BR-002, 005, 014 | Approved with condition: phạm vi tích hợp theo DEP-1 (SIMULATED) | 2027-02-03 |
| Seller Success Manager | Beatriz Martins | SH-08 | BR-003 | Approved (SIMULATED) | 2027-02-03 |
| Data Analyst | Lucas Pereira | SH-09 | BR-020, BR-005 (định nghĩa KPI) | Approved (SIMULATED) | 2027-02-03 |
| Legal / DPO | (chưa gán tên) | SH-13 | BR-014 | Pending (SIMULATED); BR-013 không được bật khi chưa duyệt | n/a |

## Phụ lục: Phủ pain point (PP-01 đến PP-12)

Mọi PP xuất hiện bên dưới; PP-REG-001 là nơi định nghĩa PP. Cột *Xử lý* ghi **Giải quyết** hoặc **Out of scope** kèm lý do.

| PP | Mức (PP-REG-001) | BR giải quyết | Xử lý | Ghi chú |
|---|---|---|---|---|
| PP-01 | High | BR-009, BR-010, BR-011, BR-007 | Giải quyết | Phát hiện muộn exception; cờ SLA chịu rủi ro khả thi |
| PP-02 | Medium | BR-001, BR-012 | Giải quyết | Dòng thời gian chung và WISMO một nơi |
| PP-03 | High | BR-002, BR-001 | Giải quyết | Chuẩn hóa trạng thái, không thêm nhập liệu |
| PP-04 | Medium | BR-006, BR-008, BR-018 | Giải quyết | Cảnh báo vượt trần tháng, playbook cao điểm |
| PP-05 | High | BR-008, BR-018, BR-019 | Giải quyết một phần | Hành động vận hành và báo cáo thuộc phạm vi; **cam kết năng lực carrier vùng xa và hợp đồng nằm ngoài Phase 1** (quyết định Vận tải và Finance, GAP-13) |
| PP-06 | High | BR-003 | Giải quyết | Cờ bàn giao seller; quan hệ nhân quả chưa chứng minh (D-041) |
| PP-07 | Medium | BR-019 | **Out of scope** (phần thay đổi ngày hứa) | Quyết định kinh doanh của COO và Vận tải (C-05, OQ-02); BRD chỉ cấp báo cáo đầu vào |
| PP-08 | Low | BR-015, BR-016, BR-002 | Giải quyết | Scorecard công bằng theo bang, giai đoạn cảnh báo |
| PP-09 | Medium | BR-004 | Giải quyết (đo lường) | Chặng hub là giả thuyết; chỉ yêu cầu đo, chưa yêu cầu giải pháp |
| PP-10 | Medium | BR-013, BR-014, BR-007 | Giải quyết có điều kiện | Cần căn cứ pháp lý LGPD (OQ-06) |
| PP-11 | Medium | BR-017, BR-016 | Giải quyết một phần | Báo cáo chi phí trễ; phần phạt SLA chờ hợp đồng (OQ-01) |
| PP-12 | Low | BR-005 | Giải quyết | Cờ chất lượng dữ liệu |

**Kiểm tra phủ ngược:** mỗi BR có ít nhất một PP hoặc G ở cột Source; BR-020 phủ PP-04, PP-05 qua định nghĩa KPI dùng chung. Trace đầy đủ BR → FR → TC thuộc T13 (RTM).

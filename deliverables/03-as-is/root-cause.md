---
id: RCA-001
title: Root Cause Analysis (As-Is)
version: 1.4
status: Draft
author: Lead BA
date: 2027-01-20
related: [PP-REG-001, ASIS-001, ELS-001, CHARTER-001]
---

# Root Cause Analysis

> **SIMULATED:** các chuỗi "vì sao" dựa trên phỏng vấn SIMULATED (INT-01..INT-08). Mỗi mắt xích gắn nhãn **[DATA-REAL]** (có dữ liệu public thật chứng minh), **[DATA-SYNTH]** (chỉ có dữ liệu giả lập, là thiết kế chứ không phải bằng chứng vận hành) hoặc **[HYPOTHESIS]** (lời kể chưa có số). Root cause chỉ được coi là đã chứng minh khi mắt xích cuối là [DATA-REAL]; còn lại là giả thuyết cần T07 hoặc dữ liệu thật của Atlas.

## Fishbone

Vấn đề (đầu cá): **đơn giao trễ và không được phát hiện hoặc thông báo kịp** (trễ 7.73% trong giai đoạn 2018-01..08, hai tháng đột biến chiếm 55.3% đơn trễ; src: `deliverables/00-project/cost_outputs/late_by_month.csv`).

| Nhánh 6M | Nguyên nhân | Pain point | Loại bằng chứng |
|---|---|---|---|
| **Method** | Không có quy tắc phát hiện sớm dựa trên tiến độ so với ngày hứa; xử lý exception theo kiểu phản ứng | PP-01, PP-10 | [HYPOTHESIS] (INT-03, INT-05) |
| **Method** | Chính sách thông báo khách và ngưỡng cảnh báo chưa được thống nhất giữa CS và Hub Ops | PP-10 | [HYPOTHESIS] (C-01) |
| **Method** | Ngày hứa đặt theo vùng, chưa hiệu chỉnh theo lane | PP-07, PP-05 | [DATA-REAL] trung vị 23.23 vs 10.22 ngày (src: `delivered_lead_times.csv`) |
| **Machine / System** | Không có dòng thời gian chung của lô; 3 đến 4 công cụ rời rạc | PP-02, PP-03 | [DATA-SYNTH] MANUAL 10.35% sự kiện (src: `signals/event_source_mix.csv`) |
| **Machine / System** | Carrier dùng API, CSV, email, nhập tay: không chuẩn hóa | PP-03, PP-08 | [DATA-SYNTH] C04 50.28% last-mile nhập tay (src: `signals/last_mile_manual_by_carrier.csv`) |
| **Material / Data** | Atlas chưa thu thập sự kiện trung gian (hub, line-haul) theo một mô hình chuẩn nên không đo được lô nằm chờ ở đâu | PP-09, PP-01 | [HYPOTHESIS] (INT-02, INT-05, INT-07) |
| **Material / Data** | Dấu thời gian đầu quy trình không nhất quán (pickup trước approved) | PP-12 | [DATA-REAL] 1.40% đơn (src: `metrics/real_pickup_before_approved.csv`) |
| **Man / People** | Seller bàn giao sau hạn: **triệu chứng** [DATA-REAL] 9.35% mặt hàng giao sau hạn (src: `signals/seller_handover_after_deadline.csv`); **lý do** (seller nhỏ gom hàng theo ngày) | PP-06 | Triệu chứng [DATA-REAL]; lý do [HYPOTHESIS] (INT-08 Q2) |
| **Man / People** | Hub Ops dựa vào danh sách in và đi bộ kiểm tra; CS tra cứu thủ công | PP-01, PP-02 | [HYPOTHESIS] (INT-03, INT-05) |
| **Measurement** | Scorecard carrier thủ công, không so sánh theo vùng; chi phí trễ phân tán trong sổ sách | PP-08, PP-11 | [HYPOTHESIS] (INT-04, INT-06) |
| **Measurement** | Không có KPI chung (một con số hay theo lane) | PP-04, PP-05 | [HYPOTHESIS] (C-04) |
| **Environment** | Vùng xa (Northeast, North) trễ cao và cước cao: **triệu chứng** [DATA-REAL] MA 19.94%, CE 19.12%; cước MA 38.26 so với SP 15.15 R$ trung bình (src: `signals/late_pct_by_state_window.csv`, `deliverables/01-data/profile_outputs/freight_by_customer_state.csv`) | PP-05 | Triệu chứng [DATA-REAL] |
| **Environment** | Vùng xa ít carrier và năng lực không co giãn ở đỉnh | PP-05, PP-04 | [HYPOTHESIS] (INT-02 Q4); Olist không có dữ liệu carrier |
| **Environment** | Đỉnh sản lượng gây nghẽn: **khớp một phần**. 2017-11 là tháng nhiều đơn nhất (7,288 đơn) và trễ 12.40% (spike); 2018-02 và 2018-03 trễ 14.13% và 18.96% nhưng có 6,555 và 7,003 đơn, thấp hơn 2017-11 nên không khớp đỉnh sản lượng (src: `deliverables/00-project/cost_outputs/late_by_month.csv`, `orders_per_month.csv`) | PP-04, PP-09 | [DATA-REAL] cho khớp một phần; cơ chế nghẽn ở hub [HYPOTHESIS] (INT-05) |

**Ghi chú hạn chế dữ liệu (không phải nguyên nhân nghiệp vụ):** bộ Olist chỉ có hai mốc `carrier_date` và `customer_date` cho mỗi đơn, không có sự kiện hub hay line-haul, và không có carrier; vì vậy mọi kết luận về chặng trung gian hay carrier chỉ có thể là giả thuyết (src: `deliverables/01-data/data-profile.md`).

```mermaid
mindmap
  root((Trễ và không được phát hiện kịp))
    Method
      Không có quy tắc phát hiện sớm
      Chưa thống nhất chính sách thông báo
      Ngày hứa chưa hiệu chỉnh theo lane
    Machine và System
      Không có dòng thời gian chung
      Carrier không chuẩn hóa dữ liệu
    Material và Data
      Chưa thu thập sự kiện trung gian
      Dấu thời gian không nhất quán
    Man và People
      Seller bàn giao muộn
      Công việc thủ công
    Measurement
      Scorecard thủ công
      Chưa có KPI chung
    Environment
      Vùng xa và ít carrier
      Đỉnh tải
```

## 5 Whys

Có bốn pain point cùng Severity 6 (High): PP-01, PP-03, PP-05, PP-06. Chọn **PP-01, PP-06, PP-05** vì: PP-01 là rủi ro vận hành lớn nhất (Impact 3, thuộc G-03) nhưng là giả thuyết; PP-06 và PP-05 có triệu chứng thật trên dữ liệu public nên đối chiếu được. PP-03 (dữ liệu carrier rời rạc) **không lập chuỗi riêng** vì chuỗi Why 2 đến Why 4 của PP-01 đi qua cùng nguyên nhân (RC-01, RC-04); PP-03 được phủ bởi hai RC đó.

### 5 Whys cho PP-01: exception phát hiện muộn

| Bước | Câu hỏi | Trả lời | Bằng chứng |
|---|---|---|---|
| Why 1 | Vì sao exception bị phát hiện muộn? | Hub Ops chỉ biết khi carrier hoặc khách báo | [HYPOTHESIS] INT-05 Q2; 32.64% sau 24 giờ [DATA-SYNTH] |
| Why 2 | Vì sao không tự thấy? | Sự kiện đến rời rạc, có sự kiện nhập tay muộn, không có màn hình tổng hợp | [DATA-SYNTH] MANUAL 10.35% |
| Why 3 | Vì sao dữ liệu rời rạc? | Mỗi carrier có định dạng và kênh riêng, Atlas chưa chuẩn hóa | [HYPOTHESIS] INT-04 Q1, INT-07 Q2 |
| Why 4 | Vì sao chưa chuẩn hóa? | Chưa có lớp tích hợp và mô hình sự kiện chuẩn; mỗi bên tự xử lý | [HYPOTHESIS] INT-07 Q1 |
| Why 5 | Vì sao chưa có? | Chưa ai sở hữu "dòng thời gian của lô" như một sản phẩm; trách nhiệm chia giữa Vận tải, Hub Ops và CS | [HYPOTHESIS] RACI-001 (không có hàng sở hữu) |

**Root cause:** RC-01 (không có mô hình sự kiện chuẩn và người sở hữu) và RC-04 (tích hợp carrier không đồng nhất). Chưa chứng minh bằng dữ liệu thật.

### 5 Whys cho PP-06: seller bàn giao muộn

| Bước | Câu hỏi | Trả lời | Bằng chứng |
|---|---|---|---|
| Why 1 | Vì sao đơn có seller giao muộn trễ cao gấp 3.87 lần? | Hàng đến carrier muộn nên mất lợi thế thời gian so với ngày hứa | [DATA-REAL] 20.82% so với 5.38% (src: `signals/late_pct_by_seller_handover.csv`) |
| Why 2 | Vì sao ngày hứa không hấp thụ được độ trễ này? | Ngày hứa tính từ lúc mua, không điều chỉnh theo hành vi seller | [DATA-REAL] ngày hứa trung vị 23.23 ngày nhưng đơn seller muộn vẫn trễ nhiều |
| Why 3 | Vì sao Atlas không can thiệp sớm? | Không có tín hiệu "quá hạn bàn giao mà chưa có sự kiện nhận hàng" | [HYPOTHESIS] INT-08 Q4 |
| Why 4 | Vì sao không có tín hiệu này? | Chưa theo dõi hạn bàn giao của seller như một mốc SLA | [HYPOTHESIS] INT-08 Q1 |
| Why 5 | Vì sao không theo dõi? | First-mile ngoài tầm nhìn: marketplace sở hữu quan hệ seller; Atlas chỉ nhận hàng | [HYPOTHESIS] INT-08 |

**Root cause:** RC-03 (hạn bàn giao của seller không được giám sát). **Lưu ý nhân quả:** INT-08 Q3 phản đối cách đọc "seller là nguyên nhân"; đơn bị giao muộn có thể vốn đã khó (hết hàng, hàng cồng kềnh). T07 cần kiểm soát theo loại hàng và bang (DS-3 trong ELS-001).

### 5 Whys cho PP-05: Northeast và North trễ cao

| Bước | Câu hỏi | Trả lời | Bằng chứng |
|---|---|---|---|
| Why 1 | Vì sao MA, CE, PA trễ 16% đến 20%? | Thời gian giao dài và đuôi phân phối rộng ở vùng xa | [DATA-REAL] src: `signals/late_pct_by_state_window.csv`; MA trung vị 19.19 ngày (src: `deliverables/01-data/profile_outputs/late_by_customer_state.csv`) |
| Why 2 | Vì sao đuôi dài? | Khoảng cách lớn, cước cao, ít lựa chọn carrier | [DATA-REAL] cước trung bình MA 38.26 so với SP 15.15 (src: `freight_by_customer_state.csv`); số carrier [HYPOTHESIS] INT-02 Q4 |
| Why 3 | Vì sao ngày hứa không phản ánh? | Ngày hứa theo vùng có đệm chung, không hiệu chỉnh theo lane | [DATA-REAL] trung vị hứa gấp đôi thực (nhưng xem DS-1: trung vị che đuôi) |
| Why 4 | Vì sao không phát hiện sớm khi lane trễ? | Không có KPI theo lane hằng ngày; báo cáo cuối ngày | [HYPOTHESIS] INT-02 Q6 |
| Why 5 | Vì sao không có KPI theo lane? | Chưa có dữ liệu hợp nhất và chưa thống nhất KPI (C-04) | [HYPOTHESIS] INT-01 Q4, INT-02 Q7 |

**Root cause:** RC-05 (năng lực và theo dõi theo lane yếu) và RC-06 (ngày hứa chưa hiệu chỉnh theo lane). Dữ liệu thật chỉ xác nhận **triệu chứng** (trễ cao ở bang xa), không cho biết carrier nào gây ra vì Olist không có carrier.

## Prioritized Root Causes

Impact và Effort chấm H/M/L (Impact: ảnh hưởng tới G-01..G-04; Effort: công sức giải quyết ở Phase 1). Ưu tiên = Impact cao, Effort thấp trước. "Kiểm chứng bằng dữ liệu" nói rõ T07 làm được gì và trên dữ liệu thật hay giả lập.

| ID | Root cause | Pain point | Impact | Effort | Ưu tiên | Kiểm chứng bằng dữ liệu | Trạng thái bằng chứng |
|---|---|---|---|---|---|---|---|
| RC-01 | Không có mô hình sự kiện chuẩn và một nơi duy nhất cho dòng thời gian của lô; không ai sở hữu | PP-01, PP-02, PP-03 | H | H | 2 | Chỉ kiểm nhất quán trên dữ liệu giả lập (Y-synth); cần dữ liệu thật của Atlas | Giả thuyết |
| RC-02 | Không có quy tắc cờ rủi ro SLA dựa trên tiến độ so với ngày hứa (phát hiện sớm). **Cập nhật T07:** sáu quy tắc đơn giản chỉ dùng thông tin tại pickup không đạt G-03 (precision cao nhất 32.82% ở R2 với recall 15.55%; recall cao nhất 65.79% ở R4 với precision 14.32%; in-sample; src: `deliverables/04-analysis/results/11_early_warning_feasibility.csv`); giả thuyết chưa kiểm được trên Olist là cần tín hiệu trong vận chuyển, tức phụ thuộc RC-01 và RC-04 | PP-01, PP-10, PP-04 | H | H | 2 | Có thể: trên dữ liệu thật tính tỷ lệ đơn trễ có thể cờ ở mốc pickup dựa vào thời gian approved → pickup và bang (T07) | Giả thuyết, kiểm được |
| RC-03 | Hạn bàn giao của seller không được giám sát; không có cảnh báo first-mile | PP-06 | H | L | 1 | Có: 20.82% so với 5.38% (src: `signals/late_pct_by_seller_handover.csv`); T07 kiểm soát theo bang và loại hàng | Triệu chứng và tương quan thật; nguyên nhân chưa chứng minh (mắt xích Why 3 đến 5 là giả thuyết) |
| RC-04 | Tích hợp carrier không đồng nhất (API, CSV, email, nhập tay) | PP-03, PP-08 | H | H | 3 | Chỉ Y-synth (MANUAL 10.35%); cần khảo sát carrier thật (OQ-03) | Giả thuyết |
| RC-05 | Kế hoạch năng lực theo vùng và đỉnh tải yếu; không thấy năng lực carrier vùng xa | PP-04, PP-05, PP-09 | H | H | 3 | Một phần: đỉnh tải khớp ở 2017-11 nhưng không khớp ở 2018-02..03 (xem Fishbone); không có dữ liệu năng lực carrier | Triệu chứng thật một phần; cơ chế chưa chứng minh |
| RC-06 | Ngày hứa chưa hiệu chỉnh theo lane; trung vị chung che đuôi. Hướng hiệu chỉnh đề xuất (giả thuyết): giữ hoặc kéo dài ở vùng đuôi dài như Northeast, chỉ cân nhắc rút ngắn ở vùng nhanh như SP | PP-07, PP-05 | M | L | 2 | Có: phân bố hứa và thực tế theo bang (T07), xử lý DS-1 | Triệu chứng thật (khoảng cách hứa và thực tế); hướng hiệu chỉnh và nguyên nhân chưa chứng minh, COO không đồng ý cách đọc (C-05) |
| RC-07 | Không có định nghĩa KPI và scorecard dùng chung; chi phí trễ không hợp nhất | PP-08, PP-11 | M | M | 2 | Một phần: định nghĩa trễ đã chốt (D-006); scorecard cần dữ liệu carrier | Giả thuyết |
| RC-08 | Chưa có chính sách thông báo khách (ngưỡng, kênh, căn cứ LGPD) và chủ sở hữu | PP-10 | M | M | 2 | Không: là quyết định chính sách (C-01, OQ-06) | Giả thuyết |
| RC-09 | Thiếu kiểm tra chất lượng dấu thời gian tại điểm nhập (pickup trước approved); là vấn đề chất lượng dữ liệu, không phải thiếu KPI | PP-12 | L | L | 3 | Có: 1.40% đơn (src: `metrics/real_pickup_before_approved.csv`); T07 đo theo tháng và bang | Triệu chứng thật; nguyên nhân (nhập tay hay đồng bộ) chưa chứng minh |

**Đọc bảng:** RC-03 có tác động cao với công sức thấp nên là ứng viên ưu tiên số một cho T08 (triệu chứng thật, tương quan chưa nhân quả). RC-02 ban đầu được xếp nhóm 1, nhưng T07 (AQ-10) cho thấy cờ chỉ dùng thông tin tại pickup không đủ, nên Effort tăng lên H, ưu tiên xuống nhóm 2 và phụ thuộc RC-01, RC-04. Cột "Ưu tiên" là hạng nhóm (1 = làm trước, 3 = làm sau) chứ không phải thứ tự xếp hạng; trong nhóm 2 thứ tự đề xuất là RC-06, RC-02, RC-07, RC-08.

## Mapping tới pain point

| RC | Pain point |
|---|---|
| RC-01 | PP-01, PP-02, PP-03 |
| RC-02 | PP-01, PP-04, PP-10 |
| RC-03 | PP-06 |
| RC-04 | PP-03, PP-08 |
| RC-05 | PP-04, PP-05, PP-09 |
| RC-06 | PP-05, PP-07 |
| RC-07 | PP-08, PP-11 |
| RC-08 | PP-10 |
| RC-09 | PP-12 |

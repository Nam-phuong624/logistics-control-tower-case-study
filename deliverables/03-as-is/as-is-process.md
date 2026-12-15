---
id: ASIS-001
title: As-Is Process – Order approved to delivered or exception
version: 1.1
status: Draft
author: Lead BA
date: 2027-01-18
related: [ELS-001, STK-001, DATA-PROFILE-001, SVR-001, CHARTER-001]
---

# As-Is Process

> **SIMULATED:** quy trình hiện tại được dựng từ các phỏng vấn **SIMULATED** (INT-01..INT-08, ELS-001) và từ dữ liệu public thật (Olist). Phần nào là thật, phần nào hư cấu được gắn nhãn trong từng mục. Số liệu sinh bởi `src/analysis/as_is_metrics.py` (output: `deliverables/03-as-is/metrics/*.csv`) hoặc lấy từ T01 (`deliverables/01-data/profile_outputs/*.csv`).

## Process Scope

| | Nội dung |
|---|---|
| **Bắt đầu** | Marketplace chuyển đơn đã được thanh toán duyệt (`order_approved_at`) cho Atlas Fulfillment; ngày hứa (`estimated`) đã được đặt trước đó |
| **Kết thúc** | (a) Giao thành công cho khách, hoặc (b) ngoại lệ được đóng (reattempt, reroute, claim, refund), hoặc (c) hàng hoàn về seller |
| **Trong phạm vi** | Atlas lấy hàng tại seller (first-mile pickup, theo `docs/scenario.md`); xử lý tại hub; line-haul giữa hub; last-mile; xử lý giao thất bại; phát hiện và xử lý exception; trả lời khách hỏi "đơn của tôi ở đâu" (WISMO); báo cáo tuần/tháng cho vận tải |
| **Ngoài phạm vi** | Chọn seller và tồn kho (do marketplace); xử lý thanh toán; chính sách đổi trả chi tiết; định giá cước (Finance); tối ưu tuyến |
| **Người tham gia** | Seller, Carrier, Hub Operations, Transportation Planning, Customer Service, Carrier Relationship, Finance, Customer (xem STK-001) |

**Ai thực hiện first-mile (As-Is):** theo `docs/scenario.md`, Atlas (qua carrier đối tác) đến lấy hàng tại seller; `order_delivered_carrier_date` của Olist tương ứng sự kiện PICKED_UP. Khoảng `approved → pickup` vì vậy gồm hai phần không tách được bằng dữ liệu hiện có: seller đóng gói xong, và Atlas xếp lịch đến lấy. Trong phỏng vấn (INT-08) seller thấy trạng thái muộn hoặc không thấy; tỷ lệ phần nào do seller, phần nào do lịch lấy hàng của Atlas là câu hỏi mở cho SH-03 và SH-08 (xem D-037).

**Ghi chú nguồn:** phần "ai làm gì" là **SIMULATED** (INT-02, INT-03, INT-05). Thời gian trong Olist có hai dấu mốc thật cho mỗi đơn: `approved → carrier pickup` và `pickup → customer`, không có sự kiện trung gian. Các chặng trung gian (hub, line-haul) chỉ tồn tại trong dữ liệu giả lập (SDS-001).

## SIPOC

| Supplier | Input | Process | Output | Customer |
|---|---|---|---|---|
| Marketplace | Đơn đã duyệt, địa chỉ khách, ngày hứa (`estimated`) | 1. Lấy hàng tại seller (first-mile); 2. Xử lý tại hub gốc; 3. Line-haul sang hub đích; 4. Last-mile; 5. Xử lý ngoại lệ; 6. Trả lời WISMO; 7. Báo cáo SLA và scorecard carrier | Hàng đã giao hoặc hoàn về seller; trạng thái đơn | Khách mua hàng; marketplace |
| Seller | Hàng đã đóng gói, thời điểm sẵn sàng bàn giao | (như trên) | Dòng thời gian sự kiện của lô | Hub Operations; Customer Service |
| Carrier (portal, API, CSV, email) | Sự kiện trạng thái, ảnh POD, xác nhận giao, lý do giao thất bại | (như trên) | Ticket đã đóng; claim hoặc refund | Customer Service; Finance |
| Hub Operations | Kết quả quét tại hub, danh sách lô, ghi chú ngoại lệ | (như trên) | Báo cáo tuần/tháng và scorecard carrier | COO và Vận tải; Finance; Carrier Relationship |

## Level 1 Process

Quy ước theo `docs/conventions.md`: `([Start/End])`, `[Task]`, `{Gateway}`, `[(Data store)]`. Điểm có dấu **⚠** là điểm thủ công hoặc hệ thống rời rạc (xem bảng marker bên dưới).

```mermaid
flowchart LR
    S1([Đơn được duyệt]) --> T0["0. Ngày hứa đã đặt, chưa hiệu chỉnh theo lane ⚠ M7"]
    T0 --> T1["1. Atlas lấy hàng tại seller, first-mile pickup ⚠ M6"]
    T1 --> T2["2. Nhận và quét tại hub gốc ⚠ M1"]
    T2 --> G1{"Điểm đến cùng hub?"}
    G1 -- Không --> T3["3. Line-haul sang hub đích ⚠ M2"]
    G1 -- Có --> T4
    T3 --> T4["4. Last-mile giao cho khách ⚠ M3"]
    T4 --> G2{"Giao thành công?"}
    G2 -- Có --> E1([Đã giao])
    G2 -- Không --> T5["5. Xử lý ngoại lệ ⚠ M4"]
    T5 --> G3{"Kết quả"}
    G3 -- Reattempt --> T4
    G3 -- Hoàn về seller --> E2([Hoàn hàng])
    G3 -- Mất hoặc hỏng --> E3([Claim hoặc refund])
    E1 -.-> T7["7. Báo cáo SLA và scorecard carrier ⚠ M8"]
    E3 -.-> T7
    T4 -. khách hỏi đơn ở đâu .-> T6["6. Trả lời WISMO ⚠ M5"]
    T6 -.-> T4
```

### Marker các điểm đau trong quy trình

Marker M1..M5 chỉ là nhãn để đọc sơ đồ; điểm đau được định nghĩa ở `pain-points.md` (PP-xx) và truy ngược tại đây.

| Marker | Bước | Điểm thủ công, chờ hoặc rời rạc | PP liên quan | Nguồn |
|---|---|---|---|---|
| M1 | Hub gốc | Sự kiện nhập tay sau khi quét; không có cảnh báo lô sắp quá hạn | PP-03, PP-01 | INT-05; 10.35% sự kiện là MANUAL (SIMULATED, src: `signals/event_source_mix.csv`) |
| M2 | Line-haul | Lô chờ đủ chuyến (giả thuyết từ phỏng vấn, chưa có số đo vận hành) | PP-09 | INT-05, INT-02; 61.91% lô qua hub khác chỉ là tham số thiết kế (SIMULATED, src: `signals/cross_hub_share.csv`) |
| M3 | Last-mile | Carrier nhỏ cập nhật qua CSV hoặc nhập tay; C04 50.28% sự kiện last-mile nhập tay | PP-03, PP-01 | INT-04, INT-07 (SIMULATED, src: `signals/last_mile_manual_by_carrier.csv`) |
| M4 | Ngoại lệ | Phát hiện nhờ carrier gọi hoặc khách báo, không có hàng đợi ưu tiên | PP-01 | INT-05, INT-06; 32.64% phát hiện sau 24 giờ (SIMULATED, src: `signals/detection_lag_summary.csv`) |
| M5 | WISMO | CS mở 3 đến 4 công cụ rời nhau để trả lời một ticket; chưa có chính sách thông báo chủ động | PP-02, PP-10 | INT-03 (SIMULATED); WISMO 60.64% ticket (src: `signals/ticket_mix.csv`) |
| M6 | First-mile pickup | Seller bàn giao sau hạn mà Atlas không thấy tín hiệu sớm; dấu thời gian pickup/approved không nhất quán | PP-06, PP-12 | 9.35% mặt hàng giao sau hạn (thật, src: `signals/seller_handover_after_deadline.csv`); 1.40% đơn pickup trước approved (src: `metrics/real_pickup_before_approved.csv`) |
| M7 | Đặt ngày hứa (trước chuỗi vật lý) | Ngày hứa chưa hiệu chỉnh theo lane; COO coi là quyết định kinh doanh | PP-07 | F-13, C-05 (ELS-001); src: `delivered_lead_times.csv` |
| M8 | Báo cáo SLA (sau chuỗi vật lý) | Scorecard carrier và tổng hợp chi phí làm thủ công từ email và file | PP-08, PP-11 | INT-04, INT-06 (SIMULATED) |

PP-04 (tháng đột biến) và PP-05 (lane Northeast, North trễ cao) là **mẫu hình trên toàn chuỗi**, không gắn một bước đơn lẻ nên không có marker riêng.

## Level 2 Process

### (a) Last-mile delivery and failed attempt

```mermaid
flowchart TB
    subgraph Carrier["Lane: Carrier"]
        C1["Nhận lô tại hub đích hoặc depot"] --> C2["Xếp tuyến giao trong ngày"]
        C2 --> C3["Giao cho khách"]
        C3 --> C4{"Giao được?"}
        C4 -- Có --> C5["Chụp POD, cập nhật trạng thái: API, CSV hoặc nhập tay ⚠ M3"]
        C4 -- Không --> C6["Ghi lý do: khách vắng, sai địa chỉ ⚠ M3"]
        C6 --> C7{"Đã thất bại 2 lần?"}
        C7 -- Có --> C8["Hoàn về seller RETURNED_TO_SENDER"]
        C8 --> CE([Hoàn hàng, kết thúc])
        C5 --> CD([Đã giao, kết thúc])
    end
    subgraph Systems["Lane: Hệ thống rời rạc"]
        D1[("Portal carrier")]
        D2[("File CSV hằng ngày")]
        D3[("Email hoặc điện thoại")]
        D4[("Hệ thống ticket CS")]
    end
    subgraph HubOps["Lane: Hub Operations"]
        H1["Nhận thông báo từ carrier muộn ⚠ M4"] --> H2{"Cần reattempt hay reroute?"}
        H2 -- Reattempt --> H3["Liên hệ carrier xếp lại lần giao"]
        H2 -- Reroute --> H4["Xin phê duyệt Vận tải để đổi carrier ⚠ chờ duyệt"]
    end
    subgraph Customer["Lane: Khách"]
        K1["Chờ hàng, không thấy trạng thái chi tiết"] --> K2["Gọi hoặc nhắn CS ⚠ M5"]
    end
    C5 --> D1
    C5 --> D2
    C6 --> D3
    D3 --> H1
    D1 -.-> H1
    C6 -.-> K1
    C7 -- Chưa --> H1
    K2 --> D4
    H3 --> C2
    H4 --> C2
```

**Chính sách giao lại và hoàn hàng (giả định):** sơ đồ dùng ngưỡng 2 lần thất bại rồi hoàn về seller vì đó là cấu hình của dữ liệu giả lập (tối đa 2 lần thất bại mỗi lô, src: `metrics/sim_last_mile.csv`); chính sách thật chưa có và cần SH-03 xác nhận (D-037). Chưa có bằng chứng nào cho thấy Atlas thông báo khách sau lần giao thất bại đầu (INT-03, INT-05).

**Điểm chờ đợi (SIMULATED):** trong dữ liệu giả lập có 2,801 sự kiện giao thất bại (src: `metrics/sim_exception_rate.csv`). Thời gian phát hiện sau khi xảy ra trung vị 16.88 giờ không gồm LOST (src: `deliverables/01-data/synthetic_outputs/validation_metrics.csv`, D-028). Trong khoảng này khách chưa nhận được thông báo nào, theo INT-03 và INT-05.

### (b) Exception handling and WISMO inquiry

```mermaid
flowchart TB
    subgraph Customer["Lane: Khách"]
        A1(["Khách muốn biết đơn ở đâu"]) --> A2["Gọi, chat, email hoặc nhắn qua marketplace"]
    end
    subgraph CS["Lane: Customer Service"]
        B1["Mở ticket trong hệ thống ticket"] --> B2["Tra cứu portal carrier ⚠ M5"]
        B2 --> B3["Hỏi nhóm chat hub hoặc gọi carrier ⚠ chờ"]
        B3 --> B4{"Có thông tin chắc chắn?"}
        B4 -- Có --> B5["Trả lời khách và đóng ticket"]
        B5 --> BE([Ticket đóng])
        B4 -- Không --> B6["Chuyển Hub Ops, ticket mở tiếp"]
    end
    subgraph HubOps["Lane: Hub Operations"]
        C1["Kiểm tra khu chờ và danh sách in ⚠ M1"] --> C2{"Tìm thấy lô?"}
        C2 -- Có --> C3["Ưu tiên lên chuyến kế tiếp hoặc liên hệ carrier"]
        C2 -- Không --> C4["Mở điều tra mất hàng ⚠ M4"]
    end
    subgraph Carrier["Lane: Carrier"]
        D1["Trả lời qua điện thoại, email hoặc cập nhật portal"]
    end
    subgraph Finance["Lane: Finance và Carrier Relationship"]
        E1["Tổng hợp bảng tính cuối tháng từ email và file ⚠ M8"] --> E2["Đối chiếu SLA, tranh chấp số liệu với carrier"]
    end
    A2 --> B1
    B5 -.-> A1E(["Khách nhận câu trả lời"])
    B3 --> D1
    B6 --> C1
    C3 --> D1
    C4 --> E1
    D1 --> B3
    C3 --> B5
    C4 --> B5
    E2 --> EE([Scorecard và chế tài, kết thúc])
```

**Điểm thủ công, chờ đợi và handoff trong sơ đồ (b):** (1) CS đổi qua 3 đến 4 công cụ cho một ticket; (2) handoff CS → Hub Ops qua chat, không có SLA nội bộ; (3) bảng tính cuối tháng là nguồn duy nhất cho scorecard carrier, dẫn đến tranh chấp (INT-04); (4) không có một dòng thời gian chung cho lô. Tất cả là **SIMULATED** (lời kể trong phỏng vấn). Chỉ có thể kiểm chứng gián tiếp: thời gian xử lý ticket trong dữ liệu giả lập là trung vị 36.12 giờ cho WISMO (elapsed từ tạo đến đóng, không phải thời gian thao tác; SIMULATED, src: `metrics/sim_ticket_handling.csv`).

## Process Metrics

### A. Lead time từng chặng, dữ liệu public thật (Olist)

| Chặng | n | Trung vị (ngày) | p90 (ngày) | Nguồn |
|---|---|---|---|---|
| Purchase → approved | 96,455 | 0.01 | 1.44 | src: `deliverables/01-data/profile_outputs/delivered_lead_times.csv` |
| Approved → carrier pickup | 95,105 | 1.85 | 6.02 | cùng file |
| Pickup → customer | 96,432 | 7.10 | 18.90 | cùng file |
| Purchase → customer (tổng) | 96,455 | 10.22 | 23.10 | cùng file |
| Purchase → estimated (ngày hứa) | 96,455 | 23.23 | 34.28 | cùng file |

Ý nghĩa cho quy trình: 1.85 trong 10.22 ngày (khoảng 18% trung vị, các chặng không cộng đúng vì trung vị) nằm ở khoảng approved → Atlas pickup: seller đóng gói và Atlas xếp lịch đến lấy. Hai phần này chưa tách được bằng dữ liệu Olist, nên không quy lỗi cho bên nào. Ngày hứa trung vị dài hơn thực tế 13 ngày. Tỷ lệ trễ theo thời điểm seller giao: 20.82% khi giao sau hạn so với 5.38% khi đúng hạn (src: `deliverables/02-stakeholders/signals/late_pct_by_seller_handover.csv`).

Chất lượng thời gian: 1.40% đơn đã giao có carrier pickup trước thời điểm approved (src: `metrics/real_pickup_before_approved.csv`), phản ánh vấn đề dữ liệu thật ở bước đầu quy trình.

### B. Thời gian từng chặng trong dữ liệu giả lập — SIMULATED, đọc thận trọng

| Chặng | n | Trung vị (giờ) | p90 (giờ) |
|---|---|---|---|
| S1 pickup → hub in | 97,717 | 16.56 | 45.87 |
| S2 hub in → hub out | 97,717 | 12.12 | 34.97 |
| S3 hub out → hub đích (chỉ lô cross-hub) | 60,413 | 92.14 | 228.07 |
| S4 hub đích → out for delivery | 60,413 | 56.70 | 146.51 |
| S5 out for delivery → delivered | 97,752 | 20.49 | 62.15 |
| S0 pickup → delivered (tổng) | 97,810 | 170.17 | 452.15 |

(src: `deliverables/03-as-is/metrics/sim_stage_durations.csv`, tạo bởi `src/analysis/as_is_metrics.py`.)

**Cảnh báo diễn giải (quan trọng):** các mốc sự kiện trung gian được nội suy giữa `pickup` thật và `delivered` thật theo tỷ lệ cố định (D-025, SDS-001). Do đó **tỷ lệ thời gian giữa các chặng là do thiết kế**, không phải bằng chứng rằng chặng line-haul là nút thắt thật. Chỉ tổng pickup → delivered bám dữ liệu thật. Điều tra chặng nào chậm thật cần dữ liệu sự kiện thật của Atlas (xem Open Question OQ-03 và OQ-07 trong ELS-001).

### C. Exception và ticket — SIMULATED

| Chỉ số | Giá trị | Nguồn |
|---|---|---|
| Shipment có ít nhất một exception | 6,564 trên 98,993 (6.63%) | `metrics/sim_exception_rate.csv` |
| Tổng exception | 7,381 | cùng file |
| Tỷ lệ có exception, lô trễ so với đúng hạn | 38.15% so với 3.24% | `deliverables/01-data/synthetic_outputs/validation_metrics.csv` |
| Trễ phát hiện trung vị, không gồm LOST | 16.88 giờ | cùng file (D-028) |
| Trễ phát hiện trung vị của LOST | 30.58 giờ | `metrics/sim_exception_handling.csv` |
| Giao thất bại lần đầu (last-mile) | 2,619 / 97,885 lô = 2.68%, tức thành công lần đầu 97.32%; 2,801 sự kiện thất bại; tối đa 2 lần mỗi lô; 182 lô thất bại từ 2 lần; 75 lô hoàn về seller | `metrics/sim_last_mile.csv` |
| WISMO trên 100 đơn | 5.89 (đầu ra generator; baseline G-04 vẫn là 5.86 theo D-009/D-035) | `deliverables/02-stakeholders/signals/tickets_per_100_orders.csv` |
| Kênh ticket | phone 35.7%, email 25.38%, chat 24.63%, marketplace 14.29% | `metrics/sim_ticket_channels.csv` |
| Thời gian xử lý ticket WISMO (elapsed, trung vị / p90) | 36.12 / 64.55 giờ | `metrics/sim_ticket_handling.csv` |

Số ticket WISMO là 5,755 ở `signals/ticket_mix.csv` (mọi ticket) và 5,753 ở `metrics/sim_ticket_handling.csv` (chỉ ticket đã đóng; 2 ticket WISMO chưa đóng).

Hai chỉ số cuối chỉ được sinh để minh họa tác động; chúng chưa được hiệu chỉnh với dữ liệu thật của CS (OQ-07). Chỉ số exception rate lô trễ so với đúng hạn (38.15% so với 3.24%) là hệ quả của thiết kế sinh dữ liệu (liên kết exception với trễ, SDS-001), nên không dùng làm bằng chứng nhân quả ở T07.

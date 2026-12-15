---
id: SRS-001
title: Software Requirements Specification — Control Tower Phase 1
version: 1.2
status: Draft
author: Lead BA
date: 2027-03-19
related: [BRD-001, US-DOC-001, UC-DOC-001, BRL-DOC-001, NFR-DOC-001, ERD-001, DD-001, SM-001, SEQ-001, API-001]
---

# Software Requirements Specification

> **SIMULATED / giả định:** hệ thống, carrier và tham số là hư cấu. Mô hình dữ liệu tham chiếu cấu trúc sự kiện của SDS-001 (lớp giả lập); tham số quy tắc nằm ở BRL và có nguồn ở D-044; các quyết định thiết kế (mô hình trạng thái hai tầng, enum mở rộng, thực thể bổ sung, khớp mã vận đơn, kiểm tra pháp lý hai lần, API bất đồng bộ) ở D-046 đến D-051. Tài liệu này **định nghĩa** FR-001..FR-037; US, BRL, NFR, UC là upstream và không được định nghĩa lại ở đây. Đây là đặc tả cho đội phát triển (Sprint 4 đến 6); BRD mô tả "cái gì", SRS mô tả hành vi hệ thống, và thiết kế kiến trúc chi tiết thuộc kỹ sư.

## Introduction

**Mục đích.** Đặc tả yêu cầu chức năng của hệ thống Control Tower (OPT-C, tự xây MVP gọn) đủ để đội phát triển ước lượng, xây và kiểm thử. Các yêu cầu phục vụ Phase 1b; Phase 1a (OPT-A) là quy trình thủ công đã mô tả ở BRD-001 và không cần SRS.

**Phạm vi.** Trong phạm vi: nhận và chuẩn hóa sự kiện carrier, dòng thời gian của lô, trạng thái SLA, exception, thông báo khách, scorecard carrier, KPI và báo cáo, phân quyền và kiểm toán. Ngoài phạm vi: WMS, tối ưu tuyến, billing, ứng dụng mobile, mô hình học máy (xem Won't ở PRIO-001).

**Định nghĩa.**

| Thuật ngữ | Nghĩa |
|---|---|
| Lô (shipment) | Đơn vị theo dõi: một dòng cho mỗi cặp đơn và seller (SDS-001) |
| Sự kiện (event) | Một thay đổi trạng thái đã chuẩn hóa của lô, ví dụ PICKED_UP, HUB_IN, DELIVERED |
| Trạng thái SLA | ON_TRACK, AT_RISK, LATE theo BRL-002 |
| Exception | Sự cố của lô cần xử lý: giao thất bại, LOST, MISROUTED, DAMAGED, NO_SCAN, ... |
| Trễ | Theo BRL-001 (D-006) |
| Nguồn sự kiện | CARRIER_API, CARRIER_FILE, HUB_SCAN, MANUAL |

**Tài liệu liên quan.** ERD-001 (`erd.md`), DD-001 (`data-dictionary.md`), SM-001 (`state-machine.md`), SEQ-001 (`sequence-diagrams.md`), API-001 (`api/openapi.yaml`).

## System Overview

Hệ thống nằm giữa nguồn đơn của marketplace, carrier đối tác và các nhóm vận hành của Atlas.

```mermaid
flowchart LR
    MP[(Marketplace order feed)] -->|đơn, hạn bàn giao, ngày dự kiến| CT
    CAR1[Carrier có webhook] -->|sự kiện| CT
    CAR2[Carrier chỉ có tệp] -->|CSV định kỳ| CT
    CAR3[Carrier chỉ có email] -->|biểu mẫu nhập tay| CT
    HUB[Hub scan] -->|HUB_IN, HUB_OUT| CT
    subgraph CT[Control Tower]
        ING[Tiếp nhận và chuẩn hóa] --> TL[(Dòng thời gian)]
        TL --> SLA[Tính trạng thái SLA]
        SLA --> EXC[Hàng đợi exception]
        SLA --> NTF[Quyết định thông báo]
        TL --> KPI[KPI và báo cáo]
    end
    NTF -->|tin nhắn| GW[Notification gateway]
    GW --> CUS((Khách hàng))
    CT -->|tra cứu lô, exception| CS[Công cụ CS và vận hành]
    CT -->|bộ dữ liệu KPI| BI[BI]
    EXC -->|phản hồi, yêu cầu xử lý| CAR1
```

**Người dùng chính:** Operator, CS, Hub Ops Manager, Carrier Manager, Head of Transportation, COO (xem), Admin, Legal (nhật ký), đại diện carrier (cổng giới hạn) (UC-DOC-001).

**Giả định hệ thống:** carrier có API gọi webhook hoặc gửi file; nhân viên chỉ nhập tay khi carrier không có kênh số (A-1 ở BRD-001, D-044). Ranh giới thời gian theo America/Sao_Paulo (BRL-012).

## Functional Requirements

Cú pháp: "The system shall…". Mỗi FR ghi **Input → Processing → Output** và truy vết tới US, BRL, UC. Nhóm theo capability của BRD. Mọi story **Must** (18) có ít nhất một FR ở bảng *Coverage* cuối mục.

### Ingestion và chuẩn hóa

| ID | Requirement | Input → Processing → Output | Traces |
|---|---|---|---|
| FR-001 | The system shall create or update a shipment record from each order received from the marketplace order feed, including the promised delivery date and the seller handover deadline. | Input: bản ghi đơn. Processing: tạo lô cho mỗi cặp (đơn, seller), lưu `promised_at`, `handover_deadline`, đặt mốc SLA theo BRL-018. Output: lô ở trạng thái AWAITING_PICKUP. | US-001, US-006; BRL-018, BRL-001; UC-02, UC-08 |
| FR-002 | The system shall accept tracking events pushed by carriers through an authenticated endpoint and acknowledge each event. | Input: sự kiện JSON của carrier. Processing: xác thực, ghi thời điểm nhận, chuyển FR-005 đến FR-007. Output: phản hồi chấp nhận hoặc từ chối kèm mã lỗi. | US-003; NFR-001, NFR-007; UC-07 |
| FR-003 | The system shall retrieve events from carriers without a push channel by scheduled file import or polling and report lines that failed validation. | Input: file CSV hoặc phản hồi polling. Processing: đọc từng dòng, chạy FR-005 đến FR-007. Output: các sự kiện hợp lệ trong dòng thời gian; báo cáo lỗi theo dòng với lý do. | US-003; NFR-001; UC-07 |
| FR-004 | The system shall provide a standard form for staff to enter an event received by email or phone, and shall label it with source MANUAL. | Input: mã vận đơn, mã trạng thái, thời điểm, ghi chú. Processing: kiểm tra trường bắt buộc, chạy FR-005 đến FR-007. Output: sự kiện nhãn MANUAL hoặc lỗi nêu tên trường thiếu. | US-004; UC-07 |
| FR-005 | The system shall map each carrier-specific status code to the standard event type set, and shall place events with an unmapped code in a normalisation queue and notify the Administrator. | Input: mã trạng thái của carrier. Processing: tra bảng ánh xạ theo carrier. Output: event_type chuẩn (PICKED_UP, HUB_IN, HUB_OUT, LINEHAUL_DEPART, ARRIVED_DEST_HUB, OUT_FOR_DELIVERY, DELIVERY_ATTEMPT_FAILED, DELIVERED, RETURNED_TO_SENDER, LOST) hoặc mục trong hàng chờ. | US-005; UC-07 |
| FR-006 | The system shall reject duplicate events and shall flag events whose timestamp precedes an earlier event of the same shipment as data-quality issues, excluding them from KPI computation. | Input: sự kiện đã chuẩn hóa. Processing: so khóa (lô, loại, thời điểm, nguồn); so thứ tự thời gian (BRL-016). Output: bản sao bị bỏ và ghi nhật ký; sự kiện sai thứ tự mang cờ DQ. | US-008, US-031; BRL-016; UC-07 |
| FR-007 | The system shall append each valid event to the shipment timeline, convert timestamps to the America/Sao_Paulo zone for display and comparison, and trigger recalculation of the SLA status. | Input: sự kiện hợp lệ. Processing: ghi thứ tự, đổi múi giờ (BRL-012), gọi FR-010. Output: dòng thời gian cập nhật trong thời hạn NFR-001. | US-001, US-003; BRL-012; NFR-001 |
| FR-037 | The system shall show for each carrier with a digital channel the time of the last event received, and shall display a "data not updated" warning and notify the Administrator when no event was received within 30 minutes during working hours. | Input: thời điểm nhận sự kiện cuối theo carrier. Processing: so với 30 phút (NFR-015). Output: cảnh báo hiển thị và thông báo cho Admin. | US-003; NFR-015; UC-01, UC-07 |

### Dòng thời gian và tra cứu

| ID | Requirement | Input → Processing → Output | Traces |
|---|---|---|---|
| FR-008 | The system shall display for each shipment its current status, its SLA status, its expected delivery date and its events in chronological order with the source of each event. | Input: mã lô. Processing: đọc lô và sự kiện. Output: màn hình dòng thời gian. | US-001, US-020; BRL-002; UC-02 |
| FR-009 | The system shall find a shipment by order id or carrier tracking id (shipment.carrier_tracking_ref, D-049) and return the result within the limit of NFR-002; when an order contains several sellers it shall show each item status and the worst SLA status as the order status. | Input: mã đơn hoặc mã vận đơn của carrier. Processing: tra chỉ mục; gộp theo BRL-017. Output: danh sách lô hoặc thông báo không có lô khớp. | US-002, US-020; BRL-017; NFR-002; UC-02 |

### SLA và cảnh báo

| ID | Requirement | Input → Processing → Output | Traces |
|---|---|---|---|
| FR-010 | The system shall compute the SLA status of every undelivered shipment as ON_TRACK, AT_RISK or LATE after every new event and at least every 15 minutes, using the rule and parameters of BRL-002. | Input: lô, sự kiện cuối, tham số R(vùng, sự kiện). Processing: BRL-002. Output: bản ghi trạng thái SLA với thời điểm và lý do. | US-011; BRL-002; NFR-003; UC-01 |
| FR-011 | The system shall create a NO_SCAN exception when an in-transit shipment has no new event for longer than the threshold of its last event type. | Input: lô đang vận chuyển, thời điểm sự kiện cuối. Processing: so với N theo BRL-003, kiểm tra chạy định kỳ. Output: exception loại NO_SCAN, hoặc không có gì. | US-016; BRL-003; UC-03 |
| FR-012 | The system shall flag every order whose handover deadline has passed without a pickup event and list these orders daily, grouped by seller. | Input: lô AWAITING_PICKUP và hạn bàn giao. Processing: BRL-010, chạy đầu ngày và theo giờ. Output: danh sách cờ seller muộn; cờ được gỡ khi có PICKED_UP. | US-006; BRL-010; UC-08 |
| FR-013 | The system shall recompute daily at 06:00 America/Sao_Paulo the month-to-date late rate of the orders delivered in the current delivery month, compare it with the ceiling of 8.0%, send an alert before 09:00 the same day to the COO and Head of Transportation when it is exceeded with at least 300 delivered orders, and also show the late rate by purchase-month cohort for closed months. | Input: đơn đã giao trong tháng giao. Processing: BRL-001, BRL-011 (hai cohort, xem D-045). Output: chỉ số tháng; cảnh báo một lần mỗi lần vượt; nhãn "mẫu nhỏ" dưới 300 đơn. | US-009, US-010; BRL-001, BRL-011; UC-09 |
| FR-014 | The system shall link each ceiling alert to the approved peak-month playbook and record the action and reason chosen by the decision owner. | Input: cảnh báo, lựa chọn của Head of Transportation. Processing: lưu quyết định. Output: bản ghi quyết định kèm thời điểm. | US-010, US-013; BRL-007; UC-09 |

### Exception

| ID | Requirement | Input → Processing → Output | Traces |
|---|---|---|---|
| FR-015 | The system shall create an exception for every DELIVERY_ATTEMPT_FAILED or LOST event and for other exception types reported by carriers or staff, assign the priority P1, P2 or P3 by BRL-005, and set the due time by BRL-006 and BRL-013. | Input: sự kiện hoặc báo cáo. Processing: BRL-005, BRL-006, BRL-013. Output: exception OPEN với mức ưu tiên và hạn xử lý. | US-014, US-015; BRL-005, BRL-006, BRL-013; UC-03 |
| FR-016 | The system shall list all open exceptions ranked by priority and then by nearest due time, with filters by hub, carrier, region and owner. | Input: bộ lọc. Processing: sắp xếp. Output: danh sách xếp hạng. | US-014; BRL-005; UC-01 |
| FR-017 | The system shall let a user take ownership of an exception and shall record the owner and the time; an exception shall always have an owner or the state "unassigned" visible in the list. | Input: người dùng, exception. Processing: ghi chủ sở hữu. Output: exception có owner. | US-015; UC-03 |
| FR-018 | The system shall escalate an exception to level 1 when its due time is exceeded and to level 2 when twice its due time is exceeded, notify the recipients defined in the escalation matrix, and log each escalation. | Input: exception OPEN, hạn xử lý. Processing: BRL-006. Output: thông báo và nhật ký leo thang. | US-017; BRL-006, BRL-013; UC-03 |
| FR-019 | The system shall let the Hub Operations user propose a carrier change, let the Head of Transportation approve or reject it, and on approval update the carrier of the shipment and record the change as an event. | Input: đề xuất, quyết định kèm lý do. Processing: BRL-007. Output: carrier mới và sự kiện ghi trong dòng thời gian; hoặc lý do từ chối. | US-018; BRL-007; UC-03 |
| FR-020 | The system shall record every delivery attempt of a shipment, shall refuse to schedule a third attempt without an approval, and shall record the final outcome as delivered after reattempt or returned to the seller. | Input: lần giao, quyết định. Processing: BRL-004, BRL-007. Output: danh sách lần giao và kết quả cuối; thông báo cho Seller Success khi hoàn hàng. | US-019; BRL-004, BRL-007; UC-03 |

### Thông báo khách

| ID | Requirement | Input → Processing → Output | Traces |
|---|---|---|---|
| FR-021 | The system shall decide whether a notification of level 1 ("may be delayed") or level 2 ("will be delayed") is due for a shipment according to BRL-008, and shall apply the frequency and time-window limits of BRL-009. | Input: trạng thái SLA, exception, lịch sử thông báo. Processing: BRL-008, BRL-009, BRL-012. Output: quyết định gửi, hoãn đến 08:00 hoặc không gửi. | US-021, US-022; BRL-008, BRL-009; UC-04 |
| FR-022 | The system shall hold a level 1 notification for approval by a Customer Service user during the pilot period and shall record approvals and rejections with the reason. | Input: nội dung dự kiến. Processing: hàng chờ duyệt. Output: gửi hoặc không gửi; lý do từ chối được ghi. | US-021, US-023; BRL-008; UC-04 |
| FR-023 | The system shall block sending of any proactive notification until the legal basis is recorded as approved, shall limit the content to the fields allowed by BRL-019, and shall log every message sent or blocked. | Input: quyết định gửi, trạng thái phê duyệt pháp lý. Processing: BRL-019. Output: thông báo gửi qua gateway hoặc bị chặn; bản ghi nhật ký. | US-024; BRL-019; NFR-008; UC-04 |
| FR-024 | The system shall report, for a chosen period, the number of notifications sent and the share of notified shipments that were later delivered on time. | Input: kỳ báo cáo. Processing: so thông báo với kết quả giao. Output: báo cáo báo sai. | US-023; BRL-008; UC-04 |
| FR-038 | The system shall, after the first failed delivery attempt of a shipment, issue a personal reschedule link with a random token valid for 72 hours, send it only through the notification path of FR-023 (legal gate and allowed fields) and show on the public page only the six fields of the PublicTracking schema (order code, status, number of failed attempts, whether rescheduling is allowed, selectable dates and link expiry) and no name, address or contact. | Input: sự kiện DELIVERY_ATTEMPT_FAILED lần đầu, trạng thái phê duyệt pháp lý. Processing: BRL-021, BRL-019, NFR-016. Output: link gửi qua gateway hoặc bị chặn; trang công khai. | US-034; BRL-019, BRL-021; NFR-016; UC-04 |
| FR-039 | The system shall record a customer reschedule request as the next delivery attempt under BRL-004, show it on the exception for the Operator to confirm with the carrier, refuse it when the shipment already has two failed attempts or the link is expired or used, limit requests per address, and log every use of the link. | Input: token, ngày chọn. Processing: BRL-004, BRL-021, NFR-016. Output: yêu cầu đổi lịch gắn exception hoặc thông báo từ chối; nhật ký. | US-034; BRL-004, BRL-021; NFR-016; UC-04 |

### Carrier

| ID | Requirement | Input → Processing → Output | Traces |
|---|---|---|---|
| FR-025 | The system shall compute carrier delivery performance by destination state and region with the number of shipments for each figure and shall show "insufficient sample" for cells with fewer than 30 shipments. | Input: kỳ, vùng. Processing: BRL-001, BRL-014. Output: scorecard. | US-025; BRL-014; UC-05 |
| FR-026 | The system shall let the Carrier Manager send a warning to a carrier with shipment timelines as evidence, shall let the carrier respond per shipment, and shall record the absence of a response after 5 working days. | Input: carrier, kỳ, danh sách lô. Processing: BRL-015. Output: cảnh báo, phản hồi và trạng thái. | US-026, US-027; BRL-015; UC-05 |
| FR-027 | The system shall record a carrier penalty as applied only after approval by the Finance user. | Input: đề xuất chế tài, quyết định Finance. Processing: BRL-015. Output: trạng thái chế tài. | US-027; BRL-015; UC-05 |

### Báo cáo và KPI

| ID | Requirement | Input → Processing → Output | Traces |
|---|---|---|---|
| FR-028 | The system shall provide a lane report showing, per state, the late rate, the number of late orders and the late rates inside and outside spike months. | Input: kỳ. Processing: BRL-001, BRL-011. Output: báo cáo lane. | US-029; BRL-001, BRL-011; UC-09 |
| FR-029 | The system shall compute every reported KPI from the single late definition of BRL-001 and shall publish a KPI dictionary showing that definition, the time zone and the source. | Input: dữ liệu giao hàng. Processing: BRL-001, BRL-012. Output: KPI và từ điển KPI. | US-031; BRL-001, BRL-012; NFR-014 |
| FR-030 | The system shall report the waiting time at each hub as median and 90th percentile with the number of shipments, and shall show "insufficient sample" below 30 shipments. | Input: sự kiện HUB_IN, HUB_OUT. Processing: thống kê theo tuần. Output: báo cáo hub. | US-007; UC-01 |
| FR-031 | The system shall evaluate the AT_RISK flag against actual outcomes and report recall, precision and the confusion matrix with the data label (real or simulated). | Input: cờ đã ghi và kết quả giao. Processing: so khớp. Output: báo cáo đánh giá cờ. | US-012; BRL-002 |
| FR-032 | The system shall report, per lane, the median promised time, the median and 90th percentile actual time and the gap between the 90th percentile and the promise, and shall not allow changing a promised date. | Input: dữ liệu giao hàng. Processing: BRL-020. Output: báo cáo khoảng đệm. | US-030; BRL-020 |
| FR-033 | The system shall produce a late-delivery cost report by category, labelling each category as measured or assumed, and shall allow Finance to replace an assumed value with a contract value. | Input: dữ liệu chi phí. Processing: tổng hợp. Output: báo cáo chi phí; nhật ký thay đổi giá trị. | US-028 |
| FR-034 | The system shall list weekly all shipments with data-quality flags and the reason for each flag. | Input: cờ DQ. Processing: tổng hợp tuần. Output: báo cáo DQ. | US-008; BRL-016 |

### Quản trị

| ID | Requirement | Input → Processing → Output | Traces |
|---|---|---|---|
| FR-035 | The system shall enforce role-based access, hide customer personal data from roles without the right, restrict carrier users to their own shipments, and record every access to customer personal data. | Input: người dùng, hành động. Processing: ma trận quyền. Output: cho phép hoặc từ chối; nhật ký. | US-033, US-027; NFR-007, NFR-009 |
| FR-036 | The system shall store rule parameters with their value history, shall require approval of the Head of Transportation for changes to flag thresholds or due times, shall validate values against a permitted range, shall simulate the effect on the last 30 days before saving, and shall write an immutable audit record of old and new values. | Input: tham số mới, lý do. Processing: kiểm tra miền, mô phỏng, phê duyệt. Output: tham số có hiệu lực từ thời điểm đã chọn; nhật ký. | US-032, US-033; NFR-009; UC-06 |

### Coverage (story Must)

| US (Must) | FR |
|---|---|
| US-001 | FR-001, FR-007, FR-008 |
| US-002 | FR-009 |
| US-003 | FR-002, FR-003, FR-007, FR-037 |
| US-004 | FR-004 |
| US-005 | FR-005 |
| US-006 | FR-001, FR-012 |
| US-009 | FR-013 |
| US-010 | FR-013, FR-014 |
| US-014 | FR-015, FR-016 |
| US-015 | FR-015, FR-017 |
| US-016 | FR-011 |
| US-017 | FR-018 |
| US-018 | FR-019 |
| US-020 | FR-008, FR-009 |
| US-024 | FR-023 |
| US-029 | FR-028 |
| US-031 | FR-029, FR-006 (phần loại khỏi KPI) |
| US-033 | FR-035, FR-036 |

Story Should và Could cũng được phủ: US-007 (FR-030), US-008 (FR-006, FR-034), US-011 (FR-010), US-012 (FR-031), US-013 (FR-014), US-019 (FR-020), US-021 và US-022 (FR-021), US-023 (FR-022, FR-024), US-025 (FR-025), US-026 và US-027 (FR-026, FR-027), US-028 (FR-033), US-030 (FR-032), US-032 (FR-036), US-034 (FR-038, FR-039), thêm theo CR-001 và hoãn sang R2.

## Data Requirements

- **Mô hình dữ liệu logic:** ERD-001 (`erd.md`) và từ điển dữ liệu DD-001 (`data-dictionary.md`); tham chiếu cấu trúc sự kiện SDS-001 để khớp event_type và exception_type.
- **Nguồn dữ liệu:** (1) marketplace order feed (đơn, ngày dự kiến, hạn bàn giao); (2) sự kiện carrier (webhook, tệp, nhập tay); (3) hub scan; (4) danh mục carrier và bảng ánh xạ mã; (5) tham số quy tắc.
- **Chất lượng dữ liệu:** kiểm tra thứ tự thời gian, trùng lặp, ánh xạ mã (FR-005, FR-006, BRL-016); bản ghi DQ bị loại khỏi KPI; mục tiêu KPI khớp tính lại độc lập 100% (NFR-014).
- **Lưu trữ:** dữ liệu liên hệ cá nhân được ẩn danh 12 tháng sau ngày giao; sự kiện và KPI lưu 36 tháng; nhật ký kiểm toán 5 năm (NFR-009, NFR-010; giả định D-044).
- **Múi giờ:** lưu UTC, so sánh và hiển thị America/Sao_Paulo (BRL-012).
- **Ghi chú về dữ liệu giả lập:** lớp sự kiện trong repo là SIMULATED và khoảng cách giữa sự kiện được nội suy (D-025); không dùng làm bằng chứng vận hành.

## Interface Requirements

| ID | Giao diện | Hướng | Yêu cầu | Tham chiếu |
|---|---|---|---|---|
| IF-1 | Carrier webhook | Carrier → hệ thống | **Định dạng tối thiểu:** JSON gồm `trackingRef` (mã vận đơn của carrier, khớp `shipment.carrier_tracking_ref`, D-049), `carrierCode` (mã trạng thái gốc của carrier), `eventAt` (ISO 8601 có múi giờ), tùy chọn `location`; header `Idempotency-Key` bắt buộc. **Xác thực:** khóa API gắn với một carrier, carrier chỉ gửi cho lô của mình. **Phản hồi:** 202 khi nhận (kèm `flag` hoặc `queued`), 200 với `duplicate = true` khi sự kiện đã có, 400 khi sai định dạng, 401 và 403 khi xác thực lỗi, 409 khi cùng Idempotency-Key nhưng nội dung khác, 429 khi vượt 600 yêu cầu mỗi phút mỗi khóa. **Thứ tự và đến muộn:** sự kiện đến sai thứ tự hoặc muộn vẫn được ghi, gắn cờ DQ_TIMESTAMP_ORDER và loại khỏi KPI (BRL-016). **Retry:** carrier gửi lại với cùng Idempotency-Key, an toàn vì trùng trả 200. Sự kiện cho lô chưa có trong hệ thống vào `event_queue` (UNMATCHED_SHIPMENT) và được khớp lại mỗi giờ trong 48 giờ. **Kiểm thử:** gửi cùng một sự kiện hai lần chỉ tạo một bản ghi; gửi sự kiện cho mã vận đơn lạ trả 202 với queued = true; gửi 601 yêu cầu trong một phút nhận 429 ở yêu cầu cuối | API-001; FR-002, FR-005, FR-006; D-049, D-051 |
| IF-2 | Polling và tệp dự phòng | Hệ thống ← carrier | **Tần suất:** import CSV hoặc polling mỗi 5 phút (giả định SIMULATED, D-051), để cộng thời gian xử lý vẫn đạt NFR-001 mức ≤ 15 phút ở p95. **Tệp:** UTF-8, một dòng một sự kiện, cùng trường tối thiểu như IF-1; dòng lỗi (thiếu trường, thời gian sai, mã lạ) không làm hỏng cả tệp mà được liệt kê trong báo cáo lỗi theo dòng kèm lý do. **Retry:** nếu carrier không phản hồi, thử lại ở chu kỳ sau; sau 3 chu kỳ liên tiếp lỗi thì báo Admin. **Kiểm thử:** tệp 100 dòng có 3 dòng lỗi tạo 97 sự kiện và báo cáo 3 dòng lỗi | FR-003; NFR-001; D-051 |
| IF-3 | Order feed | Marketplace → hệ thống | Mỗi bản ghi đơn có mã đơn, ngày dự kiến giao, hạn bàn giao, khóa seller, bang và mã vùng khách, `carrier_tracking_ref` khi carrier đã nhận hàng; tần suất tối thiểu mỗi 15 phút; bản ghi thiếu ngày dự kiến bị từ chối kèm lý do. Dữ liệu cá nhân của khách chỉ gửi khi vai trò cần (NFR-007) | FR-001 |
| IF-4 | Notification gateway | Hệ thống → khách | Gateway nhận nội dung đã duyệt (chỉ tên gọi, mã đơn, trạng thái, ngày dự kiến mới), trả trạng thái gửi (đã gửi, lỗi). Gửi trong 08:00 đến 21:00, ngoài khung thì hoãn đến 08:00; gửi lỗi thì thử lại tối đa 2 lần cách 30 phút (giả định SIMULATED, D-051) rồi ghi nhật ký gửi lỗi và báo CS xử lý tay (không thêm trạng thái mới vào SM-001). Chỉ gửi khi căn cứ pháp lý còn hiệu lực ở lúc gửi (D-050, BRL-019) | FR-021, FR-023 |
| IF-5 | CS và vận hành | Người dùng ↔ hệ thống | Giao diện web; REST API cho tra cứu lô, sự kiện, exception, scorecard. **Ngoài hệ thống:** yêu cầu xử lý exception gửi tới carrier (điện thoại, email) do Operator thực hiện, hệ thống chỉ ghi lại hành động CONTACT_CARRIER và ghi chú, không gửi yêu cầu cho carrier trong Phase 1 | API-001 |
| IF-6 | BI export | Hệ thống → BI | Bộ dữ liệu KPI theo ngày | FR-029 |
| IF-7 | Trang đổi lịch công khai (R2, CR-001) | Khách → hệ thống | Trang web không đăng nhập, truy cập bằng token trong URL; chỉ hiển thị sáu trường của PublicTracking (mã đơn, trạng thái, số lần giao thất bại, cờ được phép đổi lịch, các ngày được chọn, hạn của link); mô tả API ở `openapi.yaml` v1.2.0 (`/public/tracking/{token}`) | FR-038, FR-039, NFR-016 |

Các ID IF-n là nhãn cục bộ của tài liệu này (D-044), không phải ID truy vết trong `docs/conventions.md`.

## Non-Functional Requirements

Không định nghĩa lại; tham chiếu NFR-DOC-001 (`nfr.md`):

| Nhóm | NFR | Gắn với FR |
|---|---|---|
| Performance | NFR-001, NFR-002, NFR-003, NFR-004 | FR-002, FR-003, FR-007, FR-009, FR-010, FR-021 |
| Availability | NFR-005, NFR-006 | Toàn hệ thống |
| Security | NFR-007, NFR-008, NFR-016 | FR-023, FR-035, FR-038, FR-039 |
| Audit | NFR-009 | FR-018, FR-023, FR-035, FR-036 |
| Data Retention | NFR-010 | Dữ liệu cá nhân của khách |
| Scalability | NFR-011 | FR-002, FR-003, FR-010; giới hạn 600 yêu cầu mỗi phút mỗi khóa của IF-1 nằm trên mức đỉnh 7,788 sự kiện mỗi ngày của NFR-011 |
| Usability | NFR-012, NFR-013 | FR-008, FR-016 |
| Data Quality | NFR-014 | FR-006, FR-029 |
| Data Freshness | NFR-015 | FR-037 |

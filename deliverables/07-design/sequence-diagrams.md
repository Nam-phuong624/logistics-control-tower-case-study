---
id: SEQ-001
title: Sequence Diagrams
version: 1.1
status: Draft
author: Lead BA
date: 2027-02-15
related: [SRS-001, API-001, SM-001, UC-DOC-001, BRL-DOC-001]
---

# Sequence Diagrams

> **SIMULATED / giả định:** thành phần và carrier là hư cấu; tham số theo BRL (D-044). Mỗi sơ đồ ghi FR, BRL và endpoint trong `api/openapi.yaml` mà nó dùng.

## (a) Ingest carrier event, update timeline, recompute SLA

Phủ UC-07, FR-002, FR-005, FR-006, FR-007, FR-010; endpoint `POST /carrier-events`, `GET /shipments/{shipmentId}/events`.

Khớp lô: carrier gửi `trackingRef` (mã vận đơn của carrier). Hệ thống tìm lô theo cặp (carrier của khóa API, `shipment.carrier_tracking_ref`) (D-049). Không có mã đơn của khách trong payload.

```mermaid
sequenceDiagram
    autonumber
    participant CAR as Carrier C03
    participant API as Event API
    participant MAP as Status Mapper
    participant TL as Timeline Store
    participant SLA as SLA Engine
    participant Q as event_queue
    CAR->>API: POST /carrier-events (trackingRef, carrierCode, eventAt) + Idempotency-Key
    API->>API: Xác thực khóa API, rate limit 600 yêu cầu mỗi phút (429 nếu vượt)
    API->>TL: Tìm lô theo (carrier, trackingRef) = carrier_tracking_ref
    alt Không tìm thấy lô
        API->>Q: Ghi hàng chờ UNMATCHED_SHIPMENT, thử lại mỗi giờ trong 48 giờ (D-049)
        API-->>CAR: 202 Accepted (queued = true, queueReason = UNMATCHED_SHIPMENT)
    else Tìm thấy lô
        API->>MAP: Chuẩn hóa mã trạng thái của carrier (FR-005)
        alt Mã chưa có ánh xạ
            MAP->>Q: Ghi hàng chờ UNMAPPED_CODE, báo Admin
            API-->>CAR: 202 Accepted (queued = true, queueReason = UNMAPPED_CODE)
        else Mã đã có ánh xạ
            MAP-->>API: event_type chuẩn, ví dụ HUB_IN
            API->>TL: Ghi sự kiện, kiểm tra trùng và thứ tự (FR-006, BRL-016)
            alt Sự kiện trùng, hoặc cùng Idempotency-Key và cùng nội dung
                TL-->>API: Đã có, không ghi thêm
                API-->>CAR: 200 OK (duplicate = true), người dùng thấy MSG-15 ở nhật ký
            else Cùng Idempotency-Key nhưng nội dung khác
                API-->>CAR: 409 Conflict
            else Sự kiện mới
                alt Đúng thứ tự
                    TL-->>API: Đã ghi, sequence_no = 3
                else Sai thứ tự hoặc đến muộn
                    TL-->>API: Đã ghi kèm cờ DQ_TIMESTAMP_ORDER, loại khỏi KPI
                end
                TL->>SLA: Yêu cầu tính lại trạng thái SLA (FR-010)
                SLA->>SLA: Tính theo BRL-002 và R(vùng, sự kiện)
                SLA->>TL: Ghi sla_status_snapshot (trạng thái và lý do)
                API-->>CAR: 202 Accepted (eventId, flag)
            end
        end
    end
```

Exception không được tạo ở luồng này: dịch vụ exception tự quét snapshot SLA và dữ liệu sự kiện theo chu kỳ (UC-02, FR-015), nên không có mũi tên SLA gọi sang exception. Hàng chờ `event_queue` giữ sự kiện chưa khớp tối đa 48 giờ, sau đó chuyển trạng thái EXPIRED và báo Admin.

Thời hạn: sự kiện hiển thị trong dòng thời gian trong ≤ 5 phút ở p95 (NFR-001); trạng thái SLA tính lại trong ≤ 15 phút ở p95 (NFR-003).

## (b) AT_RISK detected, alert raised, customer notified

Phủ UC-04, FR-010, FR-021, FR-022, FR-023; endpoint `GET /shipments/{shipmentId}`, `GET /notifications`, `PATCH /notifications/{notificationId}`. Vòng đời trạng thái theo SM-001 (Notification lifecycle). Căn cứ pháp lý được kiểm tra hai lần: lúc tạo thông báo và lúc gửi (D-050).

```mermaid
sequenceDiagram
    autonumber
    participant SLA as SLA Engine
    participant NTF as Notification Service
    participant LEG as Legal Gate
    participant OPS as Operator và Dashboard
    participant CSU as CS Agent
    participant GW as Notification Gateway
    participant CUS as Customer
    SLA->>OPS: Cảnh báo nội bộ: lô S0001234 chuyển AT_RISK (hiện ở danh sách AT_RISK, FR-011)
    SLA->>NTF: Lô S0001234 đã AT_RISK hơn 24 giờ (BRL-008)
    NTF->>NTF: Kiểm tra giới hạn BRL-009: tối đa 1 thông báo mỗi mức, 2 mỗi lô
    alt Vượt giới hạn tần suất
        NTF-->>SLA: Không tạo thông báo, ghi nhật ký
    else Trong giới hạn
        NTF->>LEG: Kiểm tra lần 1: căn cứ pháp lý đã duyệt chưa (BRL-019)
        alt Chưa duyệt
            LEG-->>NTF: Không
            NTF->>NTF: Tạo thông báo ở trạng thái BLOCKED, ghi nhật ký
        else Đã duyệt
            LEG-->>NTF: Có
            NTF->>CSU: Thông báo ở trạng thái PENDING_APPROVAL (mức 1, giai đoạn thử, FR-022)
            alt CS từ chối
                CSU->>NTF: PATCH /notifications/{id} (action = REJECT, reason)
                NTF->>NTF: Trạng thái REJECTED, ghi lý do
            else CS duyệt
                CSU->>NTF: PATCH /notifications/{id} (action = APPROVE)
                NTF->>NTF: Trạng thái SCHEDULED
                NTF->>NTF: Đến giờ gửi: nếu ngoài 08:00 đến 21:00 thì hoãn đến 08:00 sáng hôm sau
                NTF->>LEG: Kiểm tra lần 2 trước khi gửi
                alt Căn cứ pháp lý bị thu hồi
                    LEG-->>NTF: Không
                    NTF->>NTF: Trạng thái BLOCKED
                else Còn hiệu lực
                    NTF->>GW: Gửi nội dung chỉ gồm tên gọi, mã đơn, trạng thái, ngày dự kiến mới
                    GW->>CUS: Thông báo mức 1
                    GW-->>NTF: Đã gửi (sent_at), trạng thái SENT
                    NTF->>NTF: Ghi nhật ký gửi (FR-023)
                end
            end
        end
    end
```

Nếu lô được giao trước thời điểm gửi, thông báo chuyển CANCELLED (SM-001). Thông báo ở trạng thái BLOCKED không gửi cho khách, chỉ ghi nhật ký.

## (c) Operator handles an exception with the carrier until closure

Phủ UC-03, FR-015 đến FR-020; endpoint `GET /exceptions`, `PATCH /exceptions/{exceptionId}`, `GET /shipments/{shipmentId}/events`. Ba kịch bản dưới đây không loại trừ nhau: một exception có thể đi qua c1, rồi c2 khi quá hạn, rồi c3 khi cần đổi carrier. Chuyển trạng thái theo SM-001 (Exception lifecycle).

### (c1) Giao lại thành công đến khi đóng exception

```mermaid
sequenceDiagram
    autonumber
    participant OP as Operator Gabriel
    participant EXC as Exception Service
    participant TL as Timeline Store
    participant CAR as Carrier
    EXC->>EXC: Tạo exception OPEN, mức ưu tiên và hạn (FR-015, BRL-005, BRL-006)
    OP->>EXC: GET /exceptions?status=OPEN (xếp theo ưu tiên, có phân trang)
    EXC-->>OP: Danh sách exception mở
    OP->>EXC: PATCH /exceptions/{id} (action = ASSIGN)
    EXC-->>OP: Trạng thái ASSIGNED
    OP->>TL: GET /shipments/{id}/events
    TL-->>OP: Dòng thời gian của lô
    OP->>CAR: Liên hệ ngoài hệ thống (điện thoại hoặc email) để xếp lại lần giao
    CAR-->>OP: Hẹn giao lần 2
    OP->>EXC: PATCH /exceptions/{id} (action = SCHEDULE_REATTEMPT)
    EXC->>EXC: Kiểm tra số lần thất bại dưới 2 (BRL-004)
    EXC-->>OP: Trạng thái IN_PROGRESS
    CAR->>TL: Sự kiện DELIVERED
    TL->>EXC: Báo lô đã giao
    OP->>EXC: PATCH /exceptions/{id} (action = RESOLVE, resolution = REATTEMPT)
    EXC-->>OP: Trạng thái RESOLVED
    OP->>EXC: PATCH /exceptions/{id} (action = CLOSE)
    EXC-->>OP: Trạng thái CLOSED
```

### (c2) Quá hạn xử lý, leo thang và quyết định hoàn hàng

```mermaid
sequenceDiagram
    autonumber
    participant EXC as Exception Service
    participant HM as Hub Ops Manager
    participant OP as Operator Gabriel
    EXC->>EXC: Quá hạn 1 lần so với hạn của mức ưu tiên (BRL-006)
    EXC->>HM: Leo thang cấp 1
    alt Lần giao thứ 2 cũng thất bại
        HM->>EXC: PATCH /exceptions/{id} (action = DECIDE_RETURN, reason)
        EXC->>EXC: Ghi quyết định hoàn hàng (BRL-007)
        OP->>EXC: PATCH /exceptions/{id} (action = RESOLVE, resolution = RETURN)
        OP->>EXC: PATCH /exceptions/{id} (action = CLOSE)
    else Chưa quyết định sau 2 lần hạn
        EXC->>HM: Leo thang cấp 2 tới Head of Transportation (BRL-006)
    end
```

### (c3) Đề xuất và phê duyệt đổi carrier

```mermaid
sequenceDiagram
    autonumber
    participant OP as Operator Gabriel
    participant EXC as Exception Service
    participant TR as Head of Transportation
    participant TL as Timeline Store
    OP->>EXC: PATCH /exceptions/{id} (action = PROPOSE_REROUTE, proposedCarrierId)
    EXC->>TR: Yêu cầu phê duyệt kèm carrier đề xuất
    alt Phê duyệt
        TR->>EXC: PATCH /exceptions/{id} (action = APPROVE_REROUTE)
        EXC->>TL: Ghi sự kiện nội bộ CARRIER_CHANGED (D-047)
    else Từ chối
        TR->>EXC: PATCH /exceptions/{id} (action = REJECT_REROUTE, reason)
        EXC-->>OP: Trở về IN_PROGRESS
    end
```

## (d) Month-to-date ceiling alert and playbook decision

Phủ UC-09, FR-013, FR-014; endpoint `GET /kpi/late-rate`, `GET /kpi/lanes`.

```mermaid
sequenceDiagram
    autonumber
    participant JOB as KPI Job
    participant KPI as KPI Service
    participant NTF as Alert Service
    participant COO as COO
    participant TR as Head of Transportation
    JOB->>KPI: Tính tỷ lệ trễ tích lũy của tháng (BRL-001, BRL-011)
    KPI->>KPI: So sánh với trần 8.0% và kiểm tra mẫu từ 300 đơn trở lên
    alt Vượt trần và đủ mẫu
        KPI->>NTF: Phát cảnh báo vượt trần
        NTF->>COO: Cảnh báo kèm tỷ lệ và số đơn (GET /ceiling-alerts)
        NTF->>TR: Cảnh báo kèm liên kết playbook
        TR->>KPI: GET /kpi/lanes (tách spike và ngoài spike)
        KPI-->>TR: Tỷ lệ, số đơn theo bang
        TR->>KPI: POST /ceiling-alerts/{id}/decision (action, reason) (FR-014)
    else Mẫu dưới 300 đơn
        KPI-->>JOB: Hiển thị nhãn mẫu nhỏ, không cảnh báo
    end
```

## Phủ API

| Sơ đồ | Endpoint dùng |
|---|---|
| (a) Ingest | `POST /carrier-events`, `GET /shipments/{shipmentId}/events` |
| (b) AT_RISK và thông báo | `GET /shipments/{shipmentId}`, `GET /notifications`, `PATCH /notifications/{notificationId}` |
| (c1) đến (c3) Exception | `GET /exceptions`, `PATCH /exceptions/{exceptionId}`, `GET /shipments/{shipmentId}/events` |
| (d) Trần tháng | `GET /kpi/late-rate`, `GET /kpi/lanes`, `GET /ceiling-alerts`, `POST /ceiling-alerts/{alertId}/decision` |

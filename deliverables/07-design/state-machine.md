---
id: SM-001
title: State Machines (Shipment, SLA status, Exception, Notification)
version: 1.1
status: Draft
author: Lead BA
date: 2027-02-15
related: [SRS-001, ERD-001, DD-001, SDS-001, BRL-DOC-001]
---

# State Machines

> **SIMULATED / giả định:** các trạng thái và sự kiện của lô khớp `event_type` của SDS-001 (lớp giả lập). Các chuyển trạng thái của lô được **kiểm tra bằng dữ liệu**: `src/design/check_state_machine.py` đối chiếu mọi cặp (sự kiện trước, sự kiện sau) quan sát được trong lớp giả lập với bảng chuyển bên dưới, kết quả ở `deliverables/07-design/state_transitions_observed.csv`. Guard và tham số lấy từ BRL (D-044); quyết định thiết kế ở D-046..D-051. Trạng thái SLA (ON_TRACK, AT_RISK, LATE) là thuộc tính tính riêng (BRL-002), không phải trạng thái vòng đời.

## Shipment status

**Hai mức trạng thái (D-046).** Cột `shipment.status` lưu 5 giá trị thô: AWAITING_PICKUP, IN_TRANSIT, DELIVERED, RETURNED, LOST. Bên trong IN_TRANSIT, hệ thống suy ra **chặng** từ sự kiện cuối (`PICKED_UP`, `AT_HUB`, `HUB_DEPARTED`, `IN_LINEHAUL`, `AT_DEST_HUB`, `OUT_FOR_DELIVERY`, `DELIVERY_FAILED`) để hiển thị và để chọn ngưỡng NO_SCAN theo giai đoạn (BRL-003). Sơ đồ bên dưới mô tả mức chặng.

```mermaid
stateDiagram-v2
    [*] --> AWAITING_PICKUP: đơn được tạo (FR-001)
    AWAITING_PICKUP --> PICKED_UP: PICKED_UP
    PICKED_UP --> AT_HUB: HUB_IN
    PICKED_UP --> OUT_FOR_DELIVERY: OUT_FOR_DELIVERY, chuỗi rút gọn
    PICKED_UP --> DELIVERED: DELIVERED, chuỗi rút gọn
    AT_HUB --> HUB_DEPARTED: HUB_OUT
    AT_HUB --> RETURNED: RETURNED_TO_SENDER
    HUB_DEPARTED --> IN_LINEHAUL: LINEHAUL_DEPART
    HUB_DEPARTED --> OUT_FOR_DELIVERY: OUT_FOR_DELIVERY, cùng hub
    IN_LINEHAUL --> AT_DEST_HUB: ARRIVED_DEST_HUB
    AT_DEST_HUB --> OUT_FOR_DELIVERY: OUT_FOR_DELIVERY
    OUT_FOR_DELIVERY --> DELIVERED: DELIVERED
    OUT_FOR_DELIVERY --> DELIVERY_FAILED: DELIVERY_ATTEMPT_FAILED
    DELIVERY_FAILED --> OUT_FOR_DELIVERY: OUT_FOR_DELIVERY, dưới 2 lần thất bại hoặc có phê duyệt
    DELIVERY_FAILED --> RETURNED: RETURNED_TO_SENDER
    AWAITING_PICKUP --> LOST: LOST
    PICKED_UP --> LOST: LOST
    AT_HUB --> LOST: LOST
    HUB_DEPARTED --> LOST: LOST
    IN_LINEHAUL --> LOST: LOST
    AT_DEST_HUB --> LOST: LOST
    OUT_FOR_DELIVERY --> LOST: LOST
    DELIVERY_FAILED --> LOST: LOST
    DELIVERED --> [*]
    RETURNED --> [*]
    LOST --> [*]
```

### Bảng chuyển trạng thái (lô)

Cột **Quan sát** là số cặp (sự kiện trước, sự kiện sau) trong lớp giả lập SDS-001 (SIMULATED, src: `state_transitions_observed.csv`); "n/a" nghĩa là chuyển hợp lệ theo vận hành nhưng không xuất hiện trong dữ liệu giả lập.

| From | Event | Guard | To | Quan sát |
|---|---|---|---|---|
| (none) | order received | Có `promised_at`; mốc SLA theo BRL-018 | AWAITING_PICKUP | n/a |
| AWAITING_PICKUP | PICKED_UP | Sự kiện hợp lệ, không sai thứ tự (BRL-016) | PICKED_UP | 98,993 |
| PICKED_UP | HUB_IN | `hub_id` có giá trị | AT_HUB | 98,900 |
| PICKED_UP | OUT_FOR_DELIVERY | Chuỗi rút gọn, không qua hub | OUT_FOR_DELIVERY | 35 |
| PICKED_UP | DELIVERED | Chuỗi rút gọn | DELIVERED | 58 |
| AT_HUB | HUB_OUT | `hub_id` có giá trị | HUB_DEPARTED | 98,825 |
| AT_HUB | RETURNED_TO_SENDER | Hoàn hàng từ hub gốc | RETURNED | 75 |
| HUB_DEPARTED | LINEHAUL_DEPART | `dest_hub_id` khác hub gốc | IN_LINEHAUL | 61,204 |
| HUB_DEPARTED | OUT_FOR_DELIVERY | `dest_hub_id` bằng hub gốc | OUT_FOR_DELIVERY | 37,304 |
| IN_LINEHAUL | ARRIVED_DEST_HUB | Có `hub_id` đích | AT_DEST_HUB | 60,414 |
| AT_DEST_HUB | OUT_FOR_DELIVERY | Carrier last-mile đã gán | OUT_FOR_DELIVERY | 60,414 |
| OUT_FOR_DELIVERY | DELIVERED | Không | DELIVERED | 97,752 |
| OUT_FOR_DELIVERY | DELIVERY_ATTEMPT_FAILED | Ghi lần giao (BRL-004) | DELIVERY_FAILED | 2,801 |
| DELIVERY_FAILED | OUT_FOR_DELIVERY | Số lần thất bại dưới 2, hoặc có phê duyệt cho lần thứ 3 | OUT_FOR_DELIVERY | 2,801 |
| DELIVERY_FAILED | RETURNED_TO_SENDER | Số lần thất bại bằng 2 và Hub Ops quyết định hoàn hàng (BRL-007) | RETURNED | n/a |
| mọi trạng thái chưa kết thúc | LOST | Carrier xác nhận hoặc exception LOST được phê duyệt | LOST | 1,107 (từ HUB_OUT 317, LINEHAUL_DEPART 790) |
| mọi trạng thái chưa kết thúc | CARRIER_CHANGED | Sự kiện nội bộ sau khi Head of Transportation duyệt reroute (BRL-007); không đổi trạng thái | (giữ nguyên) | n/a |

**Kiểm tra khớp T03:** mười `event_type` của SDS-001 đều xuất hiện ở cột *Event* của bảng này (PICKED_UP, HUB_IN, HUB_OUT, LINEHAUL_DEPART, ARRIVED_DEST_HUB, OUT_FOR_DELIVERY, DELIVERY_ATTEMPT_FAILED, DELIVERED, RETURNED_TO_SENDER, LOST); `CARRIER_CHANGED` là sự kiện nội bộ mở rộng so với SDS-001 (D-047). Script `check_state_machine.py` xác nhận 0 cặp quan sát nằm ngoài bảng. Sự kiện đến sai thứ tự không đổi trạng thái và được gắn cờ DQ (FR-006). Dữ liệu giả lập có hoàn hàng ở AT_HUB (75 lô) nhưng không có hoàn hàng sau lần giao thất bại thứ hai; bảng giữ cả hai vì đường thứ hai là quy tắc nghiệp vụ (BRL-004, BRL-007).

## SLA status (thuộc tính tính toán)

```mermaid
stateDiagram-v2
    [*] --> ON_TRACK
    ON_TRACK --> AT_RISK: ngày còn lại dưới R, hoặc NO_SCAN mở, hoặc exception quá hạn
    AT_RISK --> ON_TRACK: điều kiện hết, ví dụ exception đóng
    ON_TRACK --> LATE: quá ngày dự kiến mà chưa giao
    AT_RISK --> LATE: quá ngày dự kiến mà chưa giao
    ON_TRACK --> [*]: giao
    AT_RISK --> [*]: giao
    LATE --> [*]: giao
```

| From | Event | Guard | To |
|---|---|---|---|
| ON_TRACK | tính lại | (a) số ngày còn lại tới `promised_at` nhỏ hơn R(vùng, sự kiện) hoặc (b) có exception NO_SCAN đang mở hoặc exception bất kỳ quá hạn xử lý (BRL-002) | AT_RISK |
| AT_RISK | tính lại | Không còn điều kiện AT_RISK | ON_TRACK |
| ON_TRACK, AT_RISK | tính lại | Ngày hiện tại > `promised_at` (cấp ngày, BRL-012) và chưa giao | LATE |
| LATE | DELIVERED | Kết quả trễ theo BRL-001 | (kết thúc, đã giao trễ) |

**Cờ seller muộn (BRL-010) không phải điều kiện vào AT_RISK** (precision 22.43%, nhiễu); nó nằm ở trường riêng `shipment.seller_late_flag` và chỉ hiển thị (US-011 AC-5).

## Exception lifecycle

```mermaid
stateDiagram-v2
    [*] --> OPEN: exception được tạo (FR-015, FR-011)
    OPEN --> ASSIGNED: ASSIGN (FR-017)
    ASSIGNED --> IN_PROGRESS: CONTACT_CARRIER hoặc SCHEDULE_REATTEMPT
    IN_PROGRESS --> RESOLVED: RESOLVE kèm resolution
    ASSIGNED --> RESOLVED: RESOLVE kèm resolution, giải quyết ngay
    RESOLVED --> CLOSED: CLOSE, xác nhận đóng
    RESOLVED --> IN_PROGRESS: kết quả bị đảo, ví dụ lần giao lại thất bại
    OPEN --> CLOSED: CLOSE do khai báo nhầm hoặc trùng
    OPEN --> OPEN: leo thang, escalation_level tăng
    ASSIGNED --> ASSIGNED: leo thang
    IN_PROGRESS --> IN_PROGRESS: leo thang
    CLOSED --> [*]
```

### Bảng chuyển trạng thái (exception)

Cột **API action** là giá trị `action` của `PATCH /exceptions/{exceptionId}` (`api/openapi.yaml`).

| From | Event | API action | Guard | To |
|---|---|---|---|---|
| (none) | tạo từ sự kiện, quy tắc BRL-003 hoặc báo cáo | (hệ thống) | Có `shipment_id`, loại và mức ưu tiên (BRL-005) | OPEN |
| OPEN | owner nhận | ASSIGN | Người dùng có quyền Operator hoặc Hub Ops | ASSIGNED |
| ASSIGNED | bắt đầu xử lý | CONTACT_CARRIER, SCHEDULE_REATTEMPT | Owner liên hệ carrier hoặc đặt lần giao | IN_PROGRESS |
| IN_PROGRESS | đề xuất reroute | PROPOSE_REROUTE (kèm `proposedCarrierId`) | Chờ Head of Transportation (BRL-007); giữ IN_PROGRESS | IN_PROGRESS |
| IN_PROGRESS | duyệt hoặc từ chối reroute | APPROVE_REROUTE, REJECT_REROUTE | Vai trò Head of Transportation; duyệt thì ghi sự kiện CARRIER_CHANGED | IN_PROGRESS |
| IN_PROGRESS | quyết định hoàn hàng | DECIDE_RETURN | Hub Ops, sau lần thất bại thứ 2 (BRL-004, BRL-007) | IN_PROGRESS |
| IN_PROGRESS, ASSIGNED | giải quyết | RESOLVE (kèm `resolution`) | `resolution` thuộc REATTEMPT, REROUTE, RETURN, CLAIM, NONE | RESOLVED |
| RESOLVED | đóng | CLOSE | Xác nhận của owner hoặc kết quả giao được xác nhận | CLOSED |
| RESOLVED | kết quả bị đảo | (hệ thống) | Lần giao lại thất bại hoặc sự kiện mới cho thấy chưa giải quyết | IN_PROGRESS |
| OPEN | đóng không xử lý | CLOSE (kèm `note`) | Lý do bắt buộc (khai báo nhầm hoặc trùng) | CLOSED |
| OPEN, ASSIGNED, IN_PROGRESS | quá hạn `due_at` | (hệ thống) | Giờ làm việc (BRL-013); 1× hạn thì cấp 1, 2× hạn thì cấp 2 | cùng trạng thái, `escalation_level` tăng |

## Notification lifecycle

Cổng pháp lý (BRL-019) được kiểm **hai lần**: khi tạo thông báo và lại lúc gửi (D-050).

```mermaid
stateDiagram-v2
    [*] --> BLOCKED: tạo khi chưa có căn cứ pháp lý (BRL-019)
    [*] --> PENDING_APPROVAL: mức 1 trong giai đoạn thử
    [*] --> SCHEDULED: mức 2, hoặc mức 1 ngoài giai đoạn thử
    PENDING_APPROVAL --> SCHEDULED: CS duyệt
    PENDING_APPROVAL --> REJECTED: CS từ chối
    SCHEDULED --> SENT: gateway gửi trong 08:00 đến 21:00
    SCHEDULED --> BLOCKED: căn cứ pháp lý bị thu hồi trước giờ gửi
    SCHEDULED --> CANCELLED: lô đã giao trước khi gửi
    PENDING_APPROVAL --> CANCELLED: lô đã giao trước khi duyệt
    SENT --> [*]
    BLOCKED --> [*]
    REJECTED --> [*]
    CANCELLED --> [*]
```

| From | Event | Guard | To |
|---|---|---|---|
| (none) | điều kiện BRL-008 đúng | Chưa quá giới hạn BRL-009; căn cứ pháp lý chưa duyệt | BLOCKED |
| (none) | điều kiện BRL-008 đúng, mức 1 | Căn cứ pháp lý đã duyệt; trong giai đoạn thử | PENDING_APPROVAL |
| (none) | điều kiện BRL-008 đúng | Căn cứ pháp lý đã duyệt; mức 2 hoặc mức 1 ngoài giai đoạn thử | SCHEDULED |
| PENDING_APPROVAL | CS duyệt | Người dùng vai trò CS | SCHEDULED |
| PENDING_APPROVAL | CS từ chối | Lý do bắt buộc | REJECTED |
| SCHEDULED | đến giờ | Trong 08:00 đến 21:00 America/Sao_Paulo (ngoài khung thì hoãn tới 08:00 sáng hôm sau, vẫn SCHEDULED) và căn cứ pháp lý còn hiệu lực | SENT |
| SCHEDULED | đến giờ | Căn cứ pháp lý không còn hiệu lực | BLOCKED |
| SCHEDULED, PENDING_APPROVAL | lô DELIVERED | Trước thời điểm gửi | CANCELLED |

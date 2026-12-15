---
id: DD-001
title: Data Dictionary
version: 1.1
status: Draft
author: Lead BA
date: 2027-02-15
related: [ERD-001, SRS-001, SDS-001, BRL-DOC-001, NFR-DOC-001]
---

# Data Dictionary

> **SIMULATED / giả định:** mô hình logic của hệ thống; ví dụ là dữ liệu hư cấu. Kiểu dữ liệu ở mức logic (string, int, float, boolean, date, datetime, enum). Mỗi entity ánh xạ tới ERD-001. Cột *Rule / BRL* trỏ tới quy tắc hoặc FR/NFR chi phối trường; BRL, FR, NFR **không** được định nghĩa lại ở đây.

## Data Dictionary

### carrier

Đối tác giao hàng (SIMULATED, C01..C05).

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| carrier_id | string PK | Y | Mã carrier | SDS-001 | C03 |
| name | string | Y | Tên hiển thị | - | Carrier C03 |
| integration_channel | enum | Y | WEBHOOK, FILE, MANUAL: kênh gửi sự kiện | FR-002..FR-004 | WEBHOOK |
| active | boolean | Y | Còn hoạt động | - | true |

### status_mapping

Bảng ánh xạ mã trạng thái của carrier sang loại sự kiện chuẩn.

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| mapping_id | string PK | Y | Khóa | - | M-0012 |
| carrier_id | string FK | Y | Carrier | - | C03 |
| carrier_code | string | Y | Mã gốc của carrier | FR-005 | ENTREGUE |
| event_type | enum | Y | PICKED_UP, HUB_IN, HUB_OUT, LINEHAUL_DEPART, ARRIVED_DEST_HUB, OUT_FOR_DELIVERY, DELIVERY_ATTEMPT_FAILED, DELIVERED, RETURNED_TO_SENDER, LOST | khớp SDS-001 | DELIVERED |

### hub

Hub cross-dock (SIMULATED: SP, RJ, MG, PR, BA, PE).

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| hub_id | string PK | Y | Mã hub | SDS-001 | H-SP |
| name | string | Y | Tên | - | Hub São Paulo |
| state | string | Y | Bang | - | SP |

### shipment

Một lô: một cặp (đơn, seller).

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| shipment_id | string PK | Y | Mã lô | SDS-001 | S0001234 |
| order_id | string | Y | Mã đơn từ marketplace | FR-001 | e481f51c... |
| seller_id | string | Y | Mã seller | FR-001 | 3442f8959a... |
| carrier_id | string FK | Y | Carrier last-mile | FR-019 | C03 |
| carrier_tracking_ref | string | Y | Mã vận đơn do carrier cấp, duy nhất theo (carrier_id, carrier_tracking_ref); khóa để khớp sự kiện của `POST /carrier-events` (D-049) | FR-002, FR-009 | BR123456789C03 |
| origin_hub_id, dest_hub_id | string FK | Y | Hub gốc và hub đích | - | H-SP, H-PE |
| dest_state | string | Y | Bang đích của khách | BRL-014 | PE |
| promised_at | datetime | Y | Ngày giao dự kiến (cấp ngày, America/Sao_Paulo) | BRL-001 | 2027-03-10 |
| handover_deadline | datetime | N | Hạn bàn giao của seller; thiếu thì không gắn cờ seller muộn | BRL-010 | 2027-02-24 |
| status | enum | Y | AWAITING_PICKUP, IN_TRANSIT, DELIVERED, RETURNED, LOST (xem SM-001) | SM-001 | IN_TRANSIT |
| seller_late_flag | boolean | Y | Đã quá hạn bàn giao mà chưa pickup | BRL-010 | false |
| data_quality_flag | enum | Y | NONE, DQ_TIMESTAMP_ORDER, DQ_PICKUP_BEFORE_APPROVED | BRL-016 | NONE |

### tracking_event

Sự kiện đã chuẩn hóa của lô.

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| event_id | string PK | Y | Mã sự kiện | - | E-77881 |
| shipment_id | string FK | Y | Lô | - | S0001234 |
| sequence_no | int | Y | Thứ tự trong lô, bắt đầu từ 1 | FR-006 | 3 |
| event_type | enum | Y | Loại sự kiện chuẩn (như status_mapping) và `CARRIER_CHANGED` (sự kiện nội bộ khi reroute được duyệt, mở rộng so với SDS-001, D-047) | FR-005, FR-019 | HUB_IN |
| event_at_utc | datetime | Y | Thời điểm xảy ra (UTC) | BRL-012 | 2027-03-02T14:05:00Z |
| received_at | datetime | Y | Thời điểm hệ thống nhận | NFR-001 | 2027-03-02T14:07:10Z |
| hub_id | string FK | N | Hub, bắt buộc với HUB_IN, HUB_OUT, LINEHAUL_DEPART, ARRIVED_DEST_HUB | SDS-001 | H-SP |
| source | enum | Y | CARRIER_API, CARRIER_FILE, HUB_SCAN, MANUAL (CARRIER_FILE là mở rộng so với SDS-001) | FR-002..FR-004 | CARRIER_API |

### sla_policy

Tham số trạng thái SLA theo vùng và loại sự kiện (BRL-002).

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| policy_id | string PK | Y | Khóa | - | P-NE-PICKUP |
| region | enum | Y | Vùng đích | BRL-002 | Northeast |
| event_type | enum | Y | Sự kiện gần nhất | BRL-002 | PICKED_UP |
| risk_days_threshold | float | Y | R(vùng, sự kiện): số ngày còn lại dưới ngưỡng này thì AT_RISK | BRL-002; khởi điểm PICKED_UP = 18.95 (AR-001) | 18.95 |
| effective_from | datetime | Y | Hiệu lực từ | FR-036 | 2027-03-29T00:00:00Z |

### sla_status_snapshot

Kết quả mỗi lần tính trạng thái SLA (lịch sử).

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| snapshot_id | string PK | Y | Khóa | - | SN-000991 |
| shipment_id | string FK | Y | Lô | - | S0001234 |
| policy_id | string FK | N | Chính sách áp dụng | - | P-NE-PICKUP |
| sla_status | enum | Y | ON_TRACK, AT_RISK, LATE | BRL-002 | AT_RISK |
| computed_at | datetime | Y | Thời điểm tính | NFR-003 | 2027-03-05T09:00:00Z |
| reason | string | Y | Lý do: THRESHOLD, OPEN_EXCEPTION, PAST_PROMISE. Cờ seller muộn **không** là lý do AT_RISK (BRL-002); nó nằm ở `shipment.seller_late_flag` | BRL-002 | THRESHOLD |

### alert_rule

Tham số quy tắc có phiên bản (ngưỡng NO_SCAN, hạn xử lý, giới hạn thông báo...).

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| rule_id | string PK | Y | Khóa | - | R-NOSCAN-PICKUP |
| rule_code | string | Y | Mã BRL liên quan | BRL-003 | BRL-003 |
| parameter_name | string | Y | Tên tham số | - | n_hours_after_PICKED_UP |
| parameter_value | string | Y | Giá trị | BRL-003: 72 | 72 |
| approved_by | string FK | Y | Người phê duyệt | FR-036 | U-021 |
| effective_from | datetime | Y | Hiệu lực từ | FR-036 | 2027-03-29T00:00:00Z |

### exception

Exception của lô.

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| exception_id | string PK | Y | Khóa | - | X-004512 |
| shipment_id | string FK | Y | Lô | - | S0001234 |
| rule_id | string FK | N | Quy tắc tạo ra (NO_SCAN, ...) | BRL-003 | R-NOSCAN-PICKUP |
| exception_type | enum | Y | ADDRESS_ISSUE, CUSTOMER_ABSENT, DAMAGED, MISROUTED, CAPACITY_DELAY, WEATHER, LOST, NO_SCAN (NO_SCAN là mở rộng so với SDS-001) | SDS-001 | NO_SCAN |
| priority | enum | Y | P1, P2, P3 | BRL-005 | P2 |
| status | enum | Y | OPEN, ASSIGNED, IN_PROGRESS, RESOLVED, CLOSED (SM-001) | SM-001 | ASSIGNED |
| owner_id | string FK | N | Người sở hữu; rỗng nghĩa là chưa ai nhận | FR-017 | U-007 |
| occurred_at, detected_at | datetime | Y | Xảy ra và phát hiện; detected_at ≥ occurred_at | SDS-001 VR-07 | 2027-03-02T10:00Z, 2027-03-03T08:00Z |
| due_at | datetime | Y | Hạn xử lý theo giờ làm việc | BRL-006, BRL-013 | 2027-03-04T09:00Z |
| resolved_at | datetime | N | Thời điểm giải quyết | - | null |
| resolution | enum | N | REATTEMPT, REROUTE, RETURN, CLAIM, NONE | SDS-001 (RETURN thay REFUND) | REATTEMPT |
| escalation_level | int | Y | 0, 1, 2 | BRL-006 | 0 |

### exception_action

Hành động trên exception.

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| action_id | string PK | Y | Khóa | - | A-009901 |
| exception_id | string FK | Y | Exception | - | X-004512 |
| user_id | string FK | Y | Người thực hiện | - | U-007 |
| action_type | enum | Y | ASSIGN, CONTACT_CARRIER, PROPOSE_REROUTE, APPROVE_REROUTE, REJECT_REROUTE, SCHEDULE_REATTEMPT, DECIDE_RETURN, ESCALATE, CLOSE | BRL-007 | CONTACT_CARRIER |
| performed_at | datetime | Y | Thời điểm | NFR-009 | 2027-03-03T11:20Z |
| note | string | N | Ghi chú, bắt buộc khi từ chối hoặc đóng | - | Carrier hẹn giao 04/03 |

### delivery_attempt

Lần giao của lô.

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| attempt_id | string PK | Y | Khóa | - | T-3301 |
| shipment_id | string FK | Y | Lô | - | S0001234 |
| attempt_no | int | Y | 1 hoặc 2; lần 3 cần phê duyệt | BRL-004 | 2 |
| attempted_at | datetime | Y | Thời điểm | - | 2027-03-04T13:00Z |
| outcome | enum | Y | DELIVERED, FAILED, RETURNED | BRL-004 | FAILED |

### notification

Thông báo chủ động cho khách.

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| notification_id | string PK | Y | Khóa | - | N-2001 |
| shipment_id | string FK | Y | Lô | - | S0001234 |
| level | int | Y | 1 (có thể chậm) hoặc 2 (chắc chắn chậm) | BRL-008 | 1 |
| status | enum | Y | PENDING_APPROVAL, SCHEDULED, SENT, BLOCKED, REJECTED, CANCELLED | BRL-019 | SENT |
| channel | enum | N | Kênh đã được Legal phê duyệt | BRL-019 | EMAIL |
| approved_by | string FK | N | CS duyệt ở giai đoạn thử | BRL-008 | U-012 |
| scheduled_at, sent_at | datetime | N | Giờ dự kiến và giờ gửi | BRL-009 | 2027-03-06T08:00-03:00, 2027-03-06T08:02-03:00 |
| block_reason | string | N | Lý do bị chặn hoặc từ chối | BRL-019 | NO_LEGAL_BASIS |

### carrier_scorecard

Kết quả carrier theo bang và kỳ.

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| scorecard_id | string PK | Y | Khóa | - | SC-2027-03-C03-PE |
| carrier_id | string FK | Y | Carrier | - | C03 |
| dest_state | string | Y | Bang đích | BRL-014 | PE |
| period_start, period_end | date | Y | Kỳ | - | 2027-03-01, 2027-03-31 |
| shipments | int | Y | Số lô; dưới 30 thì không xếp hạng | BRL-014 | 42 |
| otd_pct, late_pct | float | Y | Tỷ lệ đúng hạn và trễ theo BRL-001 | BRL-001 | 91.2, 8.8 |

### carrier_warning

Cảnh báo gửi carrier trước chế tài.

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| warning_id | string PK | Y | Khóa | - | W-0007 |
| carrier_id | string FK | Y | Carrier | - | C04 |
| sent_at | datetime | Y | Gửi lúc | BRL-015 | 2027-04-05T09:00Z |
| response_due_at | datetime | Y | Hạn phản hồi: 5 ngày làm việc | BRL-015, BRL-013 | 2027-04-12T09:00Z |
| response_status | enum | Y | PENDING, RESPONDED, NO_RESPONSE | BRL-015 | PENDING |

### carrier_penalty

Chế tài (chỉ sau phê duyệt Finance).

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| penalty_id | string PK | Y | Khóa | - | PN-0002 |
| warning_id | string FK | Y | Cảnh báo gốc | BRL-015 | W-0007 |
| approved_by | string FK | N | Finance phê duyệt | BRL-015 | U-031 |
| status | enum | Y | PROPOSED, APPROVED, REJECTED, APPLIED | BRL-015 | PROPOSED |

### event_queue

Hàng chờ cho sự kiện chưa xử lý được (D-049).

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| queue_id | string PK | Y | Khóa | | Q-5521 |
| carrier_id | string FK | Y | Carrier gửi | | C04 |
| queue_type | enum | Y | UNMAPPED_CODE (mã trạng thái chưa ánh xạ), UNMATCHED_SHIPMENT (chưa có lô khớp mã vận đơn) | FR-005, FR-002 | UNMATCHED_SHIPMENT |
| raw_payload | string | Y | Sự kiện thô để xử lý lại | | {"trackingRef":"BR1..."} |
| tracking_ref, carrier_code | string | Y | Mã vận đơn và mã trạng thái của carrier | | BR123456789C04, ENTRADA_FILIAL |
| received_at | datetime | Y | Thời điểm nhận | NFR-001 | 2027-03-02T14:07:10Z |
| status | enum | Y | WAITING, RESOLVED, EXPIRED (sau 48 giờ chưa khớp thì EXPIRED và báo Admin) | D-049 | WAITING |

### ceiling_alert

Cảnh báo vượt trần 8.0% (FR-013).

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| alert_id | string PK | Y | Khóa | | CA-0007 |
| cohort | enum | Y | DELIVERY_MONTH (cảnh báo trong tháng) hoặc PURCHASE_MONTH (KPI G-01) | BRL-011, D-045 | DELIVERY_MONTH |
| month | string | Y | Tháng `YYYY-MM` | | 2027-11 |
| delivered_orders | int | Y | Số đơn đã giao trong tháng tại thời điểm tính | BRL-011 (từ 300 đơn mới cảnh báo) | 1000 |
| late_pct | float | Y | Tỷ lệ trễ tích lũy theo BRL-001 | BRL-001 | 9.00 |
| raised_at | datetime | Y | Thời điểm phát (trước 09:00 America/Sao_Paulo) | BRL-011 | 2027-11-18T11:30:00Z |
| small_sample | boolean | Y | true nếu dưới 300 đơn; khi đó không phát cảnh báo, chỉ hiển thị | BRL-011 | false |

### playbook_decision

Quyết định của Head of Transportation sau cảnh báo (FR-014).

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| decision_id | string PK | Y | Khóa | | PD-0003 |
| alert_id | string FK | Y | Cảnh báo | | CA-0007 |
| action | enum | Y | REROUTE_WITHIN_REGION, ADD_STAFFING, EARLY_NOTIFY, MONITOR_ONLY | BR-008, playbook | REROUTE_WITHIN_REGION |
| reason | string | Y | Lý do, bắt buộc | | Northeast volume spike |
| decided_by | string FK | Y | Người quyết | BRL-007 | U-002 |
| decided_at | datetime | Y | Thời điểm | NFR-009 | 2027-11-18T13:00:00Z |

### cost_item

Hạng mục chi phí trễ (FR-033).

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| cost_item_id | string PK | Y | Khóa | | CI-014 |
| category | enum | Y | TICKET, RETURN, SLA_PENALTY, OTHER | BR-017 | SLA_PENALTY |
| basis | enum | Y | MEASURED, ASSUMED, CONTRACT; Finance có thể đổi ASSUMED thành CONTRACT | FR-033 | ASSUMED |
| amount_brl | float | Y | Số tiền trong kỳ | | 12000.00 |
| period_start, period_end | date | Y | Kỳ | | 2027-01-01, 2027-03-31 |
| changed_by | string FK | Y | Người sửa gần nhất (ghi audit_log) | NFR-009 | U-031 |

### user

Người dùng nội bộ hoặc đại diện carrier.

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| user_id | string PK | Y | Khóa | - | U-007 |
| name | string | Y | Tên (SIMULATED) | - | Gabriel |
| role_id | string FK | Y | Vai trò | NFR-007 | ROLE-OP |
| carrier_id | string FK | N | Có giá trị với tài khoản carrier; giới hạn dữ liệu | NFR-007 | null |

### role

Vai trò và quyền cơ bản.

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| role_id | string PK | Y | Khóa | - | ROLE-OP |
| name | string | Y | Operator, Hub Ops Manager, CS, Carrier Manager, Executive, Admin, Finance, Legal, Carrier User | NFR-007 | Operator |
| can_view_pii | boolean | Y | Chỉ CS và vai trò được cấp | NFR-007, NFR-008 | false |

### audit_log

Nhật ký kiểm toán không sửa được.

| Field | Type | Required | Description | Rule / BRL | Example |
|---|---|---|---|---|---|
| audit_id | string PK | Y | Khóa | NFR-009 | AU-880001 |
| user_id | string FK | Y | Người thực hiện hoặc SYSTEM | - | U-007 |
| entity_type, entity_id | string | Y | Đối tượng bị tác động | - | exception, X-004512 |
| action | string | Y | Hành động | - | ESCALATE |
| old_value, new_value | string | N | Giá trị trước và sau | FR-036 | 72, 60 |
| at_utc | datetime | Y | Thời điểm (UTC) | BRL-012 | 2027-03-03T11:20:00Z |

## Ghi chú chung

- **Khóa và kiểu:** khóa chính là chuỗi do hệ thống sinh; không dùng khóa là dữ liệu cá nhân.
- **Thời gian:** mọi `datetime` lưu UTC; trường mô tả "cấp ngày" dùng ngày theo America/Sao_Paulo (BRL-012).
- **Enum mở rộng so với SDS-001:** `CARRIER_FILE` (source), `NO_SCAN` (exception_type), `RETURN` (resolution, thay cho REFUND vì hoàn tiền thuộc quy trình khác). Phần còn lại giữ nguyên SDS-001.
- **Dữ liệu cá nhân của khách:** nằm ngoài các entity trên (kho riêng, ẩn danh sau 12 tháng, NFR-010); các entity chỉ giữ mã tham chiếu.
- **Số entity:** 22 (carrier, status_mapping, hub, shipment, tracking_event, event_queue, sla_policy, sla_status_snapshot, alert_rule, exception, exception_action, delivery_attempt, notification, ceiling_alert, playbook_decision, cost_item, carrier_scorecard, carrier_warning, carrier_penalty, user, role, audit_log).
- **Mở rộng so với SDS-001 (D-047, D-048):** `CARRIER_FILE` (source), `CARRIER_CHANGED` (event_type), `NO_SCAN` (exception_type), `RETURN` (resolution), cùng các entity vận hành không có trong SDS-001 (cảnh báo, quyết định, hàng chờ, chi phí, kiểm toán).

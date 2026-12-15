---
id: ERD-001
title: Logical Data Model (ERD)
version: 1.1
status: Draft
author: Lead BA
date: 2027-02-15
related: [SRS-001, DD-001, SDS-001, BRL-DOC-001, NFR-DOC-001]
---

# Logical Data Model

> **SIMULATED / giả định:** mô hình logic của hệ thống Control Tower (không phải mô hình vật lý). Cấu trúc `shipment`, `tracking_event`, `exception` tham chiếu `shipment`, `shipment_event`, `delivery_exception` của SDS-001 (lớp giả lập), mở rộng cho vận hành thật (nguồn CARRIER_FILE, trạng thái SLA, cảnh báo, kiểm toán). Từ điển chi tiết ở DD-001 (`data-dictionary.md`); quy tắc ở BRL.

## Entity Relationship Diagram

```mermaid
erDiagram
    CARRIER ||--o{ SHIPMENT : delivers
    CARRIER ||--o{ STATUS_MAPPING : defines
    CARRIER ||--o{ CARRIER_SCORECARD : "is scored by"
    CARRIER ||--o{ CARRIER_WARNING : receives
    HUB ||--o{ SHIPMENT : "origin or destination of"
    HUB ||--o{ TRACKING_EVENT : "occurs at"
    SHIPMENT ||--o{ TRACKING_EVENT : has
    SHIPMENT ||--o{ SLA_STATUS_SNAPSHOT : has
    SHIPMENT ||--o{ EXCEPTION : has
    SHIPMENT ||--o{ DELIVERY_ATTEMPT : has
    SHIPMENT ||--o{ NOTIFICATION : "is subject of"
    CARRIER ||--o{ EVENT_QUEUE : "sends unmatched or unmapped"
    CEILING_ALERT ||--o{ PLAYBOOK_DECISION : "is answered by"
    USER ||--o{ PLAYBOOK_DECISION : decides
    USER ||--o{ COST_ITEM : maintains
    SLA_POLICY ||--o{ SLA_STATUS_SNAPSHOT : "is applied in"
    SLA_POLICY ||--o{ ALERT_RULE : parameterises
    EXCEPTION ||--o{ EXCEPTION_ACTION : "is handled by"
    ALERT_RULE ||--o{ EXCEPTION : creates
    USER }o--|| ROLE : "has"
    USER ||--o{ EXCEPTION_ACTION : performs
    USER ||--o{ AUDIT_LOG : "acts in"
    USER ||--o{ NOTIFICATION : approves
    CARRIER_WARNING ||--o{ CARRIER_PENALTY : "may lead to"

    CARRIER {
        string carrier_id PK
        string name
        string integration_channel
        boolean active
    }
    STATUS_MAPPING {
        string mapping_id PK
        string carrier_id FK
        string carrier_code
        string event_type
    }
    HUB {
        string hub_id PK
        string name
        string state
    }
    SHIPMENT {
        string shipment_id PK
        string order_id
        string seller_id
        string carrier_id FK
        string carrier_tracking_ref
        string origin_hub_id FK
        string dest_hub_id FK
        datetime promised_at
        datetime handover_deadline
        string dest_state
        string status
        boolean seller_late_flag
        string data_quality_flag
    }
    TRACKING_EVENT {
        string event_id PK
        string shipment_id FK
        int sequence_no
        string event_type
        datetime event_at_utc
        datetime received_at
        string hub_id FK
        string source
    }
    SLA_POLICY {
        string policy_id PK
        string region
        string event_type
        float risk_days_threshold
        datetime effective_from
    }
    SLA_STATUS_SNAPSHOT {
        string snapshot_id PK
        string shipment_id FK
        string policy_id FK
        string sla_status
        datetime computed_at
        string reason
    }
    ALERT_RULE {
        string rule_id PK
        string rule_code
        string parameter_name
        string parameter_value
        string approved_by FK
        datetime effective_from
    }
    EXCEPTION {
        string exception_id PK
        string shipment_id FK
        string rule_id FK
        string exception_type
        string priority
        string status
        string owner_id FK
        datetime occurred_at
        datetime detected_at
        datetime due_at
        datetime resolved_at
        string resolution
        int escalation_level
    }
    EXCEPTION_ACTION {
        string action_id PK
        string exception_id FK
        string user_id FK
        string action_type
        datetime performed_at
        string note
    }
    DELIVERY_ATTEMPT {
        string attempt_id PK
        string shipment_id FK
        int attempt_no
        datetime attempted_at
        string outcome
    }
    NOTIFICATION {
        string notification_id PK
        string shipment_id FK
        int level
        string status
        string channel
        string approved_by FK
        datetime scheduled_at
        datetime sent_at
        string block_reason
    }
    CARRIER_SCORECARD {
        string scorecard_id PK
        string carrier_id FK
        string dest_state
        date period_start
        date period_end
        int shipments
        float otd_pct
        float late_pct
    }
    CARRIER_WARNING {
        string warning_id PK
        string carrier_id FK
        datetime sent_at
        datetime response_due_at
        string response_status
    }
    CARRIER_PENALTY {
        string penalty_id PK
        string warning_id FK
        string approved_by FK
        string status
    }
    EVENT_QUEUE {
        string queue_id PK
        string carrier_id FK
        string queue_type
        string raw_payload
        string tracking_ref
        string carrier_code
        datetime received_at
        string status
    }
    CEILING_ALERT {
        string alert_id PK
        string cohort
        string month
        int delivered_orders
        float late_pct
        datetime raised_at
        boolean small_sample
    }
    PLAYBOOK_DECISION {
        string decision_id PK
        string alert_id FK
        string action
        string reason
        string decided_by FK
        datetime decided_at
    }
    COST_ITEM {
        string cost_item_id PK
        string category
        string basis
        float amount_brl
        date period_start
        date period_end
        string changed_by FK
    }
    USER {
        string user_id PK
        string name
        string role_id FK
        string carrier_id FK
    }
    ROLE {
        string role_id PK
        string name
        boolean can_view_pii
    }
    AUDIT_LOG {
        string audit_id PK
        string user_id FK
        string entity_type
        string entity_id
        string action
        string old_value
        string new_value
        datetime at_utc
    }
```

## Ghi chú thiết kế

- **Một nguồn sự thật cho thời gian:** `event_at_utc` lưu UTC; hiển thị và ranh giới ngày theo America/Sao_Paulo (BRL-012).
- **Tính trạng thái SLA không ghi đè:** `sla_status_snapshot` giữ lịch sử mỗi lần tính lại, để đo recall và precision của cờ (FR-031).
- **Tham số quy tắc có phiên bản:** `alert_rule` và `sla_policy` có `effective_from` và người phê duyệt; thay đổi ghi `audit_log` (FR-036).
- **Phân quyền carrier:** `user.carrier_id` có giá trị cho tài khoản carrier và giới hạn truy cập vào lô của carrier đó (NFR-007).
- **Dữ liệu cá nhân:** thông tin liên hệ khách không nằm trong các entity trên mà ở kho khách tách riêng, chỉ vai trò có `can_view_pii` được đọc; ẩn danh sau 12 tháng (NFR-010).
- **Entity mở rộng so với danh sách của task (D-048):** `hub`, `status_mapping`, `delivery_attempt`, `carrier_warning`, `carrier_penalty` (FR-005, FR-020, FR-026, FR-027); `event_queue` (hàng chờ chuẩn hóa mã trạng thái chưa ánh xạ và sự kiện chưa khớp lô, FR-005, FR-002); `ceiling_alert`, `playbook_decision` (FR-013, FR-014); `cost_item` (FR-033, chi phí đo hoặc giả định hoặc hợp đồng).
- **Khớp sự kiện với lô (D-049):** `shipment.carrier_tracking_ref` là mã vận đơn do carrier cấp, duy nhất theo (carrier_id, carrier_tracking_ref); `POST /carrier-events` tìm lô bằng khóa này. Sự kiện đến trước khi đơn vào hệ thống được giữ ở `event_queue` (queue_type UNMATCHED_SHIPMENT) và thử khớp lại hằng giờ trong 48 giờ.
- **Sự kiện nội bộ:** `tracking_event.event_type` có thêm `CARRIER_CHANGED` do hệ thống ghi khi reroute được duyệt (FR-019); đây là phần mở rộng so với SDS-001 (D-047).
- **Truy vết:** shipment, tracking_event, event_queue, status_mapping (FR-001 đến FR-007, FR-037); sla_policy, sla_status_snapshot (FR-010); alert_rule, exception (FR-011); ceiling_alert, playbook_decision (FR-013, FR-014); exception, exception_action (FR-015 đến FR-019); delivery_attempt (FR-020); notification (FR-021 đến FR-024); carrier_scorecard, carrier_warning, carrier_penalty (FR-025 đến FR-027); cost_item (FR-033); user, role, audit_log (FR-035, FR-036). FR-008, FR-009, FR-012, FR-028 đến FR-032, FR-034 là đọc và tổng hợp từ các entity trên, không có entity riêng.

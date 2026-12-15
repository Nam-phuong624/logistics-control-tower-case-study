---
id: SERD-001
title: Synthetic Layer ERD (linked to Olist public tables)
version: 1.0
status: Draft
author: Lead BA
date: 2026-12-15
related: [SDS-001, DATA-PROFILE-001]
---

## Overview

ERD gồm 10 bảng synthetic (SIMULATED) và các bảng Olist liên quan (REAL, ký hiệu `raw.`). `shipment` là bảng trung tâm, nối với Olist qua `order_id`, `seller_id`, `customer_id`. Đây là **ERD logic rút gọn**: chỉ nêu khóa và các thuộc tính chính; đầy đủ thuộc tính, kiểu và nguồn (REAL/DERIVED/SIMULATED) ở `deliverables/01-data/synthetic-data-spec.md` (SDS-001). Các quan hệ với `geolocation` là **quan hệ logic qua zip prefix** (zip prefix không duy nhất trong `geolocation`; khi dùng phải gộp theo trung vị tọa độ, DQ-07). Quan hệ `shipment` → `lane_rate` và `shipment` → `carrier_service` là logic qua khóa ghép (không phải FK vật lý).

```mermaid
erDiagram
    orders ||--o{ order_items : "order_id"
    orders }o--|| customers : "customer_id"
    order_items }o--|| sellers : "seller_id"
    order_items }o--|| products : "product_id"
    orders ||--o{ order_reviews : "order_id"
    geolocation ||--o{ customers : "zip_code_prefix"
    geolocation ||--o{ sellers : "zip_code_prefix"
    geolocation ||--o{ hub : "zip_code_prefix"

    shipment }o--|| orders : "order_id"
    shipment }o--|| sellers : "seller_id"
    shipment ||--|{ order_items : "order_id + seller_id (khoa ghep)"
    shipment }o--o| lane_rate : "origin_state, dest_state, weight_band, carrier_id (logic)"
    shipment }o--|| carrier_service : "carrier_id, service_level, zone (logic)"
    shipment }o--|| customers : "customer_id"
    shipment }o--|| hub : "origin_hub_id"
    shipment }o--|| hub : "dest_hub_id"
    shipment }o--|| carrier : "carrier_id"
    carrier ||--o{ carrier_service : "carrier_id"
    carrier ||--o{ lane_rate : "carrier_id"
    shipment ||--o{ shipment_event : "shipment_id"
    shipment ||--o{ delivery_exception : "shipment_id"
    shipment ||--|| shipment_cost : "shipment_id"
    orders ||--o{ support_ticket : "order_id"
    orders ||--o| return_request : "order_id"
    shipment |o--o{ support_ticket : "shipment_id"
    hub |o--o{ shipment_event : "hub_id"

    orders {
        string order_id PK
        string customer_id FK
        string order_status
        timestamp order_purchase_timestamp
        timestamp order_delivered_carrier_date
        timestamp order_delivered_customer_date
        timestamp order_estimated_delivery_date
    }
    order_items {
        string order_id PK, FK
        int order_item_id PK
        string product_id FK
        string seller_id FK
        double freight_value
    }
    sellers {
        string seller_id PK
        string seller_zip_code_prefix FK
        string seller_state
    }
    customers {
        string customer_id PK
        string customer_zip_code_prefix FK
        string customer_state
    }
    products {
        string product_id PK
        int product_weight_g
    }
    order_reviews {
        string review_id PK
        string order_id FK
        int review_score
    }
    geolocation {
        string geolocation_zip_code_prefix
        double geolocation_lat
        double geolocation_lng
    }
    hub {
        string hub_id PK
        string hub_code
        string state
        string zip_code_prefix FK
        double lat
        double lng
        int daily_capacity
    }
    carrier {
        string carrier_id PK
        string carrier_name
        string coverage_states
        double selection_weight
        double quality_factor
        double price_index
    }
    carrier_service {
        string carrier_id PK, FK
        string service_level PK
        string zone PK
        double target_transit_days
    }
    lane_rate {
        string lane_rate_id PK
        string origin_state
        string dest_state
        string weight_band
        string carrier_id FK
        double base_rate_brl
        double per_kg_brl
    }
    shipment {
        string shipment_id PK
        string order_id FK
        string seller_id FK
        string customer_id FK
        string origin_hub_id FK
        string dest_hub_id FK
        string carrier_id FK
        string service_level
        string zone
        int n_items
        int weight_g
        timestamp purchase_at
        timestamp picked_up_at
        timestamp promised_at
        timestamp delivered_at
        string status
        boolean is_late
        double days_late
        string data_quality_flag
    }
    shipment_event {
        string event_id PK
        string shipment_id FK
        int sequence_no
        string event_type
        timestamp event_at
        string hub_id FK
        string source
    }
    delivery_exception {
        string exception_id PK
        string shipment_id FK
        string exception_type
        timestamp occurred_at
        timestamp detected_at
        timestamp resolved_at
        double detection_lag_hours
        string resolution
    }
    support_ticket {
        string ticket_id PK
        string order_id FK
        string shipment_id FK
        string ticket_type
        string channel
        timestamp created_at
        timestamp resolved_at
        int review_score
    }
    return_request {
        string return_id PK
        string order_id FK
        timestamp requested_at
        string reason
        string status
        double refund_amount_brl
    }
    shipment_cost {
        string shipment_id PK, FK
        double billable_weight_kg
        double linehaul_cost_brl
        double last_mile_cost_brl
        double failed_attempt_surcharge_brl
        double total_cost_brl
        double freight_charged_brl
    }
```

## Notes

- Cặp (`order_id`, `seller_id`) là khóa nghiệp vụ của `shipment` (D-008); `shipment_id` là khóa thay thế.
- `support_ticket.shipment_id` có thể rỗng khi ticket gắn với đơn chưa có shipment.
- `return_request` chỉ tồn tại cho shipment DELIVERED (VR-10).
- Bảng Olist chỉ đọc; generator không ghi vào schema `raw` (VR-16).

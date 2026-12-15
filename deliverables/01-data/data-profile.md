---
id: DATA-PROFILE-001
title: Olist Public Data Profile
version: 1.0
status: Draft
author: Lead BA
date: 2026-12-15
related: [DEC-LOG]
---

## Dataset Overview

Dữ liệu nền của dự án là **Olist Brazilian E-Commerce Public Dataset** (nguồn, license: `data/DATA_SOURCES.md`). Toàn bộ số liệu dưới đây sinh ra từ `src/profiling/profile_olist.py`; file kết quả nằm ở `deliverables/01-data/profile_outputs/` (ghi tắt `po/`). Mỗi con số có nguồn trong ngoặc.

- **9 bảng**; bảng lớn nhất là `geolocation` (1,000,163 dòng) và `order_items` (112,650 dòng) (src: `po/table_profile.csv`).
- **99,441 đơn hàng**, mua từ **2016-09-04** đến **2018-10-17**, phân bố trên 25 tháng (src: `po/order_date_range.csv`, `po/orders_per_month.csv`). Tháng cao nhất 2017-11 với 7,544 đơn (src: `po/orders_per_month.csv`); 2016 chỉ có dữ liệu thưa (2016-09: 4 đơn, 2016-10: 324 đơn).
- **97.02%** đơn có `order_status = delivered` (96,478 đơn); phần còn lại: shipped 1.11%, canceled 0.63%, unavailable 0.61%, invoiced 0.32%, processing 0.30% (src: `po/order_status.csv`).
- Phân tích lead time/trễ hạn chỉ dùng **96,470 đơn delivered có ngày giao** (8 đơn delivered thiếu ngày giao bị loại, xem DQ-03).
- **Định nghĩa "trễ" (xem D-006):** đơn trễ khi *ngày* giao thực tế > *ngày* hứa hẹn (`order_estimated_delivery_date`). Vì ngày hứa hẹn có giờ 00:00:00, cách so sánh theo timestamp nghiêm ngặt hơn và cho tỷ lệ cao hơn; hai cách đều được báo cáo.

## Table Profiles

| Bảng | Số dòng | Số cột | Khóa (PK) | Trùng khóa | Ghi chú chính |
|---|---|---|---|---|---|
| orders | 99,441 | 8 | order_id | 0 | 4 mốc thời gian; thiếu `order_delivered_customer_date` ở 2.98% đơn |
| order_items | 112,650 | 7 | order_id + order_item_id | 0 | 98,666 đơn có item; `freight_value` theo từng item |
| order_payments | 103,886 | 5 | order_id + payment_sequential | 0 | 5 loại thanh toán; 9 dòng `payment_value = 0` |
| order_reviews | 99,224 | 7 | review_id (không duy nhất thật sự) | 0 theo cặp review_id+order_id | 58.70% không có nội dung comment |
| customers | 99,441 | 5 | customer_id | 0 | 96,096 `customer_unique_id`: customer_id sinh mới theo mỗi đơn |
| sellers | 3,095 | 4 | seller_id | 0 | 2,246 zip prefix khác nhau, 23 bang |
| products | 32,951 | 9 | product_id | 0 | 610 sản phẩm thiếu category (1.85%) |
| geolocation | 1,000,163 | 5 | (không có PK tự nhiên) | 280,009 dòng trùng khóa zip+lat+lng | 19,015 zip prefix |
| product_category_name_translation | 71 | 2 | product_category_name | 0 | thiếu bản dịch cho 2 category (src: `po/anomalies.csv`) |

(src: `po/table_profile.csv`, `po/key_checks.csv`, `po/column_profile.csv`)

## Key Relationships

```mermaid
erDiagram
    customers ||--o{ orders : "customer_id"
    orders ||--|{ order_items : "order_id"
    orders ||--o{ order_payments : "order_id"
    orders ||--o{ order_reviews : "order_id"
    products ||--o{ order_items : "product_id"
    sellers ||--o{ order_items : "seller_id"
    product_category_name_translation ||--o{ products : "product_category_name"
    geolocation ||--o{ customers : "zip_code_prefix"
    geolocation ||--o{ sellers : "zip_code_prefix"

    customers {
        string customer_id PK
        string customer_unique_id
        string customer_zip_code_prefix FK
        string customer_state
    }
    orders {
        string order_id PK
        string customer_id FK
        string order_status
        timestamp order_purchase_timestamp
        timestamp order_approved_at
        timestamp order_delivered_carrier_date
        timestamp order_delivered_customer_date
        timestamp order_estimated_delivery_date
    }
    order_items {
        string order_id PK, FK
        int order_item_id PK
        string product_id FK
        string seller_id FK
        double price
        double freight_value
    }
    order_payments {
        string order_id PK, FK
        int payment_sequential PK
        string payment_type
        double payment_value
    }
    order_reviews {
        string review_id PK
        string order_id FK
        int review_score
    }
    products {
        string product_id PK
        string product_category_name FK
        int product_weight_g
    }
    sellers {
        string seller_id PK
        string seller_zip_code_prefix FK
        string seller_state
    }
    geolocation {
        string geolocation_zip_code_prefix
        double geolocation_lat
        double geolocation_lng
    }
    product_category_name_translation {
        string product_category_name PK
        string product_category_name_english
    }
```

Hệ quả cho thiết kế **shipment** (T03): một đơn có thể có nhiều seller, nên đơn vị vận chuyển hợp lý là cặp (`order_id`, `seller_id`): có **100,010 cặp** trên 98,666 đơn có item, và **1,278 đơn** nhiều seller (src: `po/anomalies.csv`).

## Data Quality Issues

| ID | Mô tả | Số bản ghi ảnh hưởng | Tác động nghiệp vụ | Cách xử lý |
|---|---|---|---|---|
| DQ-01 | `order_delivered_carrier_date` sớm hơn `order_approved_at` | 1,359 đơn | Chặng approved→pickup âm; mốc "pickup" thực chất là mốc bàn giao, không phải pickup thật | Loại bản ghi âm khỏi lead time chặng này; ghi nhận giới hạn trong báo cáo |
| DQ-02 | Giao khách trước khi bàn giao carrier (`delivered_customer < delivered_carrier`) | 23 đơn | Chặng pickup→customer âm, làm lệch trung vị/p90 | Loại khỏi tính lead time |
| DQ-03 | `order_status = delivered` nhưng thiếu ngày giao / ngày bàn giao / ngày duyệt | 8 / 2 / 14 đơn | Không tính được trễ hạn; đơn vị giao-thành-công bị đếm thừa nếu chỉ dựa status | Chỉ tính trễ trên đơn delivered *có* ngày giao (96,470 đơn) |
| DQ-04 | Đơn không phải delivered nhưng có ngày giao (đều là canceled) | 6 đơn | Mâu thuẫn trạng thái, nguy cơ đếm nhầm đơn hủy là đã giao | Dùng điều kiện delivered + có ngày giao |
| DQ-05 | Đơn không có dòng nào trong `order_items` | 775 đơn (0.78%) | Không xác định được seller, freight nên không thể tạo shipment | Loại khỏi lớp shipment giả lập (T04) |
| DQ-06 | Review: 547 đơn có nhiều review, 789 `review_id` trùng, 768 đơn không có review, 58,247 review (58.70%) không có comment | 547 đơn nhiều review; 789 review_id trùng; 768 đơn không review; 58,247 review không comment | Join trực tiếp review làm nhân bản đơn; VoC dạng text thưa | Chọn 1 review/đơn (mới nhất theo `review_answer_timestamp`); phân tích điểm số thay vì text |
| DQ-07 | `geolocation`: 261,831 dòng trùng hoàn toàn; 17,781/19,015 zip prefix có nhiều tọa độ | 261,831 dòng trùng; 17,781 zip nhiều tọa độ | Join trực tiếp với customers/sellers làm nhân bản dòng; không dùng được để tính khoảng cách chính xác | Gộp theo zip prefix (trung bình/trung vị tọa độ) trước khi join |
| DQ-08 | Zip prefix của khách/seller không có trong `geolocation` | 278 khách, 7 seller | Không gán được hub gần nhất | Gán theo bang (`customer_state`) khi thiếu tọa độ |
| DQ-09 | Sản phẩm thiếu category (610, 1.85%) và 2 category không có bản dịch; 2 sản phẩm thiếu cân nặng/kích thước, 4 sản phẩm cân nặng bằng 0 | 610 sản phẩm thiếu category; 2 category thiếu bản dịch; 2 thiếu kích thước; 4 cân nặng 0 | Hạn chế mô hình chi phí theo trọng lượng (T04) | Dùng giá trị mặc định (ghi vào decision-log ở T04) khi sinh chi phí |
| DQ-10 | `order_estimated_delivery_date` luôn 00:00:00 | toàn bộ đơn | Tỷ lệ trễ phụ thuộc cách so sánh: 6.77% (theo ngày) vs 8.11% (theo timestamp) | Chuẩn hoá theo ngày (D-006) và công bố cả hai |
| DQ-11 | `freight_value = 0` | 383 item | Freight bằng 0 làm méo chi phí/đơn của lane | Giữ nguyên, đánh dấu khi hiệu chỉnh chi phí giả lập |
| DQ-12 | `customer_id` sinh mới mỗi đơn; 96,096 `customer_unique_id` cho 99,441 `customer_id` | 2,997 khách mua lại | Đếm khách bằng `customer_id` sẽ phóng đại số khách | Dùng `customer_unique_id` khi phân tích khách hàng |

(src: `po/anomalies.csv`, `po/key_checks.csv`, `po/key_metrics.csv`)

## Initial Logistics Signals

**Lưu ý survivorship:** tỷ lệ trễ chỉ tính trên đơn đã delivered; 1,107 đơn `shipped` và các đơn chưa kết thúc khác không nằm trong mẫu số, nên tỷ lệ trễ thực có thể cao hơn (src: `po/order_status.csv`).

**1. Tỷ lệ giao trễ.** Trong 96,470 đơn delivered có ngày giao, **6,534 đơn (6.77%)** giao sau ngày hứa hẹn (theo ngày); theo timestamp là **7,826 đơn (8.11%)** (src: `po/key_metrics.csv`: `delivered.late_pct_day`, `delivered.late_pct_ts`). Đơn trễ trễ trung vị **7.53 ngày** và p90 **22.88 ngày** sau ngày hứa (src: `po/key_metrics.csv`: `late.days_after_promise.*`).

**2. Lead time theo chặng (đơn delivered, ngày; src: `po/delivered_lead_times.csv`).**

| Chặng | n | Trung vị | p90 |
|---|---|---|---|
| purchase → approved | 96,455 | 0.01 | 1.44 |
| approved → carrier pickup (bàn giao) | 95,105 | 1.85 | 6.02 |
| carrier pickup → customer | 96,432 | 7.10 | 18.90 |
| purchase → customer (tổng) | 96,455 | 10.22 | 23.10 |
| purchase → estimated (khoảng hứa) | 96,455 | 23.23 | 34.28 |

(n nhỏ hơn 96,470 vì loại bản ghi thiếu mốc hoặc chặng âm, xem DQ-01..DQ-03.)

Hứa hẹn rộng hơn nhiều so với thực tế (trung vị 23.23 ngày so với 10.22 ngày), nên tỷ lệ trễ trung bình thấp; vấn đề tập trung ở **đuôi** (p90 giao 23.10 ngày) và ở một số vùng.

**3. Trễ ↔ điểm review.** (phân bố 1–5 sao toàn bộ: 1★ 11.51%, 2★ 3.18%, 3★ 8.24%, 4★ 19.29%, 5★ 57.78%; src: `po/review_score_distribution.csv`) Điểm review trung bình của đơn trễ là **2.27** so với **4.29** của đơn đúng hạn; **62.42%** đơn trễ nhận 1–2 sao so với **9.27%** ở đơn đúng hạn (src: `po/review_by_lateness.csv`; 6,381 đơn trễ và 89,443 đơn đúng hạn có review).

**4. Khác biệt vùng.** Trong các bang có ≥ 500 đơn delivered, tỷ lệ trễ cao nhất ở MA **17.43%**, BA **12.16%**, CE **13.76%**, RJ **12.11%**; thấp nhất PR **4.04%**, SP **4.49%** (src: `po/late_by_customer_state.csv`). Bang AL có tỷ lệ cao nhất tuyệt đối, **21.41%** (397 đơn). Trung vị purchase→customer là 7.21 ngày ở SP so với 16.91 ngày ở BA và 15.70 ngày ở PE.

**5. Cước vận chuyển.** `freight_value` trung bình mỗi item ở SP là **15.15**, còn ở PE **32.92**, BA **26.36**; cao nhất ở RR **42.98** (src: `po/freight_by_customer_state.csv`). Chi phí freight chiếm **13.81%** giá hàng ở SP so với **22.62%** ở PE.

**6. Cấu trúc mạng.** **71.32%** item bán từ seller ở SP và **63.82%** item giao khác bang (seller_state ≠ customer_state) (src: `po/key_metrics.csv`). Điều này gợi ý hub SP đóng vai trò trung tâm và các lane North/Northeast là điểm đau về cả thời gian lẫn cước.

**Giới hạn khi dùng làm baseline 3PL:** dữ liệu 2016–2018; ẩn danh; chỉ có 4 mốc thời gian, không có tracking event, hub, carrier hay exception; `order_delivered_carrier_date` là mốc bàn giao chứ không phải pickup thực (DQ-01). Mọi chi tiết vận hành này được bổ sung bằng dữ liệu giả lập **SIMULATED** (T03–T04).

### Implications for Requirements

- Cần **chuỗi sự kiện theo shipment** (không chỉ 4 mốc) để biết trễ xảy ra ở chặng nào → nền cho yêu cầu unified tracking timeline.
- Tỷ lệ trễ tập trung theo vùng và đuôi phân phối → cần **cờ rủi ro SLA** theo lane/bang thay vì chỉ báo cáo trung bình.
- Mối liên hệ trễ ↔ review thấp là căn cứ cho **thông báo chủ động** cho khách.
- Quy ước tính trễ (ngày vs timestamp) phải thống nhất trong BRD/KPI để các số liệu so sánh được.

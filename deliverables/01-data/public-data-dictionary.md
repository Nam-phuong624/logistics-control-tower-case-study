---
id: DICT-PUB-001
title: Olist Public Data Dictionary
version: 1.0
status: Draft
author: Lead BA
date: 2026-12-15
related: [DATA-PROFILE-001]
---

## Data Dictionary

Từ điển dữ liệu 9 bảng Olist (schema `raw` trong `data/warehouse.duckdb`). Kiểu dữ liệu và `Null %` lấy từ `deliverables/01-data/profile_outputs/column_profile.csv` (do `src/profiling/profile_olist.py` sinh ra). Cột *Business meaning in scenario* map sang quy trình của Atlas Fulfillment theo `docs/scenario.md`. Ví dụ lấy từ dòng đầu tiên của file CSV tương ứng.

### orders

99,441 dòng; PK `order_id`. Bảng lõi cho mọi phân tích lead time.

| Column | Type | Description | Example | Null % | Business meaning in scenario |
|---|---|---|---|---|---|
| order_id | VARCHAR | Mã đơn hàng duy nhất | e481f51cbdc54678b7cc49136f2d6af7 | 0.00 | Khóa neo của mọi shipment giả lập |
| customer_id | VARCHAR | Khóa tới `customers`, sinh mới cho mỗi đơn | 9ef432eb6251297304e76186b10a928d | 0.00 | Người nhận hàng của đơn |
| order_status | VARCHAR | Trạng thái đơn (8 giá trị) | delivered | 0.00 | Trạng thái cấp đơn của marketplace, không phải trạng thái vận chuyển |
| order_purchase_timestamp | TIMESTAMP | Thời điểm khách đặt hàng | 2017-10-02 10:56:33 | 0.00 | Khách đặt hàng (bắt đầu đồng hồ SLA) |
| order_approved_at | TIMESTAMP | Thời điểm thanh toán được duyệt | 2017-10-02 11:07:15 | 0.16 | Đơn được release cho seller |
| order_delivered_carrier_date | TIMESTAMP | Thời điểm bàn giao cho đơn vị vận chuyển | 2017-10-04 19:55:00 | 1.79 | Atlas first-mile pickup từ seller (PICKED_UP); thực chất là mốc bàn giao |
| order_delivered_customer_date | TIMESTAMP | Thời điểm giao cho khách | 2017-10-10 21:25:13 | 2.98 | DELIVERED; mốc kết thúc của SLA |
| order_estimated_delivery_date | TIMESTAMP | Ngày giao hứa hẹn hiển thị cho khách (giờ luôn 00:00:00) | 2017-10-18 00:00:00 | 0.00 | Ngày cam kết SLA; so sánh với ngày giao thực để xác định trễ |

### order_items

112,650 dòng; PK (`order_id`, `order_item_id`). Mỗi dòng là một item; một đơn có thể có nhiều seller.

| Column | Type | Description | Example | Null % | Business meaning in scenario |
|---|---|---|---|---|---|
| order_id | VARCHAR | FK tới `orders` | 00010242fe8c5a6d1ba2dd792cb16214 | 0.00 | Cùng `seller_id` tạo thành khóa shipment (`order_id`, `seller_id`) |
| order_item_id | BIGINT | Số thứ tự item trong đơn (1..21) | 1 | 0.00 | Dòng hàng trong kiện |
| product_id | VARCHAR | FK tới `products` | 4244733e06e7ecb4970a6e2683c13e61 | 0.00 | Hàng hóa cần vận chuyển |
| seller_id | VARCHAR | FK tới `sellers` | 48436dade18ac8b2bce089ec2a041202 | 0.00 | Điểm first-mile pickup |
| shipping_limit_date | TIMESTAMP | Hạn seller phải bàn giao hàng cho carrier | 2017-09-19 09:45:35 | 0.00 | Hạn pickup (SLA first-mile của seller) |
| price | DOUBLE | Giá item (BRL) | 58.90 | 0.00 | Giá trị hàng hóa, dùng tính tỷ lệ freight/price |
| freight_value | DOUBLE | Cước vận chuyển của item (BRL) | 13.29 | 0.00 | Cước thu từ khách/seller; neo hiệu chỉnh chi phí giả lập |

### order_payments

103,886 dòng; PK (`order_id`, `payment_sequential`).

| Column | Type | Description | Example | Null % | Business meaning in scenario |
|---|---|---|---|---|---|
| order_id | VARCHAR | FK tới `orders` | b81ef226f3fe1789b1e8b2acac839d17 | 0.00 | Đơn được thanh toán |
| payment_sequential | BIGINT | Thứ tự phương thức thanh toán trong đơn | 1 | 0.00 | Đơn có thể trả nhiều lần |
| payment_type | VARCHAR | Loại thanh toán (5 giá trị) | credit_card | 0.00 | Ngoài phạm vi Phase 1 (billing); dùng cho phân tích COD/boleto nếu cần |
| payment_installments | BIGINT | Số kỳ trả góp | 8 | 0.00 | Không dùng trong Phase 1 |
| payment_value | DOUBLE | Số tiền thanh toán (BRL) | 99.33 | 0.00 | Giá trị đơn, dùng xếp hạng giá trị đơn bị trễ |

### order_reviews

99,224 dòng; `review_id` không duy nhất tuyệt đối (một số đơn có nhiều review).

| Column | Type | Description | Example | Null % | Business meaning in scenario |
|---|---|---|---|---|---|
| review_id | VARCHAR | Mã review | 7bc2406110b926393aa56f80a40eba40 | 0.00 | Voice of customer |
| order_id | VARCHAR | FK tới `orders` | 73fc7af87114b39712e6da79b0a377eb | 0.00 | Liên kết review với trải nghiệm giao hàng |
| review_score | BIGINT | Điểm 1–5 | 4 | 0.00 | Thước đo hài lòng; liên hệ với giao trễ |
| review_comment_title | VARCHAR | Tiêu đề comment | (rỗng) | 88.34 | Text thưa, ít dùng |
| review_comment_message | VARCHAR | Nội dung comment (tiếng Bồ Đào Nha) | (rỗng) | 58.70 | Nguồn insight định tính về WISMO, hàng hỏng |
| review_creation_date | TIMESTAMP | Ngày gửi khảo sát | 2018-01-18 00:00:00 | 0.00 | Thời điểm khảo sát được gửi |
| review_answer_timestamp | TIMESTAMP | Thời điểm khách trả lời | 2018-01-18 21:46:59 | 0.00 | Dùng chọn review mới nhất mỗi đơn |

### customers

99,441 dòng; PK `customer_id`.

| Column | Type | Description | Example | Null % | Business meaning in scenario |
|---|---|---|---|---|---|
| customer_id | VARCHAR | Khóa gắn với một đơn | 06b8999e2fba1a1fbc88172c00ba8bc7 | 0.00 | Người nhận của một shipment |
| customer_unique_id | VARCHAR | Mã khách thực (96,096 giá trị) | 861eff4711a542e4b93843c6dd7febb0 | 0.00 | Dùng đếm khách thực và mua lại |
| customer_zip_code_prefix | VARCHAR | 5 chữ số đầu mã bưu chính | 14409 | 0.00 | Điểm đến last-mile (gán hub/carrier theo vùng) |
| customer_city | VARCHAR | Thành phố | franca | 0.00 | Địa bàn giao hàng |
| customer_state | VARCHAR | Bang (27 giá trị) | SP | 0.00 | Chiều phân tích lane (North/Northeast vs Southeast) |

### sellers

3,095 dòng; PK `seller_id`.

| Column | Type | Description | Example | Null % | Business meaning in scenario |
|---|---|---|---|---|---|
| seller_id | VARCHAR | Mã seller | 3442f8959a84dea7ee197c632cb2df15 | 0.00 | Điểm first-mile pickup của Atlas |
| seller_zip_code_prefix | VARCHAR | 5 chữ số đầu mã bưu chính | 13023 | 0.00 | Vị trí pickup; gán hub nguồn gần nhất |
| seller_city | VARCHAR | Thành phố | campinas | 0.00 | Địa bàn pickup |
| seller_state | VARCHAR | Bang (23 giá trị) | SP | 0.00 | Chiều lane nguồn |

### products

32,951 dòng; PK `product_id`. Tên cột `*_lenght` giữ nguyên lỗi chính tả của nguồn.

| Column | Type | Description | Example | Null % | Business meaning in scenario |
|---|---|---|---|---|---|
| product_id | VARCHAR | Mã sản phẩm | 1e9e8ef04dbcff4541ed26657ea517e5 | 0.00 | Hàng hóa trong kiện |
| product_category_name | VARCHAR | Category (tiếng Bồ Đào Nha) | perfumaria | 1.85 | Nhóm hàng; có thể ảnh hưởng tỷ lệ hỏng/trả hàng giả lập |
| product_name_lenght | BIGINT | Độ dài tên (ký tự) | 40 | 1.85 | Không dùng |
| product_description_lenght | BIGINT | Độ dài mô tả (ký tự) | 287 | 1.85 | Không dùng |
| product_photos_qty | BIGINT | Số ảnh | 1 | 1.85 | Không dùng |
| product_weight_g | BIGINT | Cân nặng (gram) | 225 | 0.01 | Đầu vào hiệu chỉnh chi phí vận chuyển |
| product_length_cm | BIGINT | Chiều dài (cm) | 16 | 0.01 | Đầu vào tính trọng lượng quy đổi |
| product_height_cm | BIGINT | Chiều cao (cm) | 10 | 0.01 | Đầu vào tính trọng lượng quy đổi |
| product_width_cm | BIGINT | Chiều rộng (cm) | 14 | 0.01 | Đầu vào tính trọng lượng quy đổi |

### geolocation

1,000,163 dòng; không có PK tự nhiên (nhiều dòng cho một zip prefix, 261,831 dòng trùng hoàn toàn).

| Column | Type | Description | Example | Null % | Business meaning in scenario |
|---|---|---|---|---|---|
| geolocation_zip_code_prefix | VARCHAR | 5 chữ số đầu mã bưu chính (19,015 giá trị) | 01037 | 0.00 | Khóa để đặt 6 hub thật và tính khoảng cách |
| geolocation_lat | DOUBLE | Vĩ độ | -23.54562128115268 | 0.00 | Tọa độ để gán hub gần nhất |
| geolocation_lng | DOUBLE | Kinh độ | -46.63929204800168 | 0.00 | Tọa độ để gán hub gần nhất |
| geolocation_city | VARCHAR | Thành phố | sao paulo | 0.00 | Tên địa bàn (chưa chuẩn hóa dấu) |
| geolocation_state | VARCHAR | Bang | SP | 0.00 | Bang của zip prefix |

### product_category_name_translation

71 dòng; PK `product_category_name`.

| Column | Type | Description | Example | Null % | Business meaning in scenario |
|---|---|---|---|---|---|
| product_category_name | VARCHAR | Category tiếng Bồ Đào Nha | beleza_saude | 0.00 | Khóa join với `products` |
| product_category_name_english | VARCHAR | Category tiếng Anh | health_beauty | 0.00 | Nhãn dùng trong báo cáo; thiếu bản dịch cho 2 category |

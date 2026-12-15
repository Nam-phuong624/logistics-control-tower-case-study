---
id: SDS-001
title: Synthetic Data Specification (operational layer)
version: 1.1
status: Draft
author: Lead BA
date: 2026-12-15
related: [DATA-PROFILE-001, DICT-PUB-001, DEC-LOG]
---

## Purpose

Dữ liệu Olist công khai chỉ có 4 mốc thời gian trên mỗi đơn (xem `deliverables/01-data/data-profile.md`); **không có** hub, carrier, sự kiện tracking, ngoại lệ giao hàng, ticket hỗ trợ, yêu cầu trả hàng hay chi phí vận chuyển. Dự án Control Tower cần các lớp này để mô tả As-Is, đo baseline và kiểm thử yêu cầu.

Tài liệu này là **data requirements** cho lớp dữ liệu giả lập: thực thể, quy tắc sinh, mục tiêu hiệu chỉnh, quy tắc kiểm chứng. Mọi giá trị trong lớp này là **SIMULATED** trừ những thuộc tính gắn nhãn REAL hoặc DERIVED. Lớp giả lập chỉ bổ sung; **không bao giờ ghi đè hoặc mâu thuẫn** dữ liệu thật (D-001). Generator (T04) phải chạy được chỉ từ tài liệu này.

Quy ước nhãn nguồn: **REAL** = lấy nguyên từ Olist; **DERIVED** = tính xác định từ dữ liệu thật; **SIMULATED** = sinh ngẫu nhiên có seed.

## Linkage to Public Data

| Bảng synthetic | Khóa nối | Bảng/cột Olist | Ghi chú |
|---|---|---|---|
| `shipment` | `order_id`, `seller_id` | `orders`, `order_items` | 1 dòng cho mỗi cặp (`order_id`, `seller_id`) mà đơn có `order_delivered_carrier_date` khác NULL (D-008); hiện là 98,993 cặp = 97,810 + 1,108 + 75 theo bảng phạm vi bên dưới (src: truy vấn trên `raw.orders`, `raw.order_items`; T04 kiểm chứng ở VR-01) |
| `shipment` | `customer_id` | `orders.customer_id` → `customers` | Điểm giao |
| `shipment` | `origin_hub_id`, `dest_hub_id` | `sellers.seller_zip_code_prefix`, `customers.customer_zip_code_prefix` → `geolocation` | Hub gần nhất theo haversine |
| `hub` | `zip_code_prefix` | `geolocation.geolocation_zip_code_prefix` | Hub đặt ở zip prefix có thật |
| `shipment_cost` | `shipment_id` | `order_items.freight_value` | `freight_charged` = tổng `freight_value` các item của seller trong đơn (REAL) |
| `support_ticket`, `return_request` | `order_id` | `orders`, `order_reviews.review_score` | Xác suất phụ thuộc điểm review thật (một review/đơn, D-007) |
| `lane_rate` | `origin_state`, `dest_state` | `sellers.seller_state`, `customers.customer_state` | Hiệu chỉnh theo `freight_value` thật |

**Mốc thời gian neo (không được thay đổi):**

| Thuộc tính shipment | Nguồn Olist | Ý nghĩa |
|---|---|---|
| `purchase_at` | `order_purchase_timestamp` | Khách đặt hàng |
| `picked_up_at` | `order_delivered_carrier_date` | Atlas first-mile pickup (sự kiện PICKED_UP) |
| `delivered_at` | `order_delivered_customer_date` | DELIVERED |
| `promised_at` | `order_estimated_delivery_date` | Ngày hứa (SLA) |

Mọi sự kiện, ngoại lệ sinh ra phải nằm giữa `picked_up_at` và `delivered_at` (xem VR-04, VR-07).

**Phạm vi shipment và trạng thái (D-020):**

| `status` | Điều kiện (trên `orders`) | Số cặp (src: truy vấn khảo sát) |
|---|---|---|
| DELIVERED | `order_status='delivered'` và `order_delivered_customer_date` không NULL | 97,810 |
| IN_TRANSIT hoặc LOST | `order_status='shipped'` (đã bàn giao, chưa giao) | 1,108 |
| RETURNED | `order_status='canceled'` nhưng có `order_delivered_carrier_date` | 75 |
| (loại) | không có `order_delivered_carrier_date`, hoặc `delivered` nhưng thiếu ngày giao (7 cặp): không tạo shipment | còn lại |

Các shipment `shipped` không có ngày giao: nếu `promised_at` + 30 ngày < **ngày cắt dữ liệu** `2018-10-17` (ngày mua cuối cùng trong dataset) thì `status = LOST` và sinh sự kiện/ngoại lệ LOST; ngược lại `status = IN_TRANSIT` (chỉ có sự kiện tới thời điểm cắt dữ liệu). Chênh lệch giữa tổng cặp và con số trong bảng được ghi vào báo cáo kiểm chứng ở T04, không bịa số.

## Entities

### hub

6 dòng; grain = 1 hub.

| Thuộc tính | Kiểu | Mô tả | Nguồn |
|---|---|---|---|
| hub_id | string PK | `H01`..`H06` | SIMULATED |
| hub_code | string | SP, RJ, MG, PR, BA, PE | SIMULATED |
| hub_name | string | `Atlas Hub <Cidade>` | SIMULATED |
| state | string | Bang của hub | REAL |
| zip_code_prefix | string FK | Zip prefix: SP `08290`, RJ `22790`, MG `30140`, PR `80240`, BA `41830`, PE `51020` | REAL (D-015) |
| lat, lng | double | Trung vị tọa độ của zip prefix trong `geolocation` | DERIVED |
| daily_capacity | int | Sức chứa tham chiếu (SP 12,000; RJ 6,000; MG 5,000; PR 4,000; BA 3,000; PE 3,000 kiện/ngày) | SIMULATED |

### carrier

5 dòng; tên hư cấu, không trùng carrier thật (D-016).

| Thuộc tính | Kiểu | Mô tả | Nguồn |
|---|---|---|---|
| carrier_id | string PK | `C01`..`C05` | SIMULATED |
| carrier_name | string | C01 Alvorada Express, C02 Cruzeiro Log, C03 Boreal Entregas, C04 Delta Norte, C05 Estrela Central | SIMULATED |
| coverage_states | string (list) | Danh sách `customer_state` được phục vụ (bảng dưới) | SIMULATED |
| selection_weight | double | Trọng số chọn carrier trong vùng phủ | SIMULATED |
| quality_factor | double | Hệ số chất lượng, càng cao càng kém: C01 1.0, C02 0.8, C03 1.3, C04 1.8, C05 1.1 | SIMULATED (pattern cố ý) |
| price_index | double | Chỉ số giá so với trung bình: C01 1.00, C02 0.95, C03 1.05, C04 1.10, C05 0.98 | SIMULATED |

| Carrier | Vùng phủ (`customer_state`) | selection_weight |
|---|---|---|
| C01 Alvorada Express | SP, RJ, MG, ES | 1.0 |
| C02 Cruzeiro Log | SP, PR, SC, RS | 1.0 |
| C03 Boreal Entregas (toàn quốc) | cả 27 bang | 0.15 |
| C04 Delta Norte | AL, BA, CE, MA, PB, PE, PI, RN, SE, AC, AM, AP, PA, RO, RR, TO | 1.0 |
| C05 Estrela Central | RJ, MG, ES, GO, DF, MT, MS | 1.0 |

### carrier_service

Grain = carrier × service_level × zone.

| Thuộc tính | Kiểu | Mô tả | Nguồn |
|---|---|---|---|
| carrier_id | string FK | | SIMULATED |
| service_level | enum | STANDARD, EXPRESS | SIMULATED |
| zone | enum | Z1 (khoảng cách hub đích → khách ≤ 150 km), Z2 (150–600 km), Z3 (> 600 km) | DERIVED |
| target_transit_days | double | Số ngày vận chuyển mục tiêu từ hub đích đến khách: STANDARD Z1 2, Z2 4, Z3 7; EXPRESS bằng 60% (làm tròn 0.5). Mục đích: thước đo mục tiêu cho scorecard carrier và cờ rủi ro SLA ở giai đoạn sau (so sánh thời gian last-mile thực với target); **không** dùng để sinh sự kiện, vì sự kiện neo vào mốc thật (D-024) | SIMULATED |
| PK | | (`carrier_id`, `service_level`, `zone`) | |

`service_level` của shipment: EXPRESS nếu `promised_at − picked_up_at` ≤ 7 ngày, ngược lại STANDARD (DERIVED).

### lane_rate

Grain = origin_state × dest_state × weight_band × carrier.

| Thuộc tính | Kiểu | Mô tả | Nguồn |
|---|---|---|---|
| lane_rate_id | string PK | | SIMULATED |
| origin_state | string | `sellers.seller_state` | REAL |
| dest_state | string | `customers.customer_state` | REAL |
| weight_band | enum | B1 ≤ 1 kg, B2 > 1–5 kg, B3 > 5–15 kg, B4 > 15 kg (trọng lượng tính cước, xem Generation Rules) | DERIVED |
| carrier_id | string FK | Chỉ cho carrier có phủ `dest_state` | SIMULATED |
| base_rate_brl | double | `round(k × m × price_index, 2)`; m = trung vị `freight_charged` thật của ô (origin_state, dest_state, weight_band) | DERIVED |
| per_kg_brl | double | `0.10 × base_rate_brl` cho mỗi kg vượt cận dưới của band | SIMULATED |

### shipment

Grain = 1 dòng / (`order_id`, `seller_id`).

| Thuộc tính | Kiểu | Mô tả | Nguồn |
|---|---|---|---|
| shipment_id | string PK | `S` + 7 chữ số, đánh số theo thứ tự (`order_id`, `seller_id`) tăng dần | DERIVED |
| order_id, seller_id | string FK | Khóa Olist | REAL |
| customer_id | string FK | | REAL |
| origin_hub_id, dest_hub_id | string FK | Hub gần nhất seller / khách | DERIVED |
| carrier_id | string FK | Carrier last-mile | SIMULATED |
| service_level | enum | STANDARD / EXPRESS | DERIVED |
| n_items | int | Số item của seller trong đơn | REAL |
| weight_g | int | Tổng `product_weight_g` các item (thiếu → trung vị theo category, rồi trung vị toàn bộ) | DERIVED |
| purchase_at, picked_up_at, promised_at, delivered_at | timestamp | Mốc neo (bảng trên); `delivered_at` NULL nếu chưa giao | REAL |
| status | enum | DELIVERED, IN_TRANSIT, LOST, RETURNED | DERIVED |
| zone | enum | Z1/Z2/Z3 theo khoảng cách hub đích → khách (khóa nối `carrier_service`) | DERIVED |
| is_late | bool | Theo D-006: ngày `delivered_at` > ngày `promised_at`; shipment `LOST` luôn `true`; `IN_TRANSIT` và `RETURNED` là `false` | DERIVED |
| days_late | double | `(delivered_at − promised_at)` theo ngày nếu trễ | DERIVED |
| data_quality_flag | enum | NONE, DQ_TIMESTAMP_ORDER (`delivered_at` < `picked_up_at`, DQ-02), DQ_PICKUP_BEFORE_APPROVED (DQ-01), DQ_NO_GEO (thiếu tọa độ) | DERIVED |

### shipment_event

Grain = 1 sự kiện tracking.

| Thuộc tính | Kiểu | Mô tả | Nguồn |
|---|---|---|---|
| event_id | string PK | | SIMULATED |
| shipment_id | string FK | | SIMULATED |
| sequence_no | int | 1.. theo thứ tự thời gian | SIMULATED |
| event_type | enum | PICKED_UP, HUB_IN, HUB_OUT, LINEHAUL_DEPART, ARRIVED_DEST_HUB, OUT_FOR_DELIVERY, DELIVERY_ATTEMPT_FAILED, DELIVERED, RETURNED_TO_SENDER, LOST | SIMULATED |
| event_at | timestamp | Thời điểm sự kiện | SIMULATED (PICKED_UP, DELIVERED = REAL) |
| hub_id | string FK nullable | Hub nơi xảy ra (HUB_IN, HUB_OUT, LINEHAUL_DEPART, ARRIVED_DEST_HUB) | SIMULATED |
| source | enum | CARRIER_API, HUB_SCAN, MANUAL: nguồn dữ liệu (phục vụ yêu cầu hợp nhất) | SIMULATED |

### delivery_exception

Grain = 0..n / shipment.

| Thuộc tính | Kiểu | Mô tả | Nguồn |
|---|---|---|---|
| exception_id | string PK | | SIMULATED |
| shipment_id | string FK | | SIMULATED |
| exception_type | enum | ADDRESS_ISSUE, CUSTOMER_ABSENT, DAMAGED, MISROUTED, CAPACITY_DELAY, WEATHER, LOST | SIMULATED |
| occurred_at | timestamp | Xảy ra thực tế | SIMULATED |
| detected_at | timestamp | Atlas phát hiện (≥ occurred_at; trễ phát hiện là pain point) | SIMULATED |
| resolved_at | timestamp nullable | Giải quyết (NULL nếu LOST hoặc chưa xử lý) | SIMULATED |
| detection_lag_hours | double | `detected_at − occurred_at` theo giờ | DERIVED |
| resolution | enum | REATTEMPT, REROUTE, REFUND, CLAIM, NONE | SIMULATED |

### support_ticket

Grain = 0..n / order.

| Thuộc tính | Kiểu | Mô tả | Nguồn |
|---|---|---|---|
| ticket_id | string PK | | SIMULATED |
| order_id | string FK | | REAL |
| shipment_id | string FK nullable | | SIMULATED |
| ticket_type | enum | WISMO, DELAY_COMPLAINT, DAMAGE, WRONG_ITEM | SIMULATED |
| channel | enum | PHONE, EMAIL, CHAT, MARKETPLACE | SIMULATED |
| created_at | timestamp | Phải sau `purchase_at` | SIMULATED |
| resolved_at | timestamp nullable | ≥ created_at; NULL nếu vượt ngày cắt dữ liệu | SIMULATED |
| review_score | int | Điểm review thật của đơn (nullable) | REAL |

### return_request

Grain = 0..1 / order.

| Thuộc tính | Kiểu | Mô tả | Nguồn |
|---|---|---|---|
| return_id | string PK | | SIMULATED |
| order_id | string FK | | REAL |
| requested_at | timestamp | Sau `delivered_at` | SIMULATED |
| reason | enum | DAMAGED, NOT_AS_DESCRIBED, WRONG_ITEM, CHANGED_MIND, LATE_DELIVERY | SIMULATED |
| status | enum | REQUESTED, APPROVED, REJECTED, COMPLETED | SIMULATED |
| refund_amount_brl | double | ≤ tổng `price` thật của đơn | DERIVED |

### shipment_cost

Grain = 1 / shipment.

| Thuộc tính | Kiểu | Mô tả | Nguồn |
|---|---|---|---|
| shipment_id | string PK/FK | | SIMULATED |
| billable_weight_kg | double | max(trọng lượng thực, thể tích/6000) | DERIVED |
| linehaul_cost_brl | double | Chi phí line-haul | SIMULATED |
| last_mile_cost_brl | double | Chi phí last-mile | SIMULATED |
| failed_attempt_surcharge_brl | double | R$ 4.50 × số lần giao thất bại | SIMULATED |
| total_cost_brl | double | Tổng ba thành phần | DERIVED |
| freight_charged_brl | double | Tổng `freight_value` thật của seller trong đơn | REAL |

## Generation Rules

Mọi ngẫu nhiên dùng một `numpy.random.default_rng(seed=42)` duy nhất; xử lý theo thứ tự `shipment_id` tăng dần để tái lập (GR-01).

- **GR-02 Hub:** chọn hub có khoảng cách **haversine** nhỏ nhất đến tọa độ trung vị của zip prefix seller (origin) và khách (dest). Nếu zip không có trong `geolocation`: dùng trọng tâm bang (trung bình tọa độ của bang trong `geolocation`) và đặt `data_quality_flag = DQ_NO_GEO`.
- **GR-03 Carrier:** tập đủ điều kiện = carrier có `customer_state` trong vùng phủ. Trọng số = `selection_weight × f`, với `f = quality_factor` nếu shipment trễ (`is_late`), ngược lại `f = 1 / quality_factor`. Nhờ đó carrier kém xuất hiện nhiều hơn ở đơn trễ; đây là **pattern cố ý đưa vào (SIMULATED)**, không phải kết luận về carrier thật (D-016).
- **GR-04 Trọng lượng tính cước:** `weight_g` là tổng khối lượng item; thể tích = Σ (dài × cao × rộng) / 6000 (kg); `billable_weight_kg = max(weight_g / 1000, thể tích)`; thiếu kích thước thì dùng trọng lượng thực.
- **GR-05 Chuỗi sự kiện (giao thành công):** thời lượng `T = delivered_at − picked_up_at`. Sinh các mốc theo tỷ lệ của T, sắp tăng dần và cách nhau tối thiểu 1 phút:
  - PICKED_UP tại 0 (đúng `picked_up_at`); HUB_IN (origin) tại u ∈ [0.05, 0.15]; HUB_OUT tại u ∈ [HUB_IN + 0.03, HUB_IN + 0.12].
  - Nếu `origin_hub_id ≠ dest_hub_id`: LINEHAUL_DEPART ngay sau HUB_OUT (cộng 5–60 phút) và ARRIVED_DEST_HUB tại u ∈ [0.45, 0.75].
  - OUT_FOR_DELIVERY tại u ∈ [0.80, 0.95] (không sớm hơn sự kiện trước); DELIVERED tại 1.0 (đúng `delivered_at`).
  - Nếu `2 phút ≤ T < 6 giờ`: chuỗi rút gọn PICKED_UP → OUT_FOR_DELIVERY (tại u ∈ [0.5, 0.9]) → DELIVERED; nếu `T < 2 phút`: PICKED_UP → DELIVERED. Shipment cờ DQ_TIMESTAMP_ORDER (T < 0) chỉ có PICKED_UP rồi DELIVERED theo thứ tự logic.
  - `source`: PICKED_UP, DELIVERED = CARRIER_API với xác suất 0.7, còn lại MANUAL; sự kiện hub = HUB_SCAN; C04 có `MANUAL` với xác suất 0.5 cho các sự kiện last-mile (SIMULATED, minh họa phân mảnh nguồn).
- **GR-06 Giao thất bại:** mỗi ngoại lệ ADDRESS_ISSUE hoặc CUSTOMER_ABSENT (tối đa 2 mỗi shipment) tạo 1 cặp (OUT_FOR_DELIVERY, DELIVERY_ATTEMPT_FAILED) nằm giữa mốc bắt đầu giai đoạn giao (ARRIVED_DEST_HUB, hoặc HUB_OUT nếu cùng hub) và OUT_FOR_DELIVERY cuối cùng. Với k lần thất bại, chia khoảng đó thành k+1 đoạn bằng nhau; ở đoạn j, OUT_FOR_DELIVERY tại 20% và DELIVERY_ATTEMPT_FAILED tại 60% của đoạn. Chỉ áp dụng khi T ≥ 6 giờ; ngoại lệ vẫn được ghi nhận ở shipment ngắn hơn nhưng không sinh sự kiện giao thất bại.
- **GR-07 Không giao được** (thời lượng tham chiếu cho shipment không có `delivered_at`: `Tref = clip(promised_at − picked_up_at, 2 ngày, 40 ngày)` thay cho T ở GR-05): `LOST` → chuỗi dừng sau ARRIVED_DEST_HUB/HUB_OUT, thêm sự kiện LOST; `RETURNED` → thêm RETURNED_TO_SENDER sau HUB_IN; sự kiện không vượt quá ngày cắt dữ liệu `2018-10-17`.
- **GR-08 Ngoại lệ:** chỉ áp dụng cho shipment DELIVERED (không cờ DQ_TIMESTAMP_ORDER); shipment LOST có đúng 1 ngoại lệ LOST (occurred_at giữa sự kiện cuối trước LOST và sự kiện LOST, detected_at = thời điểm LOST, resolved_at NULL, resolution CLAIM); shipment IN_TRANSIT và RETURNED không có ngoại lệ ngẫu nhiên. Số ngoại lệ mỗi shipment DELIVERED: 0 với xác suất 1 − p, 1 hoặc 2 với xác suất p (ngoại lệ thứ hai xuất hiện với xác suất 0.15 sau ngoại lệ đầu, loại được rút độc lập). Xác suất có ít nhất 1 ngoại lệ p: **0.03** nếu đúng hạn, **0.30** nếu trễ (D-017), nhân `quality_factor` của carrier (giới hạn 0.9), nhân 1.3 nếu `customer_state` thuộc North/Northeast. Loại: nếu trễ, trọng số CAPACITY_DELAY 0.30, MISROUTED 0.20, CUSTOMER_ABSENT 0.15, ADDRESS_ISSUE 0.12, WEATHER 0.10, DAMAGED 0.13; nếu đúng hạn, CUSTOMER_ABSENT 0.35, ADDRESS_ISSUE 0.25, DAMAGED 0.20, WEATHER 0.10, MISROUTED 0.05, CAPACITY_DELAY 0.05. `occurred_at` ngẫu nhiên đều trong (`picked_up_at`, `delivered_at`), **trừ ADDRESS_ISSUE và CUSTOMER_ABSENT** ở shipment có chuỗi đầy đủ: `occurred_at` bằng đúng thời điểm của sự kiện DELIVERY_ATTEMPT_FAILED tương ứng (GR-06, VR-18); `detection_lag_hours` ~ lognormal (trung vị 18 giờ, σ = 0.8), `detected_at = min(occurred_at + lag, delivered_at)`; `resolved_at` = `detected_at` + 4–48 giờ nhưng ≤ `delivered_at`.
- **GR-09 Ticket:** `support_ticket` WISMO với xác suất **0.40** nếu trễ, **0.03** nếu đúng hạn (D-009); DELAY_COMPLAINT 0.25 nếu trễ, 0.005 nếu đúng hạn; DAMAGE 0.60 nếu có ngoại lệ DAMAGED, 0.003 nếu không; WRONG_ITEM 0.005. Hệ số **1.5** cho `review_score ≤ 2` được **chuẩn hóa trong từng nhóm xác suất cơ sở** (chia cho trung bình hệ số của nhóm) để tỷ lệ trung bình của nhóm đúng bằng giá trị nêu trên (CT-03, CT-04); hệ số chỉ phân bổ lại ticket về phía khách không hài lòng (giới hạn 0.9). **Đơn nhiều seller:** ticket sinh ở mức đơn; `is_late` của đơn là `true` nếu bất kỳ shipment nào trễ (thực tế các shipment cùng đơn chia sẻ ngày giao/ngày hứa nên cùng giá trị), `shipment_id` gắn là shipment có `shipment_id` nhỏ nhất, và ngoại lệ DAMAGED ở bất kỳ shipment nào của đơn làm tăng xác suất DAMAGE. Ticket WISMO và DELAY_COMPLAINT chỉ phát sinh cho đơn DELIVERED hoặc LOST; DAMAGE và WRONG_ITEM chỉ cho đơn DELIVERED; ticket có `created_at` sau ngày cắt dữ liệu bị loại. `created_at`: WISMO/DELAY_COMPLAINT trong [max(`picked_up_at`, `promised_at` − 2 ngày), `delivered_at`] nếu giao được; DAMAGE và WRONG_ITEM trong 1–7 ngày sau `delivered_at`. `resolved_at` = created_at + 1–72 giờ. (D-018)
- **GR-10 Trả hàng:** chỉ shipment DELIVERED; xác suất **0.015** cơ sở, nhân **6** nếu `review_score ≤ 2`, nhân 1.5 nếu có ngoại lệ DAMAGED (giới hạn 0.9); `requested_at` = `delivered_at` + 1–30 ngày.
- **GR-11 Lane rate:** `m` = trung vị `freight_charged` của ô (origin_state, dest_state, weight_band) với ít nhất 30 shipment; nếu thiếu thì dùng trung vị (dest_state, weight_band), rồi trung vị weight_band. `k = 0.85` ban đầu, chỉnh trong [0.75, 0.95] để đạt CT-01; giá trị cuối ghi vào decision-log (D-019).
- **GR-12 Chi phí:** `base = lane_rate.base_rate + per_kg × max(0, billable_weight_kg − cận dưới band)`; `total_without_surcharge = base × ε`, với ε lognormal (σ = 0.12). Chia: nếu `origin_hub_id ≠ dest_hub_id`, line-haul 45% và last-mile 55%; nếu cùng hub, line-haul 15% và last-mile 85%. Phụ phí giao thất bại R$ 4.50 mỗi lần.

## Calibration Targets

| ID | Chỉ tiêu | Mục tiêu | Kiểm chứng bằng |
|---|---|---|---|
| CT-01 | Trung vị `total_cost_brl / freight_charged_brl` (shipment DELIVERED, freight > 0) | trong [0.70, 1.00] | VR-11 |
| CT-02 | Tỷ lệ shipment có ≥ 1 ngoại lệ ở đơn trễ / ở đơn đúng hạn | ≥ 3.0 (kỳ vọng ≈ 10 theo GR-08) | VR-08 |
| CT-03 | Tỷ lệ ticket WISMO: đơn trễ | 0.40 ± 0.03 | VR-09 |
| CT-04 | Tỷ lệ ticket WISMO: đơn đúng hạn | 0.03 ± 0.01 | VR-09 |
| CT-05 | Sản lượng mỗi carrier / tổng shipment | ≥ 5% cho cả 5 carrier | VR-12 |
| CT-06 | Tỷ lệ trả hàng khi `review_score ≤ 2` / khi còn lại | ≥ 3.0 | VR-10 |
| CT-07 | `is_late` của shipment **DELIVERED** so với `orders` | Khớp D-006 tuyệt đối (tính lại từ mốc thật). Không áp dụng cho LOST (luôn `true`), IN_TRANSIT và RETURNED | VR-15 |
| CT-08 | Trung vị `detection_lag_hours` của ngoại lệ | trong [12, 24] giờ | VR-07 |
| CT-09 | Trong shipment DELIVERED có `customer_state` thuộc vùng phủ C04: tỷ lệ chọn C04 ở đơn trễ / ở đơn đúng hạn | > 1.05. Tính trước: ở các bang này chỉ C03 cạnh tranh với C04, nên C04 = 1.8/(1.8+0.15×1.3) = 0.902 ở đơn trễ và (1/1.8)/((1/1.8)+0.15/1.3) = 0.828 ở đơn đúng hạn, tỷ lệ ≈ 1.09. Ngưỡng 1.2 không đạt được với D-016 và đã bị loại | pytest bổ sung ở VR-12 |

## Validation Rules

Mỗi rule phải thành một pytest ở T04 (tests/test_synthetic.py). Ngoại lệ tường minh: VR-04 và VR-05 bỏ qua shipment cờ `DQ_TIMESTAMP_ORDER` (23 đơn, DQ-02; chúng chỉ có PICKED_UP rồi DELIVERED theo thứ tự logic dù `delivered_at` < `picked_up_at`); VR-05 chỉ áp dụng cho `status = DELIVERED` (6 đơn `canceled` có `delivered_customer_date` thuộc RETURNED giữ `delivered_at` thật nhưng không có sự kiện DELIVERED).

| ID | Quy tắc | Cách kiểm |
|---|---|---|
| VR-01 | `shipment` có khóa duy nhất (`order_id`, `seller_id`); số dòng = số cặp (order_id, seller_id) thỏa điều kiện phạm vi | SQL đếm |
| VR-02 | Toàn vẹn FK: mọi `order_id`, `seller_id`, `customer_id`, `hub_id`, `carrier_id`, `shipment_id` tham chiếu tồn tại | anti-join = 0 |
| VR-03 | Mốc neo: `picked_up_at`, `delivered_at`, `promised_at`, `purchase_at` bằng đúng cột Olist tương ứng | so sánh = 0 sai lệch |
| VR-04 | Mọi `shipment_event.event_at` ∈ [`picked_up_at`, `delivered_at`] (trừ shipment không có `delivered_at` hoặc cờ DQ_TIMESTAMP_ORDER); `sequence_no` tăng theo `event_at` | truy vấn |
| VR-05 | Sự kiện đầu là PICKED_UP đúng `picked_up_at`; với DELIVERED, sự kiện cuối là DELIVERED đúng `delivered_at` và không có sự kiện nào sau đó | truy vấn |
| VR-06 | Chuỗi sự kiện hợp lệ theo máy trạng thái ở GR-05..GR-07 (ví dụ không có ARRIVED_DEST_HUB khi origin = dest) | kiểm tra chuyển trạng thái |
| VR-07 | Ngoại lệ: `occurred_at ≤ detected_at ≤ resolved_at ≤ delivered_at` và nằm trong cửa sổ shipment; CT-08 | truy vấn |
| VR-08 | CT-02 | tỷ lệ |
| VR-09 | CT-03, CT-04 | tỷ lệ với dung sai |
| VR-10 | `return_request.requested_at` > `delivered_at`; CT-06 | truy vấn |
| VR-11 | `total_cost = linehaul + last_mile + failed_attempt_surcharge` (sai số 0.01); CT-01; chi phí không âm | truy vấn |
| VR-12 | CT-05, CT-09; mỗi carrier chỉ giao ở `customer_state` thuộc vùng phủ | truy vấn |
| VR-13 | 6 hub, mỗi `zip_code_prefix` tồn tại trong `raw.geolocation` | anti-join = 0 |
| VR-14 | Tái lập: chạy generator hai lần với seed 42 cho cùng hash nội dung các bảng | so hash |
| VR-15 | `is_late` khớp D-006 tính lại từ `orders`, **chỉ trên shipment DELIVERED** | so sánh = 0 sai lệch |
| VR-16 | Generator không ghi vào schema `raw`; bảng `raw.*` có cùng số dòng trước và sau khi chạy | so số dòng |
| VR-17 | Phân bố `status` khớp bảng trong Linkage to Public Data: số DELIVERED, số RETURNED và tổng (LOST + IN_TRANSIT) bằng số cặp tương ứng trên `orders`; số LOST kỳ vọng = số cặp `shipped` có `promised_at` + 30 ngày < 2018-10-17 (kỳ vọng khoảng 1,107 cặp LOST và 1 cặp IN_TRANSIT trong 1,108 cặp `shipped`; xem D-020 và Limitations về độ nhạy của ngưỡng 30 ngày) | truy vấn |
| VR-18 | Mỗi sự kiện DELIVERY_ATTEMPT_FAILED có đúng một ngoại lệ ADDRESS_ISSUE/CUSTOMER_ABSENT cùng shipment với `occurred_at` = `event_at`; ngoại lệ không phải LOST tối đa 2 mỗi shipment; shipment IN_TRANSIT và RETURNED không có ngoại lệ; ngoại lệ LOST chỉ ở shipment LOST | truy vấn |
| VR-19 | Cờ `DQ_TIMESTAMP_ORDER` chỉ có ở shipment DELIVERED có `delivered_at` < `picked_up_at`; mức ưu tiên cờ: DQ_TIMESTAMP_ORDER > DQ_PICKUP_BEFORE_APPROVED > DQ_NO_GEO > NONE | truy vấn |

## Limitations

- **Carrier, hub, tên, đơn giá, tỷ lệ ngoại lệ/ticket/trả hàng đều SIMULATED.** Pattern "carrier C04 kém hơn" được cố ý đưa vào để minh họa scorecard; **không dùng để kết luận về carrier thật** (D-016).
- Chuỗi sự kiện được nội suy giữa hai mốc thật; **không phản ánh vị trí thật** của kiện hàng. Thời điểm hub thật có thể khác.
- Quan hệ nhân quả giữa ngoại lệ và trễ được đặt cố ý (xác suất ngoại lệ phụ thuộc trễ), nên **không được dùng làm bằng chứng** rằng ngoại lệ gây ra trễ.
- Hub đặt tại zip prefix thật nhưng là địa điểm hư cấu của Atlas.
- **Reverse causality có chủ đích:** carrier được chọn có điều kiện theo việc đơn có trễ hay không (GR-03), trong khi thực tế carrier được gán trước khi biết kết quả. Lý do: trễ là dữ liệu thật, không thể sinh lại; cách này gắn mẫu hình carrier với trễ thật mà không thay đổi sự thật. Hệ quả: scorecard carrier bị **nhiễu theo bang** (C04 chủ yếu phục vụ Northeast vốn trễ nhiều hơn), nên phải so sánh carrier trong cùng bang; chênh lệch carrier (CT-09 ≈ 1.09 ở vùng chỉ có C04 và C03) là kết quả thiết kế, không phải bằng chứng.
- Shipment `shipped` quá 30 ngày so với ngày hứa bị gán LOST (khoảng 1.1% tổng shipment, cao hơn thực tế ngành); đây là cách xử lý đơn không bao giờ có ngày giao trong Olist, không phải ước lượng tỷ lệ mất hàng. Ngưỡng 14, 30, 60 ngày cho khoảng 1,108, 1,107 và 1,065 cặp LOST (src: truy vấn trên `raw.orders`, `raw.order_items`), nên kết quả ít nhạy với ngưỡng.
- Ngưỡng EXPRESS (≤ 7 ngày) chỉ áp dụng cho một tỷ lệ nhỏ shipment vì ngày hứa trung vị của Olist là 23.23 ngày từ lúc mua (src: `deliverables/01-data/profile_outputs/delivered_lead_times.csv`).
- Lỗi dữ liệu public (DQ-01..DQ-12) vẫn tồn tại; các shipment bị ảnh hưởng mang `data_quality_flag`.
- Chi phí hiệu chỉnh theo `freight_value` thật nên phản ánh **cước thu từ khách**, không phải chi phí thật của một 3PL; hệ số k = 0.85 là giả định (D-019).
- Dữ liệu giả lập đầy đủ (≈ 650 nghìn dòng sự kiện) không commit; chỉ commit mẫu ≤ 1,000 dòng vào `data/samples/`.

---
id: SVR-001
title: Synthetic Data Validation Report
version: 1.1
status: Draft
author: Lead BA
date: 2026-12-15
related: [SDS-001, SERD-001, DEC-LOG]
---

## Row Counts

> **Nhãn:** toàn bộ bảng dưới đây là dữ liệu **SIMULATED** (trừ các cột REAL/DERIVED neo vào Olist, xem SDS-001).

Sinh bằng `python src/synthetic/generate.py --seed 42` (chạy khoảng 8 giây; mục tiêu < 10 phút). Dữ liệu đầy đủ nằm ở `data/synthetic/*.parquet` và DuckDB schema `syn` (gitignored). Chỉ commit mẫu có seed ≤ 1,000 dòng mỗi bảng ở `data/samples/*.csv` (10 file): 120 shipment phân tầng theo trạng thái và carrier cùng bản ghi con của chúng; `lane_rate` lấy ngẫu nhiên 1,000 dòng (D-030). Hash sha256 từng bảng nằm trong `data/synthetic/_manifest.json`. Số liệu lấy từ `deliverables/01-data/synthetic_outputs/` (ghi tắt `so/`).

| Bảng | Số dòng | Ghi chú |
|---|---|---|
| hub | 6 | zip prefix thật (D-015) |
| carrier | 5 | hư cấu (D-016) |
| carrier_service | 30 | 5 carrier × 2 service × 3 zone |
| lane_rate | 2,320 | k = 0.7968 (D-028, trong [0.75, 0.95]) |
| shipment | 98,993 | khớp phạm vi D-020: 97,810 DELIVERED + 1,107 LOST + 1 IN_TRANSIT + 75 RETURNED |
| shipment_event | 620,683 | OUT_FOR_DELIVERY 100,554; PICKED_UP 98,993; HUB_IN 98,900; DELIVERED 97,810; DELIVERY_ATTEMPT_FAILED 2,801 |
| delivery_exception | 7,381 | gồm 1,107 ngoại lệ LOST |
| support_ticket | 9,490 | WISMO 5,755; DELAY_COMPLAINT 2,414; DAMAGE 851; WRONG_ITEM 470 |
| return_request | 2,479 | |
| shipment_cost | 98,993 | 1 dòng mỗi shipment |

(src: `so/row_counts.csv`, `so/event_type_counts.csv`, `so/ticket_type_counts.csv`, `so/exception_type_counts.csv`, `so/validation_metrics.csv`)

Cờ chất lượng dữ liệu trên shipment: NONE 97,068; DQ_PICKUP_BEFORE_APPROVED 1,398; DQ_NO_GEO 485; DQ_TIMESTAMP_ORDER 42 (thuộc 23 đơn, DQ-02) (src: `so/validation_metrics.csv`).

## Integrity Checks

Chạy `python -m pytest -q tests/test_synthetic.py`: **19 passed**. Mỗi VR trong SDS-001 có một test, thêm một test đối chiếu `_manifest.json`.

| VR | Test | Kết quả |
|---|---|---|
| VR-01 khóa shipment duy nhất, đúng phạm vi | `test_vr01_shipment_key_unique_and_scope` | PASSED (98,993 dòng, 0 trùng) |
| VR-02 toàn vẹn FK (14 quan hệ) | `test_vr02_foreign_keys` | PASSED |
| VR-03 mốc neo khớp Olist | `test_vr03_public_anchor_timestamps` | PASSED (0 sai lệch) |
| VR-04, VR-05 cửa sổ và thứ tự sự kiện; PICKED_UP đầu, DELIVERED cuối | `test_vr04_vr05_events_inside_window_and_ordered` | PASSED |
| VR-06 máy trạng thái sự kiện | `test_vr06_event_state_machine` | PASSED |
| VR-07 thời gian ngoại lệ, CT-08 | `test_vr07_exception_times_and_detection_lag` | PASSED |
| VR-08 CT-02 | `test_vr08_exception_rate_late_vs_ontime` | PASSED |
| VR-09 CT-03, CT-04 | `test_vr09_wismo_rates` | PASSED |
| VR-10 trả hàng sau giao, CT-06 | `test_vr10_returns_after_delivery_and_review_bias` | PASSED |
| VR-11 chi phí nhất quán, CT-01 | `test_vr11_cost_consistency_and_calibration` | PASSED |
| VR-12 CT-05, CT-09, vùng phủ | `test_vr12_carrier_share_and_coverage` | PASSED |
| VR-13 hub trên zip thật | `test_vr13_hubs_on_real_zip` | PASSED |
| VR-14 tái lập theo seed | `test_vr14_reproducible_with_seed` | PASSED (hash bằng nhau với seed 42 chạy hai lần trên `--limit 400`; seed 7 cho hash khác) |
| VR-15 `is_late` khớp D-006 (DELIVERED) | `test_vr15_is_late_matches_public_definition` | PASSED |
| VR-16 bảng `raw` không đổi | `test_vr16_raw_tables_untouched` | PASSED |
| VR-17 phân bố trạng thái | `test_vr17_status_distribution` | PASSED |
| VR-18 sự kiện giao thất bại khớp ngoại lệ | `test_vr18_failed_attempt_events_match_exceptions` | PASSED (2,801 sự kiện, đều có ngoại lệ khớp) |
| VR-19 ưu tiên cờ DQ | `test_vr19_dq_flag_priority` | PASSED |
| (bổ sung) DB khớp manifest | `test_manifest_matches_database` | PASSED (số dòng 10 bảng; chạy lại seed 42 tái tạo đúng hash sha256 của 6 bảng hub, carrier, carrier_service, lane_rate, shipment, shipment_event) |

## Calibration vs Public Data

> **Cách đọc:** nhóm A so sánh với **dữ liệu Olist thật** (bằng chứng về tính nhất quán với thế giới thật). Nhóm B chỉ xác nhận generator tái tạo đúng **tham số thiết kế SIMULATED** (D-009, D-016, D-017, D-018); nhóm B **không** là bằng chứng về hành vi vận hành thực tế.

**Nhóm A: đối chiếu dữ liệu Olist thật**

| ID | Chỉ tiêu | Mục tiêu | Thực tế | Đạt |
|---|---|---|---|---|
| CT-01 | Trung vị total_cost / freight_charged thật (DELIVERED, freight > 0) | [0.70, 1.00] | 0.85 | Có |
| CT-06 | Tỷ lệ trả hàng khi review thật ≤ 2 / còn lại | ≥ 3.0 | 6.32 (9.68% so với 1.53%) | Có |
| CT-07 | `is_late` DELIVERED so với `orders` thật (D-006) | 0 sai lệch | 0 sai lệch | Có |
| (bổ sung) | Tỷ lệ trễ synthetic so với `orders` | gần nhau | 6.69% so với 6.77% | Chấp nhận |

**Nhóm B: kiểm tra tham số thiết kế SIMULATED**

| ID | Chỉ tiêu | Mục tiêu | Thực tế | Đạt |
|---|---|---|---|---|
| CT-02 | Tỷ lệ có ngoại lệ, đơn trễ / đúng hạn | ≥ 3.0 | 11.76 (38.15% so với 3.24%) | Có |
| CT-03 | Tỷ lệ WISMO, đơn trễ | 0.40 ± 0.03 | 0.3897 | Có |
| CT-04 | Tỷ lệ WISMO, đơn đúng hạn | 0.03 ± 0.01 | 0.0304 | Có |
| CT-05 | Carrier nhỏ nhất | ≥ 5% | 7.60% (C03); C01 30.70%, C02 34.77%, C04 9.51%, C05 17.42% | Có |
| CT-08 | Trung vị detection_lag_hours, **không gồm LOST** (6,274 ngoại lệ) | [12, 24] | 16.88 | Có |
| CT-09 | Tỷ lệ chọn C04 đơn trễ / đúng hạn, vùng phủ C04 | > 1.05 | 1.094 (0.9096 so với 0.8313) | Có |

(src: `so/calibration.csv` do `generate.py` in ra cả 9 chỉ tiêu, `so/validation_metrics.csv`, `so/carrier_share.csv`)

Trễ phát hiện: gồm LOST trung vị là 18.07 giờ (7,381 ngoại lệ); riêng LOST là 30.58 giờ vì mất hàng chỉ được phát hiện qua khoảng trống tracking (D-028; src: `so/exception_type_counts.csv`, `so/validation_metrics.csv`). Tỷ lệ trễ synthetic 6.69% thấp hơn một chút so với 6.77% vì đơn vị là cặp (đơn, seller) và phạm vi bỏ đơn không có ngày bàn giao hay ngày giao; mốc thời gian không sai lệch (VR-03 và VR-15 đều 0).

## Known Deviations

1. **CT-09 hạ từ 1.2 xuống 1.05 (D-029):** ở vùng phủ C04 chỉ có C03 cạnh tranh nên tỷ lệ tối đa khoảng 1.09; thực tế 1.094. Scorecard carrier bị nhiễu theo bang, chỉ nên so sánh carrier trong cùng bang.
2. **Tie PICKED_UP = DELIVERED:** 10 shipment có `delivered_at` = `picked_up_at` trong dữ liệu thật, nên hai sự kiện cùng thời điểm; test VR-04 chấp nhận đúng trường hợp này (D-030).
3. **1 ngoại lệ giao thất bại không có sự kiện:** có 2,802 ngoại lệ CUSTOMER_ABSENT/ADDRESS_ISSUE (1,624 + 1,178) nhưng 2,801 sự kiện DELIVERY_ATTEMPT_FAILED; 1 ngoại lệ ở shipment có T < 6 giờ (chuỗi rút gọn, GR-06). VR-18 kiểm tra chiều sự kiện → ngoại lệ.
4. **LOST 1,107 (1.1% tổng shipment):** cách xử lý đơn `shipped` không bao giờ có ngày giao (D-020, D-027), không phải ước lượng tỷ lệ mất hàng; chỉ 1 shipment còn là IN_TRANSIT.
5. **Ticket và trả hàng bị cắt tại ngày cắt dữ liệu 2018-10-17:** bản ghi có thời điểm sau ngày này bị loại; vì vậy WISMO đơn trễ là 0.3897, thấp hơn 0.40 một chút nhưng trong dung sai ±0.03.
6. **Chi phí không phải chi phí thật của 3PL:** hiệu chỉnh theo freight thu của khách (k = 0.7968, D-028); 338 shipment có freight = 0 bị loại khỏi CT-01 (src: `so/validation_metrics.csv`).
7. **Tái lập:** pytest kiểm bằng `--limit 400` (VR-14) và đối chiếu hash đầy đủ 6 bảng chính với `_manifest.json`; các bảng delivery_exception, support_ticket, return_request, shipment_cost chưa có test đối chiếu hash riêng (manifest vẫn lưu hash của chúng).
8. **Cảnh báo sử dụng:** mọi quan hệ ngoại lệ → trễ, carrier → trễ là do thiết kế (SIMULATED), không phải bằng chứng nhân quả (xem Limitations của SDS-001).
9. **Version spec:** SDS-001 nâng lên 1.1 để sửa tham chiếu CT-04 thành CT-01 ở GR-11 (ghi ở `deliverables/11-change/change-log.md`).

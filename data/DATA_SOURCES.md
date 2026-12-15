# Data Sources

## Source

- **Dataset:** Brazilian E-Commerce Public Dataset by Olist
- **URL:** https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce (Kaggle slug `olistbr/brazilian-ecommerce`)
- **Provider:** Olist (marketplace Brazil), đăng trên Kaggle. Dữ liệu đã được ẩn danh (tên khách hàng/seller bị thay bằng hash, tên công ty đối tác trong review bị thay bằng tên các nhà Game of Thrones).
- **Phạm vi:** đơn hàng từ 2016-09-04 đến 2018-10-17 (src: `deliverables/01-data/profile_outputs/order_date_range.csv`).

## License

- **CC BY-NC-SA 4.0** (Attribution-NonCommercial-ShareAlike).
- Ghi công: *Olist* và Kaggle; dùng cho mục đích **phi thương mại** (portfolio/học tập).
- **Không phân phối lại dữ liệu raw trong repo**: `data/raw/` và `data/warehouse.duckdb` nằm trong `.gitignore`; chỉ commit mẫu nhỏ (≤ 1000 dòng) trong `data/samples/` và script tái tạo.

## Files

9 file CSV trong `data/raw/olist/` (src: `deliverables/01-data/profile_outputs/table_profile.csv`):

| File | Bảng `raw.*` | Số dòng | Kích thước (MB) |
|---|---|---|---|
| olist_customers_dataset.csv | customers | 99,441 | 9.03 |
| olist_geolocation_dataset.csv | geolocation | 1,000,163 | 61.27 |
| olist_order_items_dataset.csv | order_items | 112,650 | 15.44 |
| olist_order_payments_dataset.csv | order_payments | 103,886 | 5.78 |
| olist_order_reviews_dataset.csv | order_reviews | 99,224 | 14.45 |
| olist_orders_dataset.csv | orders | 99,441 | 17.65 |
| olist_products_dataset.csv | products | 32,951 | 2.38 |
| olist_sellers_dataset.csv | sellers | 3,095 | 0.17 |
| product_category_name_translation.csv | product_category_name_translation | 71 | 0.00 |

## Retrieval Date

- Ngày nạp vào dự án: **2026-12-15**. Các file được đặt thủ công vào `data/raw/olist/` (đã có sẵn trong máy của người thực hiện); `scripts/fetch_data.py --check` xác nhận đủ 9 file (`DATA_OK`).
- Ngày sửa đổi file gốc trên đĩa: 2021-10-01 (phiên bản Kaggle công bố).

## Usage Notes

- Tái tạo: đặt zip Kaggle vào `data/raw/` hoặc chạy `python scripts/fetch_data.py`, rồi `python src/profiling/profile_olist.py` để nạp vào `data/warehouse.duckdb` (schema `raw`).
- Mã zip prefix phải đọc dưới dạng **VARCHAR** để giữ số 0 đầu (ví dụ `01037`).
- Giới hạn khi dùng làm baseline cho 3PL: dữ liệu 2016–2018; ẩn danh; **không có tracking event** (chỉ 4 mốc thời gian trên `orders`); `order_delivered_carrier_date` là mốc bàn giao cho carrier chứ không phải mốc pickup thực; không có thông tin hub/carrier/exception. Các phần này do lớp dữ liệu giả lập (SIMULATED) bổ sung ở T03–T04.

---
id: NFR-DOC-001
title: Non-Functional Requirements
version: 1.1
status: Draft
author: Lead BA
date: 2027-03-19
related: [BRD-001, BRL-DOC-001, AR-001, ELS-001, CHARTER-001, DEC-LOG]
---

# Non-Functional Requirements

> **SIMULATED / giả định:** ngưỡng ghi *(giả định)* là đề xuất của BA chưa có xác nhận của IT (SH-07) hay Legal (SH-13); chúng nằm trong D-044. Phần sizing dùng số **thật** của đơn hàng (Olist) và số **SIMULATED** của lớp sự kiện (hệ số sự kiện trên mỗi lô là tham số thiết kế, D-025). Nguồn tính: `src/analysis/nfr_sizing.py` → `deliverables/06-requirements/params/`.

Tài liệu này **định nghĩa** NFR-001..NFR-016. Mỗi NFR đo được bằng một phép đo và một ngưỡng; cột *Cách kiểm* chỉ rõ test sẽ chạy ở T15. Upstream: BR (BRD-001), BRL (business-rules.md).

## Performance

| ID | Requirement | Ngưỡng và cách đo | Cách kiểm | Traces to |
|---|---|---|---|---|
| NFR-001 | Sự kiện từ carrier phải xuất hiện trong dòng thời gian của lô sau khi nhận | Kênh có sẵn dữ liệu tức thời: ≤ 5 phút ở p95; kênh file định kỳ: ≤ 15 phút sau khi file đến, ở p95 (F-12: 15 đến 30 phút là đủ, giả thuyết cần xác nhận) | Gửi 1,000 sự kiện thử, đo `timeline_at − received_at` | BR-001, BR-002 |
| NFR-002 | Màn hình tra cứu lô trả về kết quả | ≤ 3 giây ở p95 với 20 người dùng đồng thời (*giả định*: số CS và Operator làm việc cùng lúc) trên 100,000 lô (*giả định*: cùng bậc độ lớn 98,993 lô của lớp giả lập, src: `params/event_volume.csv`) | Test tải có kịch bản | BR-001, BR-012 |
| NFR-003 | Trạng thái SLA của lô (BRL-002) được tính lại sau mỗi sự kiện mới | ≤ 15 phút ở p95 kể từ khi sự kiện được ghi | Gửi sự kiện thử, đo thời gian đổi trạng thái | BR-007, BR-009 |
| NFR-004 | Thông báo cho khách (BRL-008) được gửi sau khi điều kiện kích hoạt thỏa | ≤ 15 phút ở p95 trong khung giờ cho phép (BRL-009); ngoài khung gửi lúc 08:00 | Kịch bản kích hoạt thử | BR-013 |

## Availability

| ID | Requirement | Ngưỡng và cách đo | Cách kiểm | Traces to |
|---|---|---|---|---|
| NFR-005 | Hệ thống sẵn sàng trong giờ làm việc (BRL-013) | **99.5%** thời gian sẵn sàng, thứ Hai đến thứ Bảy 08:00 đến 20:00 America/Sao_Paulo; tương đương tối đa khoảng 21.6 phút ngừng mỗi tuần (72 giờ × 0.5%) | Giám sát điểm kiểm sức khỏe mỗi phút trong 4 tuần UAT | BR-009, BR-018 |
| NFR-006 | Phục hồi sau sự cố | **RPO ≤ 1 giờ** (mất dữ liệu tối đa), **RTO ≤ 4 giờ** *(giả định)* | Diễn tập khôi phục từ bản sao lưu, ghi thời gian | BR-001, BR-009 |

## Security

| ID | Requirement | Ngưỡng và cách đo | Cách kiểm | Traces to |
|---|---|---|---|---|
| NFR-007 | Phân quyền theo vai trò, tối thiểu đủ dùng | Có tối thiểu 6 vai trò: Operator, Hub Ops Manager, CS, Carrier Manager, Executive (chỉ xem), Admin. Chỉ vai trò CS xem được tên và liên hệ khách; carrier ngoài chỉ thấy lô của chính họ; 0 truy cập trái quyền trong bộ test quyền | Ma trận quyền × hành động, 100% ô được test | BR-014, BR-016 |
| NFR-008 | Bảo vệ dữ liệu cá nhân theo LGPD | Mã hóa khi truyền (TLS 1.2 trở lên) và khi lưu; thông báo cho khách chỉ chứa các trường của BRL-019; không lưu số giấy tờ định danh của khách | Quét cấu hình, kiểm tra mẫu 100 thông báo | BR-014 |
| NFR-016 | Link đổi lịch công khai phải khó đoán, có hạn và bị giới hạn tần suất (CR-001) | Token ngẫu nhiên ≥ 128 bit; hạn 72 giờ và dùng một lần cho mỗi lần giao thất bại; trang và phản hồi API chỉ có sáu trường của `PublicTracking` (mã đơn, trạng thái, số lần giao thất bại, cờ được phép đổi lịch, các ngày được chọn, thời điểm hết hạn của link) và không có tên, địa chỉ, liên hệ; tối đa 10 yêu cầu mỗi phút mỗi địa chỉ IP, vượt thì trả 429; 100% lượt truy cập được ghi nhật ký *(giả định, D-057)* | Kiểm thử bảo mật: đoán token (0 trúng trong mẫu 100,000 lần thử), link hết hạn, vượt tần suất, quét trang tìm dữ liệu cá nhân | BR-014, BR-021 |

## Audit

| ID | Requirement | Ngưỡng và cách đo | Cách kiểm | Traces to |
|---|---|---|---|---|
| NFR-009 | Nhật ký kiểm toán không sửa được cho thay đổi trạng thái, giao exception, leo thang, thông báo khách, thay đổi tham số quy tắc | 100% sự kiện này có bản ghi gồm người thực hiện, thời điểm, giá trị trước và sau; không có chức năng sửa hoặc xóa bản ghi; lưu 5 năm *(giả định, Legal xác nhận)* | Chạy 200 hành động mẫu, đối chiếu nhật ký; thử sửa nhật ký phải thất bại | BR-010, BR-014, BR-016 |

## Data Retention

| ID | Requirement | Ngưỡng và cách đo | Cách kiểm | Traces to |
|---|---|---|---|---|
| NFR-010 | Lưu trữ tối thiểu theo LGPD | Dữ liệu liên hệ cá nhân của khách được ẩn danh **12 tháng sau ngày giao** *(giả định, Legal xác nhận)*; sự kiện lô và KPI lưu 36 tháng (đủ cho so sánh theo năm và đợt cao điểm) | Kiểm tra tác vụ ẩn danh trên dữ liệu thử có ngày giao cũ hơn 12 tháng | BR-014, BR-018 |

## Scalability

| ID | Requirement | Ngưỡng và cách đo | Cách kiểm | Traces to |
|---|---|---|---|---|
| NFR-011 | Chịu được đỉnh tải theo dữ liệu | Hiện trạng đỉnh: tháng giao nhiều nhất **8,314 đơn** (2018-08), ngày đặt nhiều nhất **1,176 đơn** (2017-11-24) (thật; src: `params/order_peaks.csv`); lớp sự kiện **6.27** sự kiện mỗi lô, ngày nhiều sự kiện nhất **2,596** (2017-11-30) (SIMULATED; src: `params/event_volume.csv`). Hệ số an toàn 3 *(giả định)*: duy trì NFR-001 và NFR-002 ở **24,942 đơn mỗi tháng** và **7,788 sự kiện mỗi ngày** | Sinh dữ liệu thử ở mức này và chạy lại NFR-001, NFR-002 | BR-018, BR-009 |

Khác biệt hai số tháng: **8,314** là số đơn **được giao** trong tháng 2018-08 (cohort tháng giao); cohort tháng mua của cùng tháng chỉ có **6,351** đơn đã giao vì đơn mua cuối tháng chưa được giao tới ngày cắt dữ liệu, còn tháng mua nhiều nhất là 7,288 (2017-11) (src: `params/late_by_delivery_vs_purchase_month.csv`). NFR-011 dùng cohort tháng giao vì tải vận hành tính theo lúc giao. Ghi chú sizing: hệ số 3 được chọn vì đỉnh tháng spike có thể lặp lại cùng với tăng trưởng client; chưa có dự báo tăng trưởng của Atlas (OQ mới nếu sponsor cần). Rủi ro R-07 (đột biến Black Friday) được phủ bằng NFR-011.

## Usability

| ID | Requirement | Ngưỡng và cách đo | Cách kiểm | Traces to |
|---|---|---|---|---|
| NFR-012 | Operator và CS làm được việc chính mà không cần thêm nhập liệu hay đào tạo dài | *(giả định, chưa có chuẩn nội bộ)* Người dùng mới hoàn thành 3 tác vụ chính (tra lô, mở danh sách exception, đóng exception) sau **2 giờ** đào tạo, **≥ 90%** tác vụ thành công trong thử nghiệm với ít nhất 5 người; mở chi tiết exception từ danh sách trong **≤ 3 thao tác nhấp**; không có trường nhập tay mới nếu dữ liệu đã có từ carrier (F-12) | Thử nghiệm sử dụng có kịch bản ở UAT | BR-009, BR-012 |
| NFR-013 | Ngôn ngữ và định dạng cho người dùng Brazil | Giao diện người dùng bằng tiếng Bồ Đào Nha (pt-BR); ngày giờ hiển thị theo America/Sao_Paulo (BRL-012); nội dung thông báo cho khách bằng pt-BR | Kiểm tra mọi màn hình và mẫu thông báo | BR-012, BR-013 |

## Data Quality

| ID | Requirement | Ngưỡng và cách đo | Cách kiểm | Traces to |
|---|---|---|---|---|
| NFR-014 | KPI trễ khớp định nghĩa chung | Tỷ lệ trễ do hệ thống tính khớp **100%** với tính lại độc lập theo BRL-001 trên bộ dữ liệu thử (cùng nguyên tắc CT-07 của SDS-001); bản ghi có dấu thời gian sai thứ tự (BRL-016) bị loại khỏi KPI **ngay khi tiếp nhận**, độc lập với báo cáo DQ hằng tuần (US-008, Could) | So sánh với truy vấn SQL độc lập | BR-020, BR-005, BR-018 |

## Data Freshness

| ID | Requirement | Ngưỡng và cách đo | Cách kiểm | Traces to |
|---|---|---|---|---|
| NFR-015 | Hệ thống hiển thị cho mỗi carrier thời điểm nhận sự kiện cuối cùng và cảnh báo khi dữ liệu cũ | Hiển thị cảnh báo "dữ liệu chưa cập nhật" khi một carrier có kênh số không có sự kiện nào trong **30 phút** (gấp đôi cửa sổ 15 phút của NFR-001) trong giờ làm việc *(giả định)*, và thông báo cho Admin | Ngắt giả lập kênh của một carrier, đo thời gian xuất hiện cảnh báo | BR-002, BR-009 |

## Coverage

Nhóm theo yêu cầu của task: Performance (NFR-001..004), Security (NFR-007, 008, 016), Availability (NFR-005, 006), Usability (NFR-012, 013), Data Retention (NFR-010), Audit (NFR-009), Scalability (NFR-011), Data Quality (NFR-014), Data Freshness (NFR-015).

| Nguồn NFR | NFR |
|---|---|
| F-12 (cập nhật 15 đến 30 phút, không thêm nhập liệu) | NFR-001, NFR-012 |
| R-03, R-04 (cờ sai, LGPD) | NFR-004, NFR-008, NFR-009, NFR-010 |
| CR-001 (link đổi lịch công khai) | NFR-016 |
| R-07 (đột biến sản lượng) | NFR-011 |
| C-04, D-006 (một định nghĩa KPI) | NFR-014 |

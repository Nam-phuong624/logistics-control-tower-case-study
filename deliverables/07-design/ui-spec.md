---
id: UI-001
title: UI Specification
version: 1.2
status: Draft
author: Lead BA
date: 2027-03-19
related: [US-DOC-001, UC-DOC-001, PER-001, SRS-001, DD-001, BRL-DOC-001, UF-001]
---

# UI Specification

> **SIMULATED / giả định:** wireframe low-fidelity (`wireframes/index.html`, 13 màn hình) dùng dữ liệu mẫu từ `data/samples` (lớp giả lập) và kết quả phân tích thật (Olist); không phải dữ liệu vận hành. Đặc tả này **định nghĩa** SCR-01..SCR-13 và MSG-01..MSG-16. Nguồn trường dữ liệu tham chiếu DD-001; quy tắc tham chiếu BRL; không định nghĩa lại. Wireframe sinh bằng `src/design/build_wireframes.py`.

## Screen Inventory

| SCR | Màn hình | Mục đích | Persona | US |
|---|---|---|---|---|
| SCR-01 | Control Tower overview | Thấy tình trạng mạng lưới: tỷ lệ trễ so với trần, AT_RISK, exception, dữ liệu carrier cũ | COO (Ricardo), Operator (Gabriel), Hub Ops Manager (Paulo) | US-009, US-010, US-013, US-014, US-017 |
| SCR-02 | Shipment search and list | Tìm lô theo mã đơn hoặc vận đơn | CS (Larissa) | US-002, US-020 |
| SCR-03 | Shipment detail and timeline | Xem trạng thái, trạng thái SLA, dòng thời gian | CS (Larissa), Operator (Gabriel) | US-001, US-011, US-020 |
| SCR-04 | Exception queue | Danh sách exception xếp theo ưu tiên, owner, hạn | Operator (Gabriel), Hub Ops Manager (Paulo) | US-014, US-015, US-016, US-017 |
| SCR-05 | Exception detail and resolve | Xử lý, đề xuất và duyệt reroute, giao lại, hoàn hàng | Operator (Gabriel), Head of Transportation (Fernanda) | US-015, US-017, US-018, US-019 |
| SCR-06 | Carrier scorecard | So sánh carrier cùng bang, cảnh báo, phản hồi | Carrier Manager (Renata) | US-025, US-026, US-027 |
| SCR-07 | Rule configuration and status mapping | Đổi tham số quy tắc có phê duyệt; ánh xạ mã trạng thái | System Administrator, Head of Transportation | US-005, US-032 |
| SCR-08 | Customer tracking page (mobile) | Khách xem trạng thái và thông báo chủ động | End Customer (Mariana) | US-021, US-022, US-024 |
| SCR-09 | Seller late handover list | Danh sách seller bàn giao muộn hằng ngày | Seller Success (Beatriz) | US-006 |
| SCR-10 | Lane report | Tỷ lệ và số lượng đơn trễ theo bang, tách spike | Head of Transportation (Fernanda), COO | US-029, US-030 |
| SCR-11 | Manual event entry | Nhập sự kiện cho carrier không có kênh số | Operator (Gabriel) | US-004 |
| SCR-12 | Notifications | Hàng chờ duyệt mức 1, nhật ký, cổng pháp lý, báo cáo báo sai | CS (Larissa), CS Lead (Camila), Legal / DPO | US-021, US-022, US-023, US-024 |
| SCR-13 | KPI dictionary, roles and audit log | Từ điển KPI, phân quyền, nhật ký kiểm toán | Data Analyst (Lucas), Legal / DPO, Admin | US-031, US-033 |

### Phủ story Must

| US Must | Màn hình hoặc lý do không có UI |
|---|---|
| US-001 | SCR-03 |
| US-002 | SCR-02 |
| US-003 | Không có UI người dùng: nhận sự kiện qua API (`POST /carrier-events`); cảnh báo dữ liệu cũ hiển thị ở SCR-01 (NFR-015) |
| US-004 | SCR-11 |
| US-005 | SCR-07 (tab Status mapping) |
| US-006 | SCR-09 |
| US-009, US-010 | SCR-01 (thẻ tỷ lệ MTD, cảnh báo); cảnh báo gửi qua kênh thông báo nội bộ |
| US-014, US-015 | SCR-04, SCR-05 |
| US-016 | Việc tạo exception NO_SCAN là xử lý hệ thống; kết quả hiển thị ở SCR-04 |
| US-013 | SCR-01 (liên kết "Open playbook", bản ghi quyết định và nút "Record decision" với lý do bắt buộc; thêm ở v1.2 để sửa DEF-003) |
| US-017 | Leo thang là xử lý hệ thống; banner ở SCR-01 và cột ở SCR-04 |
| US-018 | SCR-05 |
| US-020 | SCR-02, SCR-03 |
| US-024 | SCR-12 (cổng pháp lý và nhật ký), SCR-08 |
| US-029 | SCR-10 |
| US-031 | SCR-13 |
| US-033 | SCR-13 |

Mọi story Must có màn hình, hoặc được ghi là xử lý hệ thống hoặc API kèm nơi kết quả hiển thị (US-003, US-016, US-017).

## Field Specifications

Cột **Source** là `entity.field` trong DD-001 (`data-dictionary.md`); **Editable**: Y (người dùng sửa), N (chỉ đọc), Sys (hệ thống tính).

| Screen | Field | Type | Source | Format | Editable | BRL |
|---|---|---|---|---|---|---|
| SCR-01 | Tỷ lệ trễ MTD (tháng giao) | float | KPI tính từ shipment, tracking_event | `0.00%`, nhãn "mẫu nhỏ" dưới 300 đơn | Sys | BRL-001, BRL-011 |
| SCR-01 | Tỷ lệ trễ theo tháng mua | float | KPI tính từ shipment | `0.00%`, vượt 8.0% có nhãn | Sys | BRL-011 |
| SCR-01 | Số lô AT_RISK | int | sla_status_snapshot.sla_status | số nguyên | Sys | BRL-002 |
| SCR-01 | Số exception mở theo P1, P2, P3 | int | exception.priority, exception.status | `a / b / c` | Sys | BRL-005 |
| SCR-01 | Quyết định playbook (hành động, lý do, người quyết định, thời điểm) | enum, string, string, datetime | playbook_decision.action, playbook_decision.reason (FR-014) | Hành động thuộc 4 giá trị của API; lý do bắt buộc; một quyết định cho mỗi cảnh báo | Y | BRL-011 |
| SCR-01 | Dữ liệu carrier cũ | string | tracking_event.received_at theo carrier | "C04 không có sự kiện 41 phút" (theo NFR-015) | Sys | n/a |
| SCR-02 | Mã đơn hoặc vận đơn | string | shipment.order_id | tối đa 64 ký tự, bỏ khoảng trắng | Y | n/a |
| SCR-02 | Mã vận đơn của carrier | string | shipment.carrier_tracking_ref | tối đa 64 ký tự; tìm theo mã này hoặc mã đơn (D-049) | Y | n/a |
| SCR-02 | Trạng thái lô | enum | shipment.status | chip chữ hoa (trạng thái theo SM-001) | N | n/a |
| SCR-02 | Trạng thái SLA | enum | sla_status_snapshot.sla_status | chip ON_TRACK, AT_RISK, LATE | N | BRL-002 |
| SCR-02 | Ngày dự kiến | date | shipment.promised_at | `YYYY-MM-DD` America/Sao_Paulo | N | BRL-001, BRL-012 |
| SCR-03 | Dòng thời gian: loại sự kiện | enum | tracking_event.event_type | mã chuẩn | N | BRL-016 |
| SCR-03 | Dòng thời gian: thời điểm | datetime | tracking_event.event_at_utc | `YYYY-MM-DD HH:mm` America/Sao_Paulo | N | BRL-012 |
| SCR-03 | Dòng thời gian: nguồn | enum | tracking_event.source | chip | N | n/a |
| SCR-03 | Cờ DQ | enum | shipment.data_quality_flag | chip, ẩn khi NONE | N | BRL-016 |
| SCR-03 | Cờ seller muộn | boolean | shipment.seller_late_flag | chip "seller muộn" | N | BRL-010 |
| SCR-04 | Ưu tiên | enum | exception.priority | P1, P2, P3 | N | BRL-005 |
| SCR-04 | Chủ sở hữu | string | exception.owner_id | tên, "chưa ai nhận" nếu rỗng | N | BRL-006 |
| SCR-04 | Hạn xử lý còn lại | duration | exception.due_at | giờ làm việc còn lại, đỏ khi quá hạn | Sys | BRL-006, BRL-013 |
| SCR-04 | Mức leo thang | int | exception.escalation_level | 0, 1, 2 | Sys | BRL-006 |
| SCR-05 | Hành động | enum | exception_action.action_type | nút theo vai trò | Y | BRL-007 |
| SCR-05 | Ghi chú | string | exception_action.note | tối đa 500 ký tự; bắt buộc khi từ chối hoặc đóng không resolution | Y | n/a |
| SCR-05 | Giờ giao lại | datetime | delivery_attempt.attempted_at | `YYYY-MM-DD HH:mm`, trong tương lai | Y | BRL-004 |
| SCR-05 | Số lần giao thất bại | int | delivery_attempt.attempt_no | `a của 2` | N | BRL-004 |
| SCR-05 | Resolution | enum | exception.resolution | REATTEMPT, REROUTE, RETURN, CLAIM, NONE | Y | BRL-007 |
| SCR-06 | Số lô của ô | int | carrier_scorecard.shipments | số nguyên; dưới 30 hiển thị "không đủ mẫu" | N | BRL-014 |
| SCR-06 | Tỷ lệ đúng hạn, trễ | float | carrier_scorecard.otd_pct, late_pct | `0.00%` | N | BRL-001, BRL-014 |
| SCR-06 | Hạn phản hồi | datetime | carrier_warning.response_due_at | ngày giờ; mặc định 5 ngày làm việc | Sys | BRL-015 |
| SCR-06 | Phản hồi của carrier | enum | carrier_warning.response_status | PENDING, RESPONDED, NO_RESPONSE | N | BRL-015 |
| SCR-07 | Giá trị tham số | string | alert_rule.parameter_value | theo miền của tham số | Y | BRL-003, BRL-006, BRL-009, BRL-011 |
| SCR-07 | Lý do thay đổi | string | audit_log.new_value (kèm lý do) | bắt buộc, tối đa 300 ký tự | Y | n/a |
| SCR-07 | Hiệu lực từ | datetime | alert_rule.effective_from | `YYYY-MM-DD HH:mm`, không ở quá khứ | Y | n/a |
| SCR-07 | Loại sự kiện ánh xạ | enum | status_mapping.event_type | một trong 10 loại | Y | n/a |
| SCR-08 | Trạng thái và ngày mới | enum, date | shipment.status, shipment.promised_at | ngày dạng `dd MMM yyyy` | N | BRL-019 |
| SCR-09 | Seller | string | shipment.seller_id | 8 ký tự đầu | N | BRL-010 |
| SCR-09 | Hạn bàn giao | datetime | shipment.handover_deadline | ngày giờ; thiếu thì loại khỏi danh sách | N | BRL-010 |
| SCR-09 | Kết quả liên hệ | enum | (kết quả liên hệ) | ĐÃ HẸN, ĐÃ BÀN GIAO, KHÔNG LIÊN LẠC ĐƯỢC | Y | n/a |
| SCR-10 | Tỷ lệ trễ, số đơn trễ | float, int | KPI tính từ shipment | `0.00%` và số nguyên | N | BRL-001 |
| SCR-10 | Tỷ lệ trong và ngoài spike | float | KPI tính từ shipment | `0.00%` | N | BRL-011 |
| SCR-11 | Mã vận đơn của carrier | string | shipment.carrier_tracking_ref (khớp cùng carrier, D-049) | bắt buộc | Y | n/a |
| SCR-11 | Mã trạng thái của carrier | string | status_mapping.carrier_code | bắt buộc | Y | n/a |
| SCR-11 | Thời điểm sự kiện | datetime | tracking_event.event_at_utc | bắt buộc, không ở tương lai | Y | BRL-012 |
| SCR-11 | Hub | string | tracking_event.hub_id | bắt buộc với HUB_IN, HUB_OUT, LINEHAUL_DEPART, ARRIVED_DEST_HUB | Y | n/a |
| SCR-12 | Mức thông báo | int | notification.level | 1 hoặc 2 | N | BRL-008 |
| SCR-12 | Trạng thái | enum | notification.status | PENDING_APPROVAL, SCHEDULED, SENT, BLOCKED, REJECTED, CANCELLED | N | BRL-019 |
| SCR-12 | Lý do từ chối | string | notification.block_reason | bắt buộc khi từ chối | Y | BRL-008 |
| SCR-13 | Định nghĩa trễ | string | KPI dictionary | mô tả BRL-001 | N | BRL-001 |
| SCR-13 | Số bản ghi bị loại khỏi KPI | int | shipment.data_quality_flag | số nguyên | Sys | BRL-016 |
| SCR-13 | Nhật ký kiểm toán | datetime, string | audit_log.* | UTC; không có nút sửa hoặc xóa (theo NFR-009) | N | n/a |

## Validation and Messages

| MSG | Điều kiện | Nội dung | Loại |
|---|---|---|---|
| MSG-01 | Tìm kiếm với ô trống | "Enter an order id or carrier tracking id." | Validation, lỗi |
| MSG-02 | Không có lô khớp | "No shipment matches this id. Check the id." | Thông tin |
| MSG-03 | Tháng giao có dưới 300 đơn đã giao | "Small sample (under 300 delivered orders). No ceiling alert is sent." | Thông tin |
| MSG-04 | Thiếu trường bắt buộc | "Field {field name} is required." | Validation, lỗi |
| MSG-05 | Đặt lần giao thứ 3 khi chưa có phê duyệt | "Two delivery attempts have failed. A return decision or an approval is required." | Lỗi chặn |
| MSG-06 | Exception quá hạn | "Exception {id} is overdue and was escalated to level {n} ({recipient})." | Cảnh báo |
| MSG-07 | Giá trị tham số ngoài miền | "Value must be between {min} and {max}." | Validation, lỗi |
| MSG-08 | Gửi thông báo khi chưa có căn cứ pháp lý | "Notification blocked: legal basis not approved. The attempt was logged." | Cảnh báo |
| MSG-09 | Khách không có kênh liên hệ hợp lệ | "No valid customer channel. A task was created for Customer Service." | Cảnh báo |
| MSG-10 | Phê duyệt thay đổi tham số bị từ chối | "The change was rejected: {reason}. The parameter is unchanged." | Thông tin |
| MSG-11 | Thiếu lý do thay đổi hoặc từ chối | "A reason is required." | Validation, lỗi |
| MSG-12 | Đơn thiếu hạn bàn giao | "Order excluded from the seller late list: no handover deadline." | Thông tin |
| MSG-13 | Carrier có kênh số không có sự kiện trong 30 phút | "Data not updated for {carrier} since {time}." | Cảnh báo |
| MSG-14 | Ô có dưới 30 lô | "Insufficient sample (under 30 shipments). Not ranked." | Thông tin |
| MSG-15 | Sự kiện trùng | "Duplicate event ignored." | Thông tin |
| MSG-16 | Người dùng không có quyền | "Your role cannot view or change this item." | Lỗi chặn |

**Ghi chú:** nội dung MSG là tiếng Anh để duyệt; bản phát hành dùng pt-BR (NFR-013). Thông báo cho khách ở SCR-08 dùng nội dung tối thiểu theo BRL-019.

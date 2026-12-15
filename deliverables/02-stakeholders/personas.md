---
id: PER-001
title: User Personas
version: 1.0
status: Draft
author: Lead BA
date: 2027-01-05
related: [STK-001, ELP-001]
---

## Overview

Bốn persona **SIMULATED** (nhân vật hư cấu) dựa trên tín hiệu từ dữ liệu (nguồn ở `deliverables/02-stakeholders/signals/`, ghi tắt `sig/`) và scenario. Dùng cho thiết kế yêu cầu ở T09–T12. Persona là **nhân vật tổng hợp**, không phải bản sao của stakeholder cụ thể trong STK-001; tên chỉ để dễ đọc. Chi tiết như "5 portal carrier" là giả định SIMULATED chưa có số đo, kiểm ở OQ-03.

## Persona 1: Control Tower Operator (Gabriel, 31 tuổi)

- **Goals:** Thấy ngay các shipment có nguy cơ trễ trong ca của mình; xử lý exception theo thứ tự ưu tiên; đóng exception đúng hạn.
- **Frustrations:** Phải mở nhiều portal carrier và bảng tính để lần một vận đơn; cảnh báo đến muộn: khoảng 32.64% ngoại lệ được phát hiện sau hơn 24 giờ (SIMULATED, src: `sig/detection_lag_summary.csv`); sợ cảnh báo thừa làm mất tập trung.
- **Daily tasks:** Rà danh sách shipment đến hạn; gọi carrier khi giao thất bại; cập nhật trạng thái exception; bàn giao ca.
- **Tools hiện dùng:** 5 portal carrier, email, bảng tính theo dõi; khoảng 10.35% sự kiện tracking phải nhập tay (SIMULATED, src: `sig/event_source_mix.csv`).
- **Tech literacy:** Trung bình; quen bảng tính, ngại giao diện phức tạp.
- **Quote (SIMULATED):** "Tôi cần biết lô nào sắp trễ trước khi khách gọi, không phải sau."

## Persona 2: Customer Service Agent (Larissa, 27 tuổi)

- **Goals:** Trả lời câu hỏi "đơn của tôi ở đâu" trong một lần tra cứu; chủ động báo khách khi đơn chậm.
- **Frustrations:** Không có một nơi xem trạng thái; WISMO chiếm khoảng 60.64% ticket (SIMULATED, src: `sig/ticket_mix.csv`) và khoảng 5.89 ticket WISMO trên 100 đơn (src: `sig/tickets_per_100_orders.csv`); khách đã tức giận vì đơn trễ (review trung bình 2.27 ở đơn trễ).
- **Daily tasks:** Xử lý ticket điện thoại, chat, marketplace; hỏi carrier; ghi chú vào hệ thống ticket.
- **Tools hiện dùng:** Hệ thống ticket, email, portal carrier, nhóm chat với vận hành.
- **Tech literacy:** Khá; quen công cụ chat và CRM.
- **Quote (SIMULATED):** "Khách hỏi đúng một câu, mà tôi phải mở bốn nơi để trả lời."

## Persona 3: Carrier Relationship Manager (Renata, 38 tuổi)

- **Goals:** Có dữ liệu công bằng để đánh giá carrier và thương lượng SLA; giữ quan hệ lâu dài.
- **Frustrations:** Báo cáo hiệu suất carrier tổng hợp thủ công; so sánh carrier bị nhiễu theo vùng (Northeast vốn trễ nhiều hơn, xem D-029); một carrier gửi trạng thái bằng file, carrier khác bằng API.
- **Daily tasks:** Họp carrier; xử lý tranh chấp phạt; theo dõi SLA; xin dữ liệu bổ sung.
- **Tools hiện dùng:** Bảng tính hiệu suất, email, họp định kỳ.
- **Tech literacy:** Khá; mạnh phân tích bảng tính.
- **Quote (SIMULATED):** "Nếu scorecard không công bằng giữa các vùng, carrier sẽ không đưa dữ liệu cho tôi nữa."

## Persona 4: End Customer (Mariana, 35 tuổi)

- **Goals:** Biết khi nào hàng đến; được báo sớm khi bị chậm.
- **Frustrations:** Ngày hứa hẹn dài nhưng vẫn trễ; không có thông tin giữa lúc đặt và lúc nhận. Đại diện bởi dữ liệu review: 62.42% đơn trễ nhận 1–2 sao so với 9.27% đơn đúng hạn (src: `deliverables/01-data/profile_outputs/review_by_lateness.csv`).
- **Daily tasks:** Mua hàng qua marketplace; kiểm tra trạng thái đơn; liên hệ hỗ trợ khi cần.
- **Tools hiện dùng:** Ứng dụng marketplace, email, điện thoại.
- **Tech literacy:** Cao với ứng dụng di động.
- **Quote (SIMULATED):** "Tôi không cần giao nhanh hơn, tôi cần biết sự thật sớm hơn."

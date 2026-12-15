---
id: INT-07
title: Interview INT-07 – IT Lead / Solution Architect (SIMULATED)
version: 1.0
status: Draft
author: Lead BA
date: 2027-01-13
related: [ELP-001, STK-001]
---

> SIMULATED INTERVIEW: nhân vật và nội dung hư cấu, dựa trên tín hiệu từ dữ liệu public.

# INT-07: André Nogueira, IT Lead / Solution Architect

## Metadata

- **Interview ID:** INT-07 | **Stakeholder:** SH-07 | **Ngày:** 2027-01-13 | **Thời lượng:** 50 phút | **Người phỏng vấn:** Lead BA
- **Mục tiêu (ELP-001):** EO-2, EO-5
- **Dữ liệu BA mang theo:** nguồn sự kiện (SIMULATED, src: `deliverables/02-stakeholders/signals/event_source_mix.csv`), lược đồ dữ liệu giả lập (src: `deliverables/01-data/synthetic-data-spec.md`), tỷ lệ thanh toán (src: `signals/payment_mix.csv`), đơn nhiều seller (src: `signals/multi_seller_orders.csv`)

## Interview Summary

**Q1. Hệ thống nào hiện giữ dữ liệu vận chuyển?**
A. WMS của hub, TMS đơn giản cho tạo lô, hệ thống ticket của CS, và các file carrier. Không có kho dữ liệu chung.

**Q2. Thách thức tích hợp lớn nhất là gì?**
A. Định dạng carrier. Năm carrier là năm định dạng và mã trạng thái. Với API thì dễ, với CSV hàng ngày thì độ trễ ít nhất vài giờ, với email thì không thể tích hợp ổn định.

**Q3. Tỷ lệ nhập tay trong dữ liệu giả lập là 10.35% sự kiện (SIMULATED, src: `event_source_mix.csv`). Bạn muốn giảm nó chứ?**
A. Có, nhưng không thể tự động nếu carrier không đẩy dữ liệu. Giải pháp ngắn hạn là chuẩn hóa mã trạng thái và biểu mẫu nhập đơn giản.

**Q4. Khóa nối giữa các hệ thống?**
A. Mã vận đơn và mã đơn hàng, nhưng một đơn có thể có nhiều seller. BA nêu 1,278 đơn nhiều seller trong dữ liệu public (src: `multi_seller_orders.csv`). Mô hình shipment theo (order, seller) của BA là hợp lý.

**Q5. Yêu cầu bảo mật và LGPD?**
A. Dữ liệu cá nhân của khách (tên, địa chỉ, điện thoại) không được lộ cho carrier ngoài mức cần thiết. Cần ghi log truy cập và thời hạn lưu giữ. Thông báo chủ động cần căn cứ pháp lý hoặc đồng ý.

**Q6. Độ trễ cập nhật chấp nhận được?**
A. Gần thời gian thực là tốn kém. Nếu mục tiêu là cảnh báo trong ca làm việc, cập nhật mỗi 15 đến 30 phút là đủ.

**Q7. Bạn lo gì nhất?**
A. Phạm vi phình to. Nếu Control Tower phải hỗ trợ mọi định dạng từ ngày đầu, dự án sẽ không kịp 12 tuần. Tôi đề xuất phase 1 chỉ hai carrier có API và một carrier CSV.

**Q8. Bạn nghĩ gì về mua so với xây?**
A. Có thể mua một lớp tích hợp carrier có sẵn và tự xây lớp quy tắc exception. Cần RFI, và Finance sẽ phản biện chi phí giấy phép.

**Q9. Thanh toán boleto có ảnh hưởng không?**
A. Boleto chiếm 19.04% và thẻ tín dụng 73.92% (src: `payment_mix.csv`). Đơn boleto có độ trễ xác nhận thanh toán khiến ngày bắt đầu SLA không rõ. Cần quy tắc rõ về mốc thời gian.

## Key Findings

- Định dạng carrier khác nhau là rủi ro tích hợp số một (→ F-08).
- Phạm vi cần cắt: phase 1 chỉ vài carrier (→ F-08, OQ-03).
- LGPD là ràng buộc cho thông báo chủ động và chia sẻ dữ liệu cho carrier (→ F-11).
- Cập nhật 15-30 phút là đủ cho mục tiêu cảnh báo trong ca (→ F-12).
- Cần quy tắc mốc thời gian bắt đầu SLA cho đơn boleto (→ OQ-04).

## Follow-ups

- Kiểm kê định dạng và tần suất dữ liệu của 5 carrier.
- Chuẩn bị RFI cho lớp tích hợp carrier (T08).
- Xác nhận căn cứ pháp lý LGPD với bộ phận pháp lý.

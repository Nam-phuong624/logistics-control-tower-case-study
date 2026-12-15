---
id: INT-08
title: Interview INT-08 – Seller Success Manager (SIMULATED)
version: 1.0
status: Draft
author: Lead BA
date: 2027-01-13
related: [ELP-001, STK-001]
---

> SIMULATED INTERVIEW: nhân vật và nội dung hư cấu, dựa trên tín hiệu từ dữ liệu public.

# INT-08: Beatriz Martins, Seller Success Manager

## Metadata

- **Interview ID:** INT-08 | **Stakeholder:** SH-08 | **Ngày:** 2027-01-13 | **Thời lượng:** 40 phút | **Người phỏng vấn:** Lead BA
- **Mục tiêu (ELP-001):** EO-1, EO-2
- **Dữ liệu BA mang theo (dữ liệu public thật):** tỷ lệ trễ theo thời điểm seller giao cho carrier (src: `deliverables/02-stakeholders/signals/late_pct_by_seller_handover.csv`), % mặt hàng giao cho carrier sau hạn seller (src: `signals/seller_handover_after_deadline.csv`)

## Interview Summary

**Q1. Seller tương tác với Atlas như thế nào về giao hàng?**
A. Seller đóng gói và giao cho carrier hoặc hub. Họ thấy trạng thái muộn hoặc không thấy. Họ chỉ nhận thông báo khi có khiếu nại.

**Q2. Bạn thấy seller bàn giao hàng cho carrier đúng hạn hay trễ như thế nào trong thực tế?**
A. Có một phần đáng kể giao muộn, nhất là seller nhỏ gom hàng theo ngày. (BA cho xem sau đó dữ liệu public thật: 9.35% trên 111,456 mặt hàng bàn giao sau hạn của seller, src: `seller_handover_after_deadline.csv`.) Con số này nằm trong khoảng tôi nghĩ, nhưng tôi không có thống kê riêng để so.

**Q3. BA thấy đơn có seller giao muộn trễ nhiều hơn rõ rệt. Bạn giải thích điều đó thế nào?**
A. BA cho xem: đơn seller giao muộn trễ 20.82% (8,711 đơn) so với 5.38% khi đúng hạn (87,758 đơn) (src: `late_pct_by_seller_handover.csv`). **Tôi không đồng ý rằng seller là nguyên nhân chính.** Seller giao muộn thường vì hàng hết, hàng cồng kềnh hoặc marketplace chuyển đơn muộn; chúng tôi phải kiểm tra đó có phải là đơn khó từ đầu không. Tôi lo bị đổ lỗi cho seller trước khi hiểu nguyên nhân.

**Q4. Điều này nói gì về chỗ cần cảnh báo?**
A. Một phần trễ có thể thấy trước ngay khi hạn của seller trôi qua mà chưa có sự kiện nhận hàng. Đó là tín hiệu sớm không cần chờ carrier.

**Q5. Bạn sẽ làm gì khi nhận cảnh báo như vậy?**
A. Nhắn seller nhắc, và với seller hay chậm, thêm vào kế hoạch cải thiện. Nhưng tôi cần danh sách ngắn, không phải danh sách cả trăm seller mỗi ngày.

**Q6. Seller có chấp nhận bị chấm điểm không?**
A. Nếu minh bạch và có khả năng giải trình thì có. Seller nhỏ sẽ phản đối nếu bị phạt tự động.

**Q7. Dữ liệu seller nào bạn muốn thấy?**
A. Tỷ lệ giao đúng hạn cho carrier, thời gian đóng gói trung vị, và số đơn mỗi tuần.

**Q8. Đơn có nhiều seller thì sao?**
A. Đó là trường hợp khó nhất cho khách vì mỗi seller giao riêng và khách thường chỉ thấy một mã đơn. Dữ liệu public có 1,278 đơn như vậy (src: `signals/multi_seller_orders.csv`), không nhiều nhưng khiếu nại thường nặng.

## Key Findings

- 9.35% mặt hàng được seller giao cho carrier sau hạn seller; những đơn này trễ 20.82% so với 5.38% khi đúng hạn (dữ liệu public thật) (→ F-16).
- Một phần trễ có thể dự báo từ tín hiệu sớm phía seller, trước khi carrier có sự kiện (→ F-16, F-01).
- Seller chấp nhận chấm điểm nếu minh bạch; phạt tự động sẽ gây phản đối (→ F-09 tương tự quan hệ carrier).
- Đơn nhiều seller cần hiển thị gộp cho khách (→ F-08, OQ-05).

## Follow-ups

- Kiểm chứng lại tương quan seller-handover và trễ theo từng bang, loại trừ nhiễu vùng (T07).
- Định nghĩa danh sách seller cần nhắc mỗi ngày với giới hạn độ dài (T09).
- Xác nhận với IT nguồn dữ liệu hạn giao cho carrier của seller trong hệ thống Atlas.

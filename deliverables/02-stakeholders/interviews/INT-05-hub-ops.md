---
id: INT-05
title: Interview INT-05 – Hub Operations Manager (SIMULATED)
version: 1.0
status: Draft
author: Lead BA
date: 2027-01-12
related: [ELP-001, STK-001]
---

> SIMULATED INTERVIEW: nhân vật và nội dung hư cấu, dựa trên tín hiệu từ dữ liệu public.

# INT-05: Paulo Mendes, Hub Operations Manager (hub SP)

## Metadata

- **Interview ID:** INT-05 | **Stakeholder:** SH-03 | **Ngày:** 2027-01-12 | **Thời lượng:** 45 phút | **Người phỏng vấn:** Lead BA
- **Mục tiêu (ELP-001):** EO-2, EO-3
- **Dữ liệu BA mang theo:** nguồn sự kiện và trễ phát hiện exception (SIMULATED, src: `deliverables/02-stakeholders/signals/event_source_mix.csv`, `signals/detection_lag_summary.csv`, `signals/exception_detection_lag.csv`), cross-hub (src: `signals/cross_hub_share.csv`)

## Interview Summary

**Q1. Một ca làm việc của bạn bắt đầu thế nào?**
A. Tôi in danh sách lô trong hub, rồi đi dọc khu vực chờ xem lô nào bị kẹt. Không có công cụ nào cho tôi biết lô nào sắp quá hạn.

**Q2. Hãy kể về lần gần nhất bạn phát hiện một lô giao thất bại hoặc thất lạc: bằng cách nào và sau bao lâu?**
A. Thường là khi carrier gọi hoặc khách gọi CS rồi CS nhắn lại, thường sau nửa ngày đến một ngày. (BA cho xem sau đó dữ liệu giả lập: 32.64% exception, không tính thất lạc, được phát hiện sau hơn 24 giờ, p90 44.58 giờ, SIMULATED, src: `detection_lag_summary.csv`.) Với tôi con số khớp ca ngày, nhưng ca đêm và cuối tuần chắc chắn tệ hơn, nên có thể trung bình che mất điều đó.

**Q3. Với hàng thất lạc thì sao?**
A. Tệ hơn. Trung vị 30.58 giờ và 59.62% quá 24 giờ (SIMULATED, src: `exception_detection_lag.csv`). Thất lạc thường chỉ rõ khi kiểm kho cuối ngày.

**Q4. Sự kiện của bạn vào hệ thống bằng cách nào?**
A. Quét tại hub chiếm hơn một nửa (51.45%), carrier API 38.20%, và còn lại 10.35% nhập tay (SIMULATED, src: `event_source_mix.csv`). Nhập tay xảy ra khi hệ thống của carrier không đồng bộ. Đó là nơi lỗi và chậm trễ xuất hiện.

**Q5. Bạn nghĩ gì khi CS muốn báo khách mọi đơn có thể trễ?**
A. Tôi lo cảnh báo thừa. Nếu hệ thống gửi 200 cảnh báo mỗi ngày mà 150 cái sai, đội sẽ ngừng đọc chúng. Chúng tôi đã có kinh nghiệm với báo cáo email bị bỏ qua.

**Q6. Ngưỡng nào bạn chấp nhận được?**
A. Cảnh báo cho tôi nên chỉ chứa lô cần hành động trong ca này và phải có người phụ trách rõ ràng. Cảnh báo cho khách có thể rộng hơn nhưng phải qua bước duyệt của tôi lúc đầu.

**Q7. Bạn làm gì khi tìm được lô bị kẹt?**
A. Chuyển ưu tiên lên chuyến kế tiếp hoặc đổi carrier giữa chặng. Nhưng tôi không có thẩm quyền đổi carrier mà không hỏi Fernanda.

**Q8. 61.91% shipment qua line-haul giữa hai hub khác nhau (SIMULATED, src: `cross_hub_share.csv`). Đây có phải điểm hay gặp sự cố?**
A. Có. Chuyển giữa hai hub là chỗ lô nằm chờ lâu nhất vì phải đợi đủ chuyến.

**Q9. Ở đỉnh thì sao?**
A. Hub SP quá tải sau khuyến mãi lớn. Chúng tôi thuê thêm người tạm thời, nhưng sự kiện vẫn nhập chậm. Hôm đó hàng đợi exception cũng lớn nhất.

**Q10. Điều gì khiến bạn chấp nhận công cụ mới?**
A. Nó phải nhanh hơn bản in giấy và không bắt tôi nhập thêm trường.

## Key Findings

- Exception được phát hiện muộn, thường nhờ carrier hoặc khách báo (SIMULATED) (→ F-04).
- Một phần sự kiện nhập tay ở hub, nguồn lỗi và chậm (→ F-08).
- Vận hành lo cảnh báo thừa: mâu thuẫn với CS (→ F-07, Conflict C-01, Q5-Q6).
- Điểm yếu nằm ở chuyển hub và ở đỉnh tải (→ F-10, F-14).
- Công cụ phải không thêm việc nhập liệu (→ F-12 ràng buộc dùng).

## Follow-ups

- Thử cảnh báo hai tầng (nội bộ vs khách) bằng wireframe ở sprint 3 và thử thật ở sprint 5 (build 2, SLA flag và notification, theo gantt của CHARTER-001).
- Xác nhận ai có thẩm quyền đổi carrier giữa chặng (RACI).
- Đo lại tỷ lệ nhập tay thực tế ở hub SP.

---
id: INT-01
title: Interview INT-01 – COO (SIMULATED)
version: 1.0
status: Draft
author: Lead BA
date: 2027-01-08
related: [ELP-001, STK-001]
---

> SIMULATED INTERVIEW: nhân vật và nội dung hư cấu, dựa trên tín hiệu từ dữ liệu public.

# INT-01: Ricardo Alves, COO (Sponsor)

## Metadata

- **Interview ID:** INT-01 | **Stakeholder:** SH-01 | **Ngày:** 2027-01-08 | **Thời lượng:** 45 phút | **Người phỏng vấn:** Lead BA
- **Mục tiêu (ELP-001):** EO-1, EO-4, EO-5
- **Dữ liệu BA mang theo:** late_by_month.csv (src: `deliverables/00-project/cost_outputs/late_by_month.csv`), delivered_lead_times.csv (src: `deliverables/01-data/profile_outputs/delivered_lead_times.csv`)

## Interview Summary

**Q1. Bạn biết về một đợt giao trễ gần đây bằng cách nào?**
A. Thường qua email leo thang từ marketplace client, khi họ đã nhận phàn nàn. Tôi không thấy nó trước khi nó thành vấn đề.

**Q2. Mô tả mức độ nghiêm trọng của các đợt trễ.**
A. Trung bình không tệ, nhưng có tháng rất xấu. BA cho tôi xem: 2018-02 trễ 14.13% và 2018-03 trễ 18.96% (src: `late_by_month.csv`), trong khi tháng thường chỉ vài phần trăm. Đúng, đó là loại tháng làm tôi mất ngủ.

**Q3. Điều gì khiến các tháng đó xấu?**
A. Sản lượng tăng đột ngột và một vài lane bị nghẽn, nhưng tôi không có bằng chứng chi tiết. Đội vận hành nói "carrier quá tải", carrier nói "kho giao muộn". Cần dữ liệu để biết ai đúng.

**Q4. Thành công của dự án trông như thế nào sau 6 tháng?**
A. Không có tháng nào mà marketplace gọi tôi vì trễ nặng. Tôi thích một con số tổng: tỷ lệ giao đúng hạn, trên một màn hình, mỗi sáng.

**Q5. Khi nói về ngày hứa giao cho khách, bạn quyết định và đánh giá nó như thế nào?**
A. Ngày hứa là quyết định kinh doanh với marketplace, không chỉ của vận tải. (BA cho xem sau đó: trung vị ngày hứa 23.23 ngày so với giao thực 10.22 ngày, src: `delivered_lead_times.csv`.) **Tôi không đồng ý với cách đọc "đệm quá lớn".** Trung vị toàn quốc không nói gì về Northeast, nơi đuôi phân phối dài hơn nhiều; nếu rút ngắn theo trung vị thì tôi chắc chắn tỷ lệ trễ ở các vùng đó sẽ nổ tung. Tôi chỉ muốn xem phân bố theo lane trước khi bàn đến việc đổi biên.

**Q6. Bạn đánh đổi thế nào giữa chi phí và độ nhanh phát hiện?**
A. Tôi chấp nhận trả cho phát hiện sớm nếu nó cắt được các tháng tệ. Nhưng Marcos sẽ đòi số liệu, nên đừng hứa quá.

**Q7. Phản ứng của bạn với việc business case chưa hòa vốn chỉ bằng tiết kiệm trực tiếp?**
A. BA nêu net 3 năm của phương án tự xây là âm ở kịch bản base (src: `deliverables/00-project/business-case.md`). Tôi cần cổng go/no-go ở tuần 6 và điều kiện rõ ràng. Giá trị giữ hợp đồng với client có thể lớn hơn tiền ticket, nhưng tôi không lượng hóa được.

**Q8. Hợp đồng với marketplace có phạt khi trễ không?**
A. Có điều khoản, nhưng tôi không nhớ mức. Hỏi Marcos.

**Q9. Rủi ro nào bạn lo nhất?**
A. Đội vận hành không dùng công cụ, và dự án trượt sang việc khác như tối ưu tuyến.

**Q10. Ai nên ký BRD?**
A. Tôi ký, Fernanda review nội dung nghiệp vụ.

## Key Findings

- Nhà điều hành biết về trễ **muộn**, qua leo thang từ client (→ F-01).
- Vấn đề chủ yếu ở **các tháng đột biến**, khớp dữ liệu (→ F-02).
- Ngày hứa hẹn dài hơn thực tế rất nhiều và là quyết định kinh doanh (→ F-13).
- COO muốn một KPI tổng duy nhất mỗi sáng (→ F-15, xung đột với nhu cầu theo lane của SH-02).
- Có điều khoản phạt SLA nhưng chưa rõ mức (→ F-06, Open Question OQ-01).

## Follow-ups

- Xác nhận mức phạt SLA với Finance (SH-06).
- Gửi COO bản dựng thử KPI tổng một trang sau sprint 2.
- Hỏi Fernanda về ai quyết định biên hứa hẹn theo lane.

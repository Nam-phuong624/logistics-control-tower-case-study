---
id: INT-04
title: Interview INT-04 – Carrier Relationship Manager (SIMULATED)
version: 1.0
status: Draft
author: Lead BA
date: 2027-01-11
related: [ELP-001, STK-001]
---

> SIMULATED INTERVIEW: nhân vật và nội dung hư cấu, dựa trên tín hiệu từ dữ liệu public.

# INT-04: Juliana Rocha, Carrier Relationship Manager

## Metadata

- **Interview ID:** INT-04 | **Stakeholder:** SH-04 | **Ngày:** 2027-01-11 | **Thời lượng:** 50 phút | **Người phỏng vấn:** Lead BA
- **Mục tiêu (ELP-001):** EO-2, EO-3
- **Dữ liệu BA mang theo:** tỷ lệ trễ theo carrier (SIMULATED, pattern cố ý, src: `deliverables/02-stakeholders/signals/late_pct_by_carrier_synthetic.csv`), % sự kiện last-mile nhập tay theo carrier (SIMULATED, src: `signals/last_mile_manual_by_carrier.csv`)

## Interview Summary

**Q1. Dữ liệu trạng thái bạn nhận từ mỗi carrier có dạng gì?**
A. Không giống nhau. Hai carrier có API, hai gửi file CSV hằng ngày, một chỉ gửi email và gọi điện. Mỗi nơi dùng mã trạng thái riêng.

**Q2. Bạn đánh giá hiệu suất carrier ra sao hiện nay?**
A. Bảng tính tôi tự tổng hợp mỗi tháng từ email và file. Mất vài ngày và luôn có tranh cãi về số liệu.

**Q3. BA cho thấy dữ liệu giả lập: Delta Norte 12.91% trễ, Cruzeiro Log 4.04% (SIMULATED, src: `late_pct_by_carrier_synthetic.csv`). Bạn nghĩ gì?**
A. Đây là loại con số làm tôi lo. Delta Norte phục vụ Northeast và Northern, vùng khó nhất. So sánh với Cruzeiro Log chủ yếu ở phía Nam là không công bằng. Phải so sánh trong cùng bang.

**Q4. Gần nhất bạn xử lý tranh chấp SLA thế nào?**
A. Carrier phản đối số liệu của chúng tôi, nói hàng bị giữ ở hub của Atlas. Không ai có dòng thời gian chung nên cuối cùng tôi thỏa hiệp.

**Q5. Một dòng thời gian chung giúp gì?**
A. Rất nhiều: ai giữ hàng bao lâu. Nhưng nó cũng có thể lộ ra rằng đôi khi lỗi nằm ở hub của chúng ta.

**Q6. Bạn nghĩ gì về việc Finance muốn phạt carrier?**
A. Nếu phạt theo bảng xếp hạng thô, carrier sẽ ngừng chia sẻ dữ liệu và thái độ hợp tác biến mất. Tôi muốn phạt chỉ khi có bằng chứng dòng thời gian và theo ngưỡng thỏa thuận.

**Q7. Carrier có sẵn sàng đẩy sự kiện thường xuyên hơn không?**
A. Có, nếu định dạng đơn giản và chúng tôi giảm yêu cầu báo cáo thủ công. Họ sẽ phản đối nếu chúng ta thêm việc.

**Q8. Bạn biết gì về cách từng carrier đẩy sự kiện giao hàng chặng cuối, và có carrier nào phụ thuộc nhập tay không?**
A. Carrier nhỏ hơn thường không có API và nhân viên nhập tay trên portal. (Sau đó BA cho xem dữ liệu giả lập: 50.28% sự kiện last-mile của Delta Norte là MANUAL, SIMULATED, src: `last_mile_manual_by_carrier.csv`.) Hướng này khớp với kinh nghiệm của tôi, nhưng tôi không thể xác nhận con số cụ thể 50%; tôi phải hỏi lại Delta Norte.

**Q9. Bạn cần gì từ scorecard?**
A. Chỉ số theo carrier và theo bang, kèm số mẫu, và quy tắc công bằng cho vùng khó. Có cơ chế carrier xem và phản hồi trước khi áp dụng chế tài.

**Q10. Nếu phase 1 chỉ phủ vài carrier, bạn thấy có vấn đề gì không?**
A. Có. Scorecard chỉ có nghĩa nếu so sánh được tất cả. Carrier vắng mặt sẽ thành chỗ trốn, và Delta Norte là carrier phục vụ Northeast, nơi vấn đề nặng nhất, nên tôi cần họ có mặt từ đầu, kể cả khi họ chỉ nhập tay trên một biểu mẫu chuẩn hóa.

## Key Findings

- Định dạng và mức độ trưởng thành dữ liệu rất khác nhau giữa 5 carrier (→ F-08).
- Scorecard phải so sánh trong cùng bang để công bằng (→ F-09).
- Chế tài phạt theo bảng xếp hạng thô sẽ phá vỡ quan hệ và chia sẻ dữ liệu (→ F-09, Conflict C-02).
- Cần phủ cả 5 carrier từ phase 1, đặc biệt Delta Norte vùng Northeast, kể cả bằng nhập tay chuẩn hóa (Q10 → C-03).
- Dòng thời gian chung có thể lộ lỗi của hub Atlas, không chỉ carrier (→ F-01).

## Follow-ups

- Lập bảng định dạng trạng thái của từng carrier (kết hợp IT).
- Định nghĩa ngưỡng và quy trình phản hồi carrier trước khi phạt (với Finance).
- Kiểm chứng tỷ lệ nhập tay thật cho từng carrier.

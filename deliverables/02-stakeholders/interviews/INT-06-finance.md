---
id: INT-06
title: Interview INT-06 – Finance Controller (SIMULATED)
version: 1.0
status: Draft
author: Lead BA
date: 2027-01-12
related: [ELP-001, STK-001]
---

> SIMULATED INTERVIEW: nhân vật và nội dung hư cấu, dựa trên tín hiệu từ dữ liệu public.

# INT-06: Marcos Lima, Finance Controller

## Metadata

- **Interview ID:** INT-06 | **Stakeholder:** SH-06 | **Ngày:** 2027-01-12 | **Thời lượng:** 40 phút | **Người phỏng vấn:** Lead BA
- **Mục tiêu (ELP-001):** EO-4, EO-5
- **Dữ liệu BA mang theo:** business case (src: `deliverables/00-project/business-case.md`, `deliverables/00-project/cost_outputs/benefit_scenario.csv`, `breakeven.csv`), tỷ lệ trễ theo carrier (SIMULATED, src: `deliverables/02-stakeholders/signals/late_pct_by_carrier_synthetic.csv`)

## Interview Summary

**Q1. Chi phí của giao trễ được ghi nhận ở đâu trong sổ sách?**
A. Rải rác: chi phí CS ở một trung tâm chi phí, tiền hoàn ở một dòng khác, phạt SLA từ marketplace là khoản giảm trừ doanh thu. Không ai cộng chúng lại.

**Q2. Business case của BA ước tính chi phí mô phỏng hằng năm R$156,286.62, trong đó R$95,116.62 chưa tính phạt SLA (SIMULATED, src: `cost_of_problem.csv`). Bạn đánh giá thế nào?**
A. Cấu trúc hợp lý. Phần phạt SLA là giả định lớn nhất, tôi cần số thực từ hợp đồng. Hãy giữ hai phiên bản như BA đã làm.

**Q3. Bạn nhìn khoản lợi ích hằng năm và ngưỡng hòa vốn trong business case như thế nào?**
A. BA trình bày lợi ích base R$47,618.90 mỗi năm và break-even chi phí xây tối đa R$102,856.70 trong 3 năm (SIMULATED, src: `benefit_scenario.csv`, `breakeven.csv`). **Tôi cho rằng kịch bản base lạc quan.** Nó dựa trên giả định chi phí mỗi ticket và tỷ lệ thu lợi mà chưa ai kiểm chứng; tôi sẽ dùng kịch bản low làm cơ sở quyết định. Tôi chỉ duyệt nếu phương án nằm dưới ngưỡng ở kịch bản thấp, và cần cổng go/no-go ở tuần 6. Phương án rẻ hơn (B) an toàn hơn cho dòng tiền.

**Q4. Về carrier: bạn muốn xử lý thế nào khi carrier trễ nhiều?**
A. Phạt theo hợp đồng. Hiện chúng tôi không thu phạt vì không có bằng chứng. Nếu Control Tower cho dòng thời gian, tôi muốn dùng nó để khấu trừ vào hóa đơn. Đó là tiền thật.

**Q5. Juliana lo rằng phạt sẽ phá quan hệ carrier. Bạn nghĩ gì?**
A. Tôi hiểu, nhưng nếu không có hậu quả thì carrier không đổi hành vi. Có thể thỏa hiệp bằng giai đoạn cảnh báo trước, rồi mới phạt, miễn là có mốc thời gian rõ.

**Q6. Bạn sẽ cần thông tin gì trước khi quyết định xử lý một carrier có tỷ lệ trễ cao?**
A. Tôi cần biết phần trễ do carrier gây ra sau khi hiệu chỉnh theo vùng phục vụ và theo thời gian hub giữ hàng, trước khi nghĩ đến phạt. (BA minh họa bằng dữ liệu giả lập: Delta Norte trễ 12.91%, SIMULATED, src: `late_pct_by_carrier_synthetic.csv`.) Tôi không muốn phạt nhầm, và con số thô này chưa đủ để tôi hành động.

**Q7. Chi phí vận hành công cụ nào bạn cần thấy?**
A. Tổng chi phí 3 năm, gồm hạ tầng, giấy phép và nhân công bảo trì. Không chỉ chi phí xây.

**Q8. Cái gì khiến bạn dừng dự án ở tuần 6?**
A. Nếu dữ liệu chứng minh phần lớn trễ không phát hiện sớm được, vì khi đó lợi ích phòng ngừa thấp.

**Q9. Bạn có đo được giá trị giữ hợp đồng client không?**
A. Không trực tiếp. Hãy để nó là lợi ích định tính.

## Key Findings

- Chi phí trễ phân tán, chưa được cộng gộp (→ F-06).
- Finance muốn phạt carrier bằng bằng chứng dòng thời gian; chặn bởi quan hệ carrier (→ F-09, Conflict C-02).
- Phạt SLA marketplace là giả định lớn nhất trong business case, cần số hợp đồng (→ F-06, OQ-01).
- Điều kiện dừng: nếu phát hiện sớm không khả thi thì lợi ích thấp (→ F-04).

## Follow-ups

- Lấy hợp đồng marketplace để xác nhận mức phạt SLA.
- Mở rộng business case sang tổng chi phí sở hữu 3 năm (T08/T11).
- Họp Finance + Carrier Manager về quy trình phạt có giai đoạn cảnh báo.

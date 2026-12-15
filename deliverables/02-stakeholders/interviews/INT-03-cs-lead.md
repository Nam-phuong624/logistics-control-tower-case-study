---
id: INT-03
title: Interview INT-03 – Customer Service Lead (SIMULATED)
version: 1.0
status: Draft
author: Lead BA
date: 2027-01-11
related: [ELP-001, STK-001]
---

> SIMULATED INTERVIEW: nhân vật và nội dung hư cấu, dựa trên tín hiệu từ dữ liệu public.

# INT-03: Camila Souza, Customer Service Lead

## Metadata

- **Interview ID:** INT-03 | **Stakeholder:** SH-05 | **Ngày:** 2027-01-11 | **Thời lượng:** 50 phút | **Người phỏng vấn:** Lead BA
- **Mục tiêu (ELP-001):** EO-2, EO-3
- **Dữ liệu BA mang theo:** ticket mix và WISMO/100 đơn (SIMULATED, src: `deliverables/02-stakeholders/signals/ticket_mix.csv`, `signals/tickets_per_100_orders.csv`), review theo trễ (src: `deliverables/01-data/profile_outputs/review_by_lateness.csv`)

## Interview Summary

**Q1. Hãy kể về cuộc gọi WISMO gần nhất.**
A. Khách hỏi đơn ở đâu. Tôi mở hệ thống ticket, rồi portal của carrier, rồi nhóm chat với hub, đôi khi gọi carrier. Mất 8 đến 10 phút cho một câu hỏi.

**Q2. WISMO chiếm bao nhiêu trong công việc?**
A. Rất nhiều. Dữ liệu giả lập BA đưa ra: WISMO là 60.64% ticket và 5.89 ticket WISMO trên 100 đơn (SIMULATED, src: `ticket_mix.csv`, `tickets_per_100_orders.csv`). Cảm giác của đội tôi còn cao hơn lúc đỉnh.

**Q3. Bạn muốn chủ động liên hệ khách khi nào?**
A. Ngay khi biết đơn sẽ trễ. Khách chịu được chậm nếu được báo, không chịu được im lặng. Tôi muốn báo mọi đơn dự kiến trễ hơn ngày hứa.

**Q4. Điều gì khiến bạn không báo khách ngay hiện nay?**
A. Tôi không biết. Chỉ khi carrier báo hoặc khách gọi. Và đội vận hành đã nhắc tôi đừng báo bừa vì họ chưa chắc chắn.

**Q5. Hãy kể về một lần khách bị báo trễ muộn hoặc không được báo. Chuyện gì xảy ra sau đó?**
A. Thường khách để lại đánh giá xấu. (Sau câu trả lời, BA cho xem: điểm review đơn trễ 2.27 so với 4.29 đơn đúng hạn, src: `review_by_lateness.csv`.) Tôi thà báo dư còn hơn thiếu, nhưng tôi biết đội vận hành sẽ phản đối vì cảnh báo thừa. Nói thật, tôi chưa có số liệu về bao nhiêu thông báo dư là quá nhiều.

**Q6. Nếu một đơn chỉ có 30% khả năng trễ, bạn vẫn muốn báo?**
A. Chưa chắc. Có thể báo "đơn có thể chậm" thay vì "đơn sẽ trễ". Cần thống nhất cách diễn đạt.

**Q7. Kênh nào để thông báo khách?**
A. Email và tin nhắn trong marketplace; điện thoại cho đơn giá trị cao. Cần xem LGPD với IT.

**Q8. Bạn cần gì từ Control Tower?**
A. Một màn hình tra cứu có lịch sử sự kiện, trạng thái rõ ràng bằng ngôn ngữ khách hiểu, và nút gửi thông báo mẫu.

**Q9. Dữ liệu nào để đo thành công?**
A. Số ticket WISMO trên 100 đơn và thời gian xử lý một ticket.

## Key Findings

- Trả lời một ticket WISMO mất vài công cụ và nhiều phút; thiếu nguồn sự thật duy nhất (→ F-01).
- WISMO là loại ticket lớn nhất (SIMULATED) (→ F-05).
- CS muốn báo mọi đơn dự kiến trễ, mâu thuẫn với lo ngại cảnh báo thừa của vận hành (→ F-07, Conflict C-01).
- Cần ngôn ngữ thông báo xác suất và chính sách LGPD (→ F-11).

## Follow-ups

- Soạn mẫu thông báo "có thể chậm" và "chắc chắn chậm" để thử với CS và Hub Ops.
- Xin dữ liệu ticket thật (thời gian xử lý, kênh) để thay giả định D-009.
- Họp ba bên CS, Hub Ops, IT về ngưỡng cảnh báo.

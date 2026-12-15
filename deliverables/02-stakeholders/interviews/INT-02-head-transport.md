---
id: INT-02
title: Interview INT-02 – Head of Transportation (SIMULATED)
version: 1.0
status: Draft
author: Lead BA
date: 2027-01-08
related: [ELP-001, STK-001]
---

> SIMULATED INTERVIEW: nhân vật và nội dung hư cấu, dựa trên tín hiệu từ dữ liệu public.

# INT-02: Fernanda Costa, Head of Transportation

## Metadata

- **Interview ID:** INT-02 | **Stakeholder:** SH-02 | **Ngày:** 2027-01-08 | **Thời lượng:** 50 phút | **Người phỏng vấn:** Lead BA
- **Mục tiêu (ELP-001):** EO-1, EO-2, EO-3
- **Dữ liệu BA mang theo:** tỷ lệ trễ theo bang giai đoạn 2018-01..08 (src: `deliverables/02-stakeholders/signals/late_pct_by_state_window.csv`), hub share (src: `signals/origin_hub_share.csv`, `signals/cross_hub_share.csv`)

## Interview Summary

**Q1. Bạn quyết định ngày hứa hẹn cho từng lane như thế nào?**
A. Dựa trên lịch sử trung vị cộng biên an toàn theo vùng. Chúng tôi cố tình đệm vì không muốn bị phạt. Đệm càng lớn, trễ càng ít.

**Q2. Dữ liệu cho thấy ngày hứa trung vị 23.23 ngày so với giao thực tế 10.22 ngày. Bạn nghĩ gì?**
A. Con số này đúng với trực giác của tôi. Nhưng đệm lớn cũng làm giảm sức hấp dẫn của marketplace. Đây là chỗ cần cân nhắc: giảm đệm thì tỷ lệ trễ tăng, trừ khi có visibility tốt hơn.

**Q3. Lane nào là vấn đề lớn nhất?**
A. Northeast. Tôi thấy BA liệt kê: MA 19.94%, CE 19.12%, BA 14.08%, PE 9.98% trong 2018-01..08 (bang ≥ 300 đơn; src: `late_pct_by_state_window.csv`). Tôi ngạc nhiên là RJ cũng 13.73%, tôi nghĩ RJ ổn hơn.

**Q4. Điều gì xảy ra ở các lane đó khi cao điểm?**
A. Carrier phục vụ vùng đó ít, năng lực không co giãn. Một carrier chính ở Northeast và carrier toàn quốc làm dự phòng. Khi đỉnh đến, hàng chờ ở hub.

**Q5. Hub nào là điểm nghẽn?**
A. SP. BA cho biết 70.03% shipment xuất phát từ SP và 61.91% phải qua line-haul giữa hai hub khác nhau (SIMULATED, src: `origin_hub_share.csv`, `cross_hub_share.csv`). Đúng như tôi biết: mọi thứ chảy qua SP.

**Q6. Bạn cần xem dữ liệu nào mỗi ngày mà hiện chưa có?**
A. Lô nào sắp quá hạn theo lane, và lô nào đang nằm chờ ở hub quá lâu. Hiện tôi chỉ có báo cáo cuối ngày.

**Q7. Bạn có muốn một KPI tổng như COO không?**
A. COO thích một con số. Tôi cần theo lane và theo carrier, vì tổng thể che mất vấn đề. Hai thứ này không mâu thuẫn nếu thiết kế dashboard hai tầng.

**Q8. Bạn nghĩ gì về scorecard carrier công khai?**
A. Tôi ủng hộ, miễn là so sánh trong cùng vùng. Juliana sẽ lo về quan hệ.

**Q9. Ưu tiên giữa phát hiện sớm và hàng đợi exception?**
A. Phát hiện sớm trước. Nếu không biết sớm thì có hàng đợi cũng vô ích.

**Q10. Nếu phase 1 chỉ có một phần carrier trên Control Tower, bạn nghĩ thế nào?**
A. Tôi cần carrier phục vụ Northeast có mặt từ phase 1. Nếu phase 1 chỉ có carrier miền Nam, tôi sẽ không thấy được vùng tôi lo nhất và dự án mất ý nghĩa đối với tôi.

## Key Findings

- Ngày hứa được đệm cố ý để tránh phạt (→ F-13).
- Northeast và một số bang (MA, CE) trễ nhiều; RJ cũng cao trong giai đoạn này (→ F-03).
- SP là điểm tập trung: 70.03% shipment xuất phát từ SP (→ F-10).
- Cần dashboard hai tầng: tổng cho COO và theo lane cho vận tải (→ F-15).
- Cần carrier Northeast trong phase 1 (Q10 → C-03).
- Năng lực carrier Northeast không co giãn ở đỉnh (→ F-14).

## Follow-ups

- Xin dữ liệu chính sách đệm hứa hẹn theo lane.
- Kiểm chứng RJ 13.73% giai đoạn 2018-01..08: do tháng đột biến nào (T07).
- Họp với Juliana về nguyên tắc so sánh carrier cùng vùng.

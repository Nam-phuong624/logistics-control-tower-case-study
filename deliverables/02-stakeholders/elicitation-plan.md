---
id: ELP-001
title: Elicitation Plan
version: 1.0
status: Draft
author: Lead BA
date: 2027-01-05
related: [STK-001, RACI-001, CHARTER-001, DATA-PROFILE-001]
---

## Elicitation Objectives

| ID | Mục tiêu elicitation | Liên kết | Kết quả mong đợi |
|---|---|---|---|
| EO-1 | Hiểu nguyên nhân các tháng giao trễ đột biến và cách đội vận hành phát hiện, xử lý hiện nay | G-01 (cắt tháng đột biến) | Danh sách điểm đau và nguyên nhân giả thuyết để kiểm chứng ở T06–T07 |
| EO-2 | Xác định khoảng trống visibility giữa carrier, hub và customer service | G-03, G-04 | Yêu cầu về timeline hợp nhất, nguồn dữ liệu và định dạng |
| EO-3 | Làm rõ chính sách và mâu thuẫn quan điểm: thông báo khách, phạt carrier, ngưỡng cảnh báo | G-03, G-04 | Danh sách xung đột và đề xuất xử lý |
| EO-4 | Xác nhận ràng buộc kỹ thuật, tài chính và pháp lý (tích hợp, LGPD, ngân sách) | Constraints trong charter | Điều kiện khả thi cho cổng go/no-go tuần 6 |
| EO-5 | Xác nhận giả định SIMULATED của business case (phạt SLA, đơn giá ticket) | D-009, D-010, D-022 | Giá trị thay thế hoặc xác nhận |

## Techniques

| Kỹ thuật | Dùng cho | Lý do chọn | Stakeholder |
|---|---|---|---|
| Phỏng vấn 1:1 bán cấu trúc | EO-1..EO-5 | Quan điểm và mâu thuẫn cá nhân cần được nói riêng; cho phép hỏi sâu | SH-01..SH-08 |
| Workshop exception (sau phỏng vấn) | EO-3 | Giải quyết mâu thuẫn giữa CS, Hub Ops và Carrier Manager trước mặt nhau | SH-03, SH-04, SH-05, SH-07 |
| Job shadowing | EO-1, EO-2 | Quan sát công việc thật tại hub SP: nơi 70.03% shipment xuất phát (SIMULATED, src: `signals/origin_hub_share.csv`) | SH-03, Control Tower Operator |
| Phân tích tài liệu | EO-1 | Dữ liệu Olist và báo cáo T01/T02 cho biết vấn đề nằm ở đỉnh | Tài liệu có sẵn |
| Phân tích dữ liệu | EO-1, EO-2 | Kiểm chứng phát biểu của stakeholder (đánh dấu Y ở bảng finding) | Data Analyst (SH-09) |
| Khảo sát ngắn | EO-2 | Đo mức độ sử dụng công cụ và nỗi đau của nhóm Operator và CS (nhiều người, ít thời gian) | Nhóm Operator, CS agent |

Lý do không dùng quan sát khách hàng trực tiếp: end customer chỉ được đại diện qua dữ liệu review (SH-11).

## Schedule

Thực hiện trong Sprint 1 và đầu Sprint 2 (khớp gantt trong charter).

```mermaid
gantt
    title Lịch elicitation (Sprint 1 và đầu Sprint 2)
    dateFormat  YYYY-MM-DD
    axisFormat  %d/%m
    section Chuẩn bị
    Stakeholder register, RACI, personas     :a1, 2027-01-04, 2d
    Question bank và lịch phỏng vấn          :a2, after a1, 2d
    section Phỏng vấn
    INT-01 COO và INT-02 Head of Transport   :b1, 2027-01-08, 1d
    INT-03 CS Lead và INT-04 Carrier Manager :b2, 2027-01-11, 1d
    INT-05 Hub Ops và INT-06 Finance         :b3, 2027-01-12, 1d
    INT-07 IT Lead và INT-08 Seller Success  :b4, 2027-01-13, 1d
    section Quan sát và tổng hợp
    Tổng hợp sơ bộ ELS-001                   :c0, 2027-01-14, 1d
    Job shadowing hub SP                     :c1, 2027-01-18, 2d
    Tổng hợp finding và conflict lần 2       :c2, after c1, 2d
    Workshop exception                       :c3, after c2, 1d
```

## Question Bank

Nguyên tắc: câu hỏi mở, không dẫn dắt, hỏi về hành vi và ví dụ gần nhất ("Hãy kể về lần gần nhất..."). Ghi âm với sự đồng ý; ghi chú theo mẫu (metadata, 8–12 cặp hỏi đáp, Key Findings, Follow-ups).

### Bias Risks và cách xử lý

| Rủi ro | Biểu hiện | Cách xử lý trong kế hoạch |
|---|---|---|
| Anchoring (neo số liệu) | BA đưa số trước thì người được hỏi chỉ xác nhận hoặc điều chỉnh quanh con số | **Hỏi hành vi trước, cho xem số sau.** Ghi "BA cho xem sau đó" trong ghi chú phỏng vấn để tách câu trả lời trước và sau khi thấy số |
| Confirmation bias (thiên lệch xác nhận) | BA chỉ chọn câu trả lời khớp giả thuyết | Mỗi buổi ghi ít nhất một điểm bất đồng hoặc bất ngờ; ELS-001 liệt kê các điểm bất đồng |
| Câu hỏi đóng, dẫn dắt | "Có đúng không?", "Bạn có đồng ý rằng...?" | Dùng "Hãy kể về lần gần nhất", "Bạn giải thích điều đó thế nào?"; rà câu hỏi trước khi phỏng vấn |
| Vòng luẩn quẩn với dữ liệu giả lập | Signal từ lớp synthetic do dự án tự thiết kế rồi dùng để "xác nhận" | Phân biệt **Y-real** và **Y-synth** ở ELS-001: Y-synth chỉ kiểm tra tính nhất quán của thiết kế, không phải bằng chứng vận hành |

| Stakeholder | Câu hỏi mở |
|---|---|
| COO (SH-01) | Hãy mô tả một đợt giao trễ gần đây và bạn biết về nó bằng cách nào? Thành công của dự án này trông như thế nào sau 6 tháng? Bạn chấp nhận đánh đổi nào giữa chi phí và độ nhanh phát hiện? |
| Head of Transportation (SH-02) | Làm sao bạn quyết định ngày hứa hẹn của từng lane? Điều gì xảy ra ở các lane Northeast trong tháng cao điểm? Bạn cần xem dữ liệu nào hằng ngày mà hiện chưa có? |
| Hub Operations (SH-03) | Hãy dẫn tôi qua một ca bình thường và một ca có sự cố. Exception được phát hiện như thế nào và mất bao lâu để xử lý? Hãy kể về lần gần nhất bạn thấy một cảnh báo và quyết định xử lý hay bỏ qua: chuyện gì xảy ra? |
| Carrier Manager (SH-04) | Dữ liệu trạng thái bạn nhận từ mỗi carrier có dạng gì? Gần nhất bạn xử lý một tranh chấp SLA như thế nào? Bạn đánh giá hiệu suất carrier hiện nay bằng cách nào, và điều gì quan trọng khi so sánh? |
| CS Lead (SH-05) | Hãy kể về cuộc gọi WISMO gần nhất: các bước bạn làm để trả lời? Khi nào bạn muốn chủ động liên hệ khách? Điều gì khiến bạn không báo khách ngay? |
| Finance (SH-06) | Bạn nhìn chi phí của một đơn trễ gồm những khoản nào? Bạn cần bằng chứng nào để chấp nhận một business case? Phạt carrier hiện được quyết định ra sao? |
| IT Lead (SH-07) | Những hệ thống và định dạng tracking nào hiện tồn tại? Ràng buộc nào về LGPD và bảo mật khi gửi thông báo? Điều gì làm phạm vi 12 tuần rủi ro nhất? |
| Seller Success (SH-08) | Bạn biết seller bàn giao hàng muộn khi nào? Bạn can thiệp thế nào và với những seller nào? |
| Operator và CS agent (khảo sát) | Bạn mở bao nhiêu công cụ để theo dõi một vận đơn? Việc nào bạn làm lặp lại nhiều nhất mỗi ngày? |

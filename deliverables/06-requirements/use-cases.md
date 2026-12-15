---
id: UC-DOC-001
title: Use Case Specifications
version: 1.0
status: Draft
author: Lead BA
date: 2027-02-08
related: [BRD-001, BRL-DOC-001, NFR-DOC-001, TOBE-001, PER-001, RACI-001]
---

# Use Case Specifications

> **SIMULATED:** tên người và carrier là hư cấu. Tham số trong ngoặc là *(giả định)* khi chưa được Atlas xác nhận (D-044). Use case định nghĩa UC-01..UC-09; BR là upstream (BRD-001) và BRL là quy tắc ở `business-rules.md`. Use case mô tả hành vi nghiệp vụ, không mô tả công nghệ.

## Actors

| Actor | Vai trò | Persona hoặc SH |
|---|---|---|
| Control Tower Operator | Xử lý exception theo ca, theo dõi mạng lưới | Gabriel (PER-001) |
| Customer Service Agent | Trả lời WISMO, gửi thông báo cho khách | Larissa (PER-001), SH-05 |
| Carrier Relationship Manager | Xem scorecard, làm việc với carrier | Renata (PER-001), SH-04 |
| End Customer | Nhận thông báo, tra cứu đơn | Mariana (PER-001), SH-11 |
| Hub Operations Manager | Nhận leo thang, duyệt reattempt và hoàn hàng | SH-03 |
| Head of Transportation | Duyệt reroute, quyết định playbook | SH-02 |
| COO | Xem KPI tổng, nhận cảnh báo vượt trần | SH-01 |
| Seller Success Manager | Xử lý danh sách seller bàn giao muộn | SH-08 |
| Finance Controller | Phê duyệt chế tài | SH-06 |
| System Administrator | Cấu hình tham số quy tắc | SH-07 (IT) |
| Data Analyst | Mô phỏng tác động tham số ở UC-06; đánh giá cờ và KPI (US-012, US-031, ngoài UC) | Lucas (SH-09) |
| Partner Carrier (hệ thống ngoài) | Gửi sự kiện và phản hồi | SH-10 |
| Control Tower System | Actor hệ thống: chuẩn hóa sự kiện, tính trạng thái SLA, gửi cảnh báo | n/a |

## Use Case Diagram

```mermaid
flowchart LR
    OP([Control Tower Operator])
    CS([Customer Service Agent])
    CM([Carrier Manager])
    HM([Hub Ops Manager])
    TR([Head of Transportation])
    CO([COO])
    SS([Seller Success])
    FI([Finance])
    AD([System Administrator])
    DA([Data Analyst])
    CR([Partner Carrier])
    CU([End Customer])
    SY([Control Tower System])

    subgraph Visibility
        UC02[UC-02 Track shipment timeline]
        UC07[UC-07 Ingest carrier tracking events]
        UC08[UC-08 Flag seller late handover]
    end
    subgraph SLA_and_Exceptions
        UC01[UC-01 Monitor network status]
        UC03[UC-03 Handle exception]
        UC09[UC-09 Review monthly ceiling and trigger playbook]
    end
    subgraph Customer
        UC04[UC-04 Notify customer proactively]
    end
    subgraph Carrier_and_Config
        UC05[UC-05 Review carrier performance]
        UC06[UC-06 Configure SLA and alert rules]
    end

    CR --> UC07
    SY --> UC07
    CS --> UC02
    OP --> UC01
    HM --> UC01
    HM --> UC02
    OP --> UC03
    HM --> UC03
    TR --> UC03
    SY --> UC03
    SS --> UC08
    SY --> UC08
    CS --> UC04
    SY --> UC04
    CU --> UC04
    CM --> UC05
    CR --> UC05
    FI --> UC05
    AD --> UC06
    DA --> UC06
    TR --> UC06
    CO --> UC09
    TR --> UC09
    UC03 -. include .-> UC02
```

## UC-01 Monitor network status

| Mục | Nội dung |
|---|---|
| **Actors** | Control Tower Operator (chính), Hub Operations Manager |
| **Trigger** | Bắt đầu ca hoặc người dùng mở màn hình theo dõi |
| **Preconditions** | Đã đăng nhập với vai trò Operator hoặc Hub Ops Manager; UC-07 đã nạp sự kiện trong vòng NFR-001 |
| **Main Flow** | 1. Hệ thống hiển thị số lô theo trạng thái SLA (BRL-002) và số exception đang mở theo mức ưu tiên (BRL-005). 2. Operator chọn bộ lọc theo hub, carrier, vùng hoặc ngày dự kiến. 3. Hệ thống cập nhật danh sách theo bộ lọc, xếp theo mức ưu tiên giảm dần rồi theo hạn xử lý. 4. Operator chọn một exception để xử lý (chuyển sang UC-03) hoặc một lô để xem dòng thời gian (UC-02). 5. Operator ghi bàn giao ca cho trưởng ca kế tiếp. |
| **Alternative Flow** | 2a. Không chọn bộ lọc: hệ thống hiển thị toàn mạng lưới. 4a. Operator xem tổng hợp theo lane, chuyển sang UC-09. |
| **Exception Flow** | E1. Dữ liệu của một carrier cũ hơn 30 phút (UC-07 gián đoạn): hệ thống hiển thị cảnh báo "dữ liệu chưa cập nhật" cùng thời điểm sự kiện cuối (NFR-015). E2. Không có exception mở: hệ thống hiển thị "không có exception cần xử lý" và danh sách AT_RISK. |
| **Postconditions** | Operator đã thấy toàn bộ exception mở của ca; mọi lô AT_RISK có chủ sở hữu hoặc nằm trong danh sách chờ xử lý |
| **Business rules** | BRL-002, BRL-005, BRL-006, BRL-013 |
| **Traces to** | BR-006, BR-007, BR-009, BR-018; PP-01, PP-04 |

## UC-02 Track shipment timeline

| Mục | Nội dung |
|---|---|
| **Actors** | Customer Service Agent (chính), Operator, Hub Ops Manager |
| **Trigger** | Khách hoặc client hỏi "đơn của tôi ở đâu" (WISMO), hoặc exception cần xem bối cảnh |
| **Preconditions** | Đã đăng nhập; lô tồn tại trong hệ thống; vai trò CS có quyền xem thông tin liên hệ (NFR-007) |
| **Main Flow** | 1. CS nhập mã đơn hoặc mã vận đơn. 2. Hệ thống tìm lô và hiển thị trạng thái hiện tại, trạng thái SLA (BRL-002) và ngày giao dự kiến. 3. Hệ thống hiển thị dòng thời gian gồm mọi sự kiện đã chuẩn hóa theo thứ tự thời gian, mỗi sự kiện ghi nguồn (API, CSV, nhập tay). 4. CS đọc câu trả lời cho khách từ màn hình này mà không liên hệ carrier. 5. CS ghi kết quả liên hệ vào ticket. |
| **Alternative Flow** | 1a. Tìm theo tên hoặc điện thoại: hệ thống trả danh sách lô khớp để chọn. 2a. Đơn nhiều seller: hệ thống hiển thị trạng thái theo mặt hàng và trạng thái xấu nhất (BRL-017). 4a. Lô AT_RISK hoặc LATE: CS chuyển sang UC-04 để gửi thông báo. |
| **Exception Flow** | E1. Không tìm thấy lô: hệ thống thông báo "không có lô khớp" và gợi ý kiểm tra mã. E2. Lô có sự kiện thiếu hoặc sai thứ tự: hệ thống hiển thị cờ DQ (BRL-016) bên cạnh sự kiện. E3. Không có sự kiện nào trong N giờ (BRL-003): hệ thống hiển thị exception NO_SCAN. |
| **Postconditions** | CS biết trạng thái và ngày dự kiến của lô; truy cập được ghi nhật ký kiểm toán (NFR-009) |
| **Business rules** | BRL-001, BRL-002, BRL-003, BRL-016, BRL-017 |
| **Traces to** | BR-001, BR-012, BR-020; PP-02 |

## UC-03 Handle exception

| Mục | Nội dung |
|---|---|
| **Actors** | Control Tower Operator (chính), Hub Operations Manager, Head of Transportation, Partner Carrier, Control Tower System |
| **Trigger** | Hệ thống tạo exception (giao thất bại, NO_SCAN, LOST, MISROUTED, DAMAGED, ...) hoặc Operator mở exception từ danh sách |
| **Preconditions** | Exception tồn tại với trạng thái OPEN; có mức ưu tiên (BRL-005) và hạn xử lý (BRL-006) |
| **Main Flow** | 1. Operator mở exception và xem dòng thời gian của lô (UC-02). 2. Hệ thống đề xuất hành động theo loại: reattempt, reroute, hoàn hàng hoặc yêu cầu carrier tìm lô. 3. Operator tự nhận exception; hệ thống ghi chủ sở hữu và thời điểm nhận. 4. Operator liên hệ carrier và ghi nhận phản hồi. 5. Exception được giải quyết bằng một trong các kết quả: giao lại thành công, đổi carrier, hoàn về seller, đóng do khai báo nhầm. 6. Hệ thống ghi kết quả, đóng exception, cập nhật trạng thái SLA của lô. |
| **Alternative Flow** | 2a. Hành động là reattempt: Operator đặt lần giao mới; hệ thống kiểm tra số lần đã thất bại không vượt 2 (BRL-004) và ghi lần giao. 2b. Hành động là reroute: Operator gửi đề xuất cho Head of Transportation; sau khi được duyệt (BRL-007), hệ thống cập nhật carrier và ghi sự kiện. 2c. Sau lần giao thất bại thứ 2: Hub Ops Manager quyết định hoàn về seller và ghi cho Seller Success (BRL-007). 4a. Carrier chưa phản hồi trước hạn: chuyển sang luồng ngoại lệ E1. |
| **Exception Flow** | E1. Quá hạn xử lý: hệ thống leo cấp 1 gửi Hub Ops Manager, quá 2× hạn thì leo cấp 2 gửi Head of Transportation (BRL-006); mỗi lần leo được ghi nhật ký. E2. Không có người nhận ở giờ ngoài làm việc: hạn không tính ngoài giờ (BRL-013). E3. Đề xuất reroute bị từ chối: Operator ghi lý do và tiếp tục với carrier hiện tại. |
| **Postconditions** | Exception có trạng thái RESOLVED hoặc CLOSED với kết quả và người xử lý; mọi bước có bản ghi kiểm toán; nếu hoàn hàng, Seller Success được thông báo |
| **Business rules** | BRL-003, BRL-004, BRL-005, BRL-006, BRL-007, BRL-013 |
| **Traces to** | BR-009, BR-010, BR-011; PP-01 |

## UC-04 Notify customer proactively

| Mục | Nội dung |
|---|---|
| **Actors** | Control Tower System (chính), Customer Service Agent, End Customer |
| **Trigger** | Lô chuyển sang AT_RISK quá 24 giờ (mức 1) hoặc sang LATE, hoặc exception P1 quá hạn (mức 2) (BRL-008) |
| **Preconditions** | Legal / DPO đã phê duyệt căn cứ pháp lý (BRL-019, BR-014); khách có kênh liên hệ; lô chưa nhận đủ số thông báo tối đa (BRL-009) |
| **Main Flow** | 1. Hệ thống xác định mức thông báo theo BRL-008. 2. Hệ thống kiểm tra giới hạn tần suất và khung giờ (BRL-009). 3. Ở giai đoạn thử, CS xem nội dung và duyệt mức 1; mức 2 gửi không cần duyệt (*giả định*). 4. Hệ thống gửi thông báo qua kênh khách đã chọn với nội dung chỉ gồm các trường được phép (BRL-019). 5. Hệ thống ghi nhật ký gửi và liên kết với lô. |
| **Alternative Flow** | 3a. CS từ chối nội dung: hệ thống không gửi và ghi lý do từ chối để hiệu chỉnh ngưỡng. 4a. Ngoài khung 08:00 đến 21:00: hệ thống xếp gửi lúc 08:00 sáng hôm sau. |
| **Exception Flow** | E1. Khách không có kênh liên hệ hợp lệ: hệ thống không gửi và tạo việc cho CS. E2. Lô đã được giao trước khi gửi: hệ thống hủy thông báo. E3. Chưa có phê duyệt pháp lý: hệ thống chặn gửi và chỉ ghi nhật ký. |
| **Postconditions** | Khách được báo tối đa một lần mỗi mức; có nhật ký; số thông báo sai (báo trễ nhưng giao đúng hạn) được đo lại |
| **Business rules** | BRL-002, BRL-008, BRL-009, BRL-012, BRL-019 |
| **Traces to** | BR-013, BR-014; PP-10, PP-02 |

## UC-05 Review carrier performance

| Mục | Nội dung |
|---|---|
| **Actors** | Carrier Relationship Manager (chính), Partner Carrier, Finance Controller |
| **Trigger** | Kết thúc tháng hoặc có carrier vượt ngưỡng cảnh báo |
| **Preconditions** | Có dữ liệu giao hàng của kỳ báo cáo; định nghĩa trễ đã thống nhất (BRL-001) |
| **Main Flow** | 1. Carrier Manager chọn kỳ và vùng. 2. Hệ thống hiển thị scorecard theo carrier và theo bang đích, mỗi số liệu kèm số lô (BRL-014). 3. Carrier Manager chọn carrier có kết quả thấp hơn các carrier cùng bang và mở bằng chứng (dòng thời gian các lô trễ). 4. Carrier Manager gửi cảnh báo cho carrier (bước 1 của BRL-015). 5. Carrier xem bằng chứng và phản hồi trong 5 ngày làm việc. 6. Nếu carrier không khắc phục, Carrier Manager đề xuất chế tài; Finance phê duyệt hoặc từ chối. |
| **Alternative Flow** | 3a. Ô có dưới 30 lô: hệ thống hiển thị "không đủ mẫu", không xếp hạng. 5a. Carrier phản bác bằng dữ liệu: Carrier Manager kiểm tra, sửa dòng thời gian nếu sai và tính lại. |
| **Exception Flow** | E1. Carrier không phản hồi trong 5 ngày làm việc: hệ thống ghi nhận và cho phép đề xuất chế tài. E2. Finance từ chối: chế tài không áp dụng; kết quả được ghi. |
| **Postconditions** | Có quyết định cảnh báo hoặc chế tài kèm bằng chứng và phản hồi; không có chế tài nào được áp dụng khi chưa có Finance phê duyệt |
| **Business rules** | BRL-001, BRL-014, BRL-015 |
| **Traces to** | BR-015, BR-016, BR-017; PP-08, PP-11 |

## UC-06 Configure SLA and alert rules

| Mục | Nội dung |
|---|---|
| **Actors** | System Administrator (chính), Head of Transportation (phê duyệt), Data Analyst |
| **Trigger** | Cần đổi một tham số quy tắc (ví dụ ngưỡng AT_RISK, N giờ không sự kiện, hạn xử lý, giờ gửi thông báo) |
| **Preconditions** | Admin có quyền; tham số tồn tại trong danh mục quy tắc (BRL) |
| **Main Flow** | 1. Admin chọn quy tắc và tham số cần đổi. 2. Hệ thống hiển thị giá trị hiện tại, nguồn và lần đổi gần nhất. 3. Admin nhập giá trị mới và lý do. 4. Hệ thống kiểm tra miền giá trị hợp lệ. 5. Head of Transportation phê duyệt thay đổi ảnh hưởng tới cờ hoặc hạn xử lý. 6. Hệ thống áp dụng từ thời điểm hiệu lực và ghi nhật ký giá trị trước và sau. |
| **Alternative Flow** | 3a. Admin chạy mô phỏng trên dữ liệu 30 ngày gần nhất để xem số cờ sẽ thay đổi trước khi lưu. 5a. Thay đổi chỉ về nhãn hiển thị: không cần phê duyệt. |
| **Exception Flow** | E1. Giá trị ngoài miền: hệ thống từ chối và nêu miền hợp lệ. E2. Phê duyệt bị từ chối: tham số giữ nguyên, lý do được ghi. |
| **Postconditions** | Tham số mới có hiệu lực hoặc không đổi; có bản ghi kiểm toán đầy đủ |
| **Business rules** | BRL-002, BRL-003, BRL-006, BRL-009, BRL-011 |
| **Traces to** | BR-007, BR-009, BR-010, BR-013 |

## UC-07 Ingest carrier tracking events

| Mục | Nội dung |
|---|---|
| **Actors** | Control Tower System (chính), Partner Carrier, System Administrator |
| **Trigger** | Carrier gửi sự kiện (tức thời hoặc file định kỳ) hoặc nhân viên nhập tay một sự kiện khi carrier không có kênh số |
| **Preconditions** | Carrier có kênh gửi được đăng ký và bảng ánh xạ mã trạng thái của carrier tồn tại |
| **Main Flow** | 1. Hệ thống nhận sự kiện thô và ghi nhận thời điểm nhận. 2. Hệ thống ánh xạ mã trạng thái của carrier sang bộ mã chuẩn. 3. Hệ thống kiểm tra thứ tự thời gian và trùng lặp (BRL-016). 4. Hệ thống gắn sự kiện vào dòng thời gian của lô theo múi giờ America/Sao_Paulo (BRL-012). 5. Hệ thống tính lại trạng thái SLA của lô (BRL-002). |
| **Alternative Flow** | 1a. Carrier chỉ gửi email: nhân viên nhập vào biểu mẫu chuẩn; sự kiện được gắn nhãn nguồn nhập tay. 3a. Sự kiện trùng: hệ thống bỏ bản sao và ghi nhật ký. |
| **Exception Flow** | E1. Mã trạng thái chưa có ánh xạ: sự kiện vào hàng chờ chuẩn hóa và Admin được báo. E2. Sự kiện có dấu thời gian trước mốc trước đó: gắn cờ DQ và loại khỏi KPI (BRL-016). E3. Carrier có kênh số không gửi sự kiện nào trong 30 phút trong giờ làm việc: hệ thống hiển thị cảnh báo "dữ liệu chưa cập nhật" cho carrier đó và báo Admin (NFR-015). |
| **Postconditions** | Sự kiện chuẩn hóa nằm trong dòng thời gian trong NFR-001; sự kiện lỗi nằm trong hàng chờ kèm lý do |
| **Business rules** | BRL-002, BRL-003, BRL-012, BRL-016 |
| **Traces to** | BR-002, BR-005; PP-03, PP-12 |

## UC-08 Flag seller late handover

| Mục | Nội dung |
|---|---|
| **Actors** | Seller Success Manager (chính), Control Tower System |
| **Trigger** | Đầu ngày làm việc hoặc khi hạn bàn giao của một đơn trôi qua |
| **Preconditions** | Đơn có hạn bàn giao của seller; chưa có sự kiện pickup |
| **Main Flow** | 1. Hệ thống xác định các đơn đã quá hạn bàn giao mà chưa có pickup (BRL-010). 2. Hệ thống tạo danh sách trong ngày, nhóm theo seller và xếp theo mức trễ. 3. Seller Success xem danh sách và liên hệ từng seller. 4. Seller Success ghi kết quả (đã hẹn, đã bàn giao, không liên lạc được). 5. Khi có sự kiện pickup, hệ thống gỡ cờ khỏi danh sách. |
| **Alternative Flow** | 3a. Seller bàn giao muộn lặp lại: Seller Success đánh dấu để báo cáo hằng tuần cho Vận tải. |
| **Exception Flow** | E1. Dữ liệu hạn bàn giao thiếu: đơn không được gắn cờ và được đưa vào báo cáo chất lượng dữ liệu. E2. Seller không liên lạc được: Seller Success ghi và chuyển Vận tải. |
| **Postconditions** | 100% đơn quá hạn bàn giao nằm trong danh sách của ngày; kết quả liên hệ được ghi; tỷ lệ trễ của nhóm đơn có cờ được báo cáo (tương quan, D-041) |
| **Business rules** | BRL-010, BRL-016 |
| **Traces to** | BR-003; PP-06 |

## UC-09 Review monthly ceiling and trigger playbook

| Mục | Nội dung |
|---|---|
| **Actors** | COO (chính), Head of Transportation, Control Tower System |
| **Trigger** | Cảnh báo vượt trần trong tháng giao (BRL-011b, tính lại hằng ngày 06:00 và gửi trước 09:00) hoặc đánh giá định kỳ hằng tuần |
| **Preconditions** | Có dữ liệu giao hàng của tháng giao hiện tại; có ít nhất 300 đơn đã giao trong tháng giao cho cảnh báo. Tháng spike của KPI G-01 tính theo tháng mua và khác tháng giao (xem ghi chú cohort ở `business-rules.md`) |
| **Main Flow** | 1. Hệ thống hiển thị tỷ lệ trễ tích lũy của tháng giao hiện tại so với trần 8.0% và so với các tháng trước, kèm tỷ lệ theo cohort tháng mua của các tháng đã chốt. 2. Hệ thống hiển thị tỷ lệ trễ và số đơn trễ theo lane, tách tháng spike và ngoài spike. 3. Khi tỷ lệ tích lũy vượt 8.0%, hệ thống gửi cảnh báo cho COO và Head of Transportation. 4. Head of Transportation mở playbook cao điểm và chọn hành động theo tiêu chí đã duyệt (đổi carrier cùng vùng, tăng nhân lực, thông báo sớm cho khách). 5. Quyết định và lý do được ghi nhận. |
| **Alternative Flow** | 2a. Chọn Northeast hoặc North: hệ thống hiển thị riêng tỷ lệ ngoài spike (thường trực) và trong spike. 4a. Tỷ lệ chưa vượt nhưng đang tiến gần trần: Transportation theo dõi, không kích hoạt playbook. |
| **Exception Flow** | E1. Ít hơn 300 đơn đã giao trong tháng: hệ thống hiển thị tỷ lệ kèm cảnh báo "mẫu nhỏ", không gửi cảnh báo. E2. Dữ liệu chưa đủ cho một lane: hiển thị "không đủ mẫu". |
| **Postconditions** | Có bản ghi quyết định cho tháng; cảnh báo vượt trần được gửi đúng một lần mỗi tháng và mỗi lần vượt mới |
| **Business rules** | BRL-001, BRL-007, BRL-011, BRL-012 |
| **Traces to** | BR-006, BR-008, BR-018, BR-019; PP-04, PP-05 |

## Traceability

| UC | BR |
|---|---|
| UC-01 | BR-006, BR-007, BR-009, BR-018 |
| UC-02 | BR-001, BR-012, BR-020 |
| UC-03 | BR-009, BR-010, BR-011 |
| UC-04 | BR-013, BR-014 |
| UC-05 | BR-015, BR-016, BR-017 |
| UC-06 | BR-007, BR-009, BR-010, BR-013 |
| UC-07 | BR-002, BR-005 |
| UC-08 | BR-003 |
| UC-09 | BR-006, BR-008, BR-018, BR-019 |

BR-004 (thời gian chờ ở hub) được phục vụ bằng báo cáo ở US-007 và không có use case riêng vì chỉ là một báo cáo đọc; BR-019 được xem ở UC-09 bước 2.

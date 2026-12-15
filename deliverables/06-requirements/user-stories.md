---
id: US-DOC-001
title: Epics and User Stories
version: 1.1
status: Draft
author: Lead BA
date: 2027-03-19
related: [BRD-001, UC-DOC-001, BRL-DOC-001, NFR-DOC-001, PER-001, TOBE-001]
---

# Epics and User Stories

> **SIMULATED:** tên persona và carrier là hư cấu. Ngưỡng và số liệu trong tiêu chí chấp nhận lấy từ BRL và NFR (tham số *giả định* nằm ở D-044). File này **định nghĩa** EP-01..EP-07 và US-001..US-031; BR, BRL, NFR, UC là upstream.

## Epics

| ID | Epic | Mục tiêu | BR |
|---|---|---|---|
| EP-01 | Shipment Visibility | Một dòng thời gian chuẩn hóa cho mỗi lô, tiếp nhận từ mọi carrier, theo dõi bàn giao seller | BR-001..BR-005 |
| EP-02 | SLA Risk | Trần tháng, cờ rủi ro SLA, playbook cao điểm | BR-006..BR-008 |
| EP-03 | Exception Management | Danh sách exception có owner và hạn, thẩm quyền, giao lại và hoàn hàng | BR-009..BR-011 |
| EP-04 | Customer Communication | WISMO một nơi, thông báo chủ động hai mức, tuân thủ LGPD | BR-012..BR-014, BR-021 |
| EP-05 | Carrier Performance | Scorecard công bằng, cảnh báo trước chế tài, báo cáo chi phí trễ | BR-015..BR-017 |
| EP-06 | Reporting and KPI | Báo cáo hai tầng, khoảng đệm ngày hứa, định nghĩa KPI chung | BR-018..BR-020 |
| EP-07 | Platform Administration | Cấu hình quy tắc, kiểm toán và phân quyền | BR-007, BR-009, BR-010, BR-013, BR-014 |

## Quy ước

- **Persona:** Gabriel (Operator), Larissa (CS), Renata (Carrier Manager), Mariana (End Customer) theo PER-001; vai trò khác theo SH-xx.
- **Size** (ước lượng sơ bộ độ phức tạp tương đối, chưa phải story point): **S** nhỏ (một màn hình hoặc một quy tắc), **M** vừa (nhiều bước hoặc một tích hợp), **L** lớn (nhiều thành phần hoặc phụ thuộc ngoài).
- **INVEST:** mỗi story độc lập ở mức có thể, đủ nhỏ để làm trong một sprint (story L cần tách khi lên kế hoạch, T13), có giá trị riêng và kiểm thử được bằng tiêu chí Given / When / Then. Tiêu chí dùng số đo và tên trạng thái cụ thể, không dùng từ không đo được.
- Tham số trong tiêu chí lấy từ BRL và NFR; khi tham số đổi, tiêu chí đổi theo qua UC-06.

## EP-01 Shipment Visibility

### US-001 Xem dòng thời gian của lô
**Story:** As a Customer Service Agent (Larissa), I want to see all status events of a shipment in one chronological timeline, so that I can answer a customer without opening several tools.
**Traces to:** BR-001 | **Size:** M | **UC:** UC-02
- **AC-1:** **Given** lô có 6 sự kiện từ 2 nguồn khác nhau, **When** Larissa mở lô, **Then** màn hình hiển thị đủ 6 sự kiện theo thứ tự thời gian tăng dần, mỗi sự kiện có mã trạng thái chuẩn, thời điểm theo America/Sao_Paulo và nguồn.
- **AC-2:** **Given** lô đã giao, **When** Larissa mở lô, **Then** trạng thái hiện tại là DELIVERED và ngày giao được so với ngày dự kiến theo BRL-001.

### US-002 Tìm lô theo mã đơn
**Story:** As a Customer Service Agent (Larissa), I want to search a shipment by order id or tracking id, so that I can reach the timeline in a single step.
**Traces to:** BR-001, BR-012 | **Size:** S | **UC:** UC-02
- **AC-1:** **Given** một mã đơn hợp lệ, **When** Larissa nhập mã, **Then** hệ thống trả về lô tương ứng trong 3 giây ở p95 (NFR-002).
- **AC-2:** **Given** mã không tồn tại, **When** Larissa nhập mã, **Then** hệ thống hiển thị thông báo "không có lô khớp" và không hiển thị lô khác.

### US-003 Nhận sự kiện từ carrier có kênh số
**Story:** As an IT Lead (André), I want the system to receive status events from carriers that provide a digital channel, so that staff do not retype them.
**Traces to:** BR-002 | **Size:** L | **UC:** UC-07
- **AC-1:** **Given** carrier có kênh tức thời gửi một sự kiện hợp lệ, **When** hệ thống nhận, **Then** sự kiện xuất hiện trong dòng thời gian của lô trong 5 phút ở p95 (NFR-001).
- **AC-2:** **Given** carrier gửi file định kỳ, **When** file được nhận, **Then** mọi dòng hợp lệ xuất hiện trong dòng thời gian trong 15 phút ở p95 và mỗi dòng lỗi được liệt kê kèm lý do.
- **AC-3:** **Given** carrier C03 có kênh số và không gửi sự kiện nào trong 30 phút trong giờ làm việc, **When** hệ thống kiểm tra, **Then** màn hình hiển thị cảnh báo "dữ liệu chưa cập nhật" cho C03 kèm thời điểm sự kiện cuối và Admin nhận thông báo (NFR-015).

### US-004 Nhập sự kiện bằng biểu mẫu chuẩn
**Story:** As a Control Tower Operator (Gabriel), I want a standard form for carriers that only send email, so that their events enter the timeline in the same format as the others.
**Traces to:** BR-002 | **Size:** M | **UC:** UC-07
- **AC-1:** **Given** carrier chỉ gửi email, **When** Gabriel nhập sự kiện bằng biểu mẫu chuẩn, **Then** sự kiện vào dòng thời gian với nhãn nguồn "nhập tay" và các trường bắt buộc (mã vận đơn, mã trạng thái, thời điểm) được kiểm tra đầy đủ.
- **AC-2:** **Given** biểu mẫu thiếu một trường bắt buộc, **When** Gabriel lưu, **Then** hệ thống từ chối lưu và nêu tên trường thiếu.

### US-005 Chuẩn hóa mã trạng thái
**Story:** As a Carrier Relationship Manager (Renata), I want every carrier status code mapped to one standard code set, so that carriers can be compared like for like.
**Traces to:** BR-002 | **Size:** M | **UC:** UC-07
- **AC-1:** **Given** bảng ánh xạ của carrier chứa mã "ENTREGUE", **When** carrier gửi sự kiện mang mã này, **Then** sự kiện được lưu với mã chuẩn DELIVERED.
- **AC-2:** **Given** một mã chưa có ánh xạ, **When** hệ thống nhận sự kiện, **Then** sự kiện nằm trong hàng chờ chuẩn hóa và Admin nhận thông báo trong 15 phút.

### US-006 Danh sách seller bàn giao muộn
**Story:** As a Seller Success Manager (Beatriz), I want a daily list of orders whose seller handover deadline has passed without pickup, so that I can contact those sellers the same day.
**Traces to:** BR-003 | **Size:** M | **UC:** UC-08
- **AC-1:** **Given** 10 đơn có hạn bàn giao đã qua và chưa có sự kiện pickup, **When** Beatriz mở danh sách lúc đầu ngày làm việc, **Then** cả 10 đơn xuất hiện, nhóm theo seller.
- **AC-2:** **Given** một đơn trong danh sách nhận sự kiện pickup, **When** hệ thống xử lý sự kiện, **Then** đơn rời khỏi danh sách trong 15 phút.
- **AC-3:** **Given** Beatriz ghi kết quả liên hệ "đã hẹn", **When** lưu, **Then** kết quả hiển thị cạnh đơn kèm thời điểm và người ghi.
- **AC-4:** **Given** một đơn không có hạn bàn giao, **When** hệ thống chạy danh sách đầu ngày, **Then** đơn không được gắn cờ và xuất hiện trong báo cáo chất lượng dữ liệu hằng tuần với lý do "thiếu hạn bàn giao".

### US-007 Báo cáo thời gian chờ ở hub
**Story:** As a Hub Operations Manager (Paulo), I want a weekly report of waiting time at each hub, so that the suspected hub bottleneck can be confirmed or rejected with data.
**Traces to:** BR-004 | **Size:** M | **UC:** UC-01
- **AC-1:** **Given** các lô có sự kiện HUB_IN và HUB_OUT trong tuần, **When** Paulo mở báo cáo, **Then** báo cáo hiển thị trung vị và p90 thời gian chờ theo hub kèm số lô.
- **AC-2:** **Given** hub có dưới 30 lô trong tuần, **When** Paulo mở báo cáo, **Then** hub đó hiển thị "không đủ mẫu" thay vì số liệu.

### US-008 Gắn cờ chất lượng dữ liệu
**Story:** As a Data Analyst (Lucas), I want records with out-of-order timestamps flagged and excluded from KPIs, so that KPIs are not distorted.
**Traces to:** BR-005 | **Size:** S | **UC:** UC-07
- **AC-1:** **Given** lô có pickup sớm hơn thời điểm approved, **When** hệ thống nhận sự kiện, **Then** lô được gắn cờ DQ và không được tính vào tỷ lệ trễ.
- **AC-2:** **Given** có lô bị gắn cờ DQ trong tuần, **When** Lucas mở báo cáo DQ hằng tuần, **Then** báo cáo liệt kê 100% lô bị gắn cờ kèm lý do.

## EP-02 SLA Risk

### US-009 Xem tỷ lệ trễ so với trần 8.0%
**Story:** As the COO (Ricardo), I want the month-to-date late rate shown against the 8.0% ceiling, so that I can see whether the month is heading for a spike.
**Traces to:** BR-006 | **Size:** M | **UC:** UC-09
- **AC-1:** **Given** tháng giao hiện tại có 1,000 đơn đã giao trong đó 90 đơn trễ theo BRL-001, **When** Ricardo mở màn hình, **Then** tỷ lệ hiển thị 9.00% và được đánh dấu vượt trần 8.0%.
- **AC-2:** **Given** tháng giao hiện tại có 200 đơn đã giao, **When** Ricardo mở màn hình, **Then** tỷ lệ hiển thị kèm nhãn "mẫu nhỏ (dưới 300 đơn)" và không phát cảnh báo.
- **AC-3:** **Given** các tháng mua đã chốt, **When** Ricardo mở màn hình, **Then** màn hình hiển thị riêng tỷ lệ trễ theo cohort tháng mua (KPI G-01) cạnh tỷ lệ theo tháng giao, với nhãn cohort ghi rõ trên từng cột (BRL-011).

### US-010 Cảnh báo vượt trần trong tháng
**Story:** As the Head of Transportation (Fernanda), I want an alert when the month-to-date late rate passes 8.0%, so that I can start the peak-month plan before the month ends.
**Traces to:** BR-006, BR-008 | **Size:** M | **UC:** UC-09
- **AC-1:** **Given** tỷ lệ tích lũy theo tháng giao vượt 8.0% với ít nhất 300 đơn đã giao ở lần tính lại hằng ngày lúc 06:00 America/Sao_Paulo, **When** hệ thống tính xong, **Then** cảnh báo được gửi cho COO và Fernanda trước 09:00 cùng ngày, mỗi lần vượt gửi đúng một lần.
- **AC-2:** **Given** tỷ lệ xuống dưới 8.0% rồi vượt lại trong cùng tháng, **When** hệ thống tính lại, **Then** hệ thống gửi một cảnh báo mới ghi rõ là lần vượt thứ hai.

### US-011 Cờ AT_RISK cho từng lô
**Story:** As a Control Tower Operator (Gabriel), I want shipments likely to miss the promised date flagged AT_RISK, so that I can act before the customer calls.
**Traces to:** BR-007 | **Size:** L | **UC:** UC-01
- **AC-1:** **Given** lô chưa giao có số ngày còn lại tới ngày dự kiến nhỏ hơn R(vùng, sự kiện) của BRL-002, **When** hệ thống tính lại sau sự kiện mới, **Then** trạng thái SLA là AT_RISK trong 15 phút ở p95 (NFR-003).
- **AC-2:** **Given** lô quá ngày dự kiến mà chưa giao, **When** hệ thống tính lại, **Then** trạng thái là LATE.
- **AC-3:** **Given** lô không thỏa điều kiện AT_RISK hay LATE, **When** hệ thống tính lại, **Then** trạng thái là ON_TRACK.
- **AC-4:** **Given** lô còn nhiều ngày hơn R tới ngày dự kiến nhưng có exception NO_SCAN đang mở, **When** hệ thống tính lại, **Then** trạng thái là AT_RISK với lý do OPEN_EXCEPTION.
- **AC-5:** **Given** lô chỉ có cờ seller muộn (BRL-010) và không có điều kiện AT_RISK nào khác, **When** hệ thống tính lại, **Then** trạng thái là ON_TRACK và cờ seller muộn hiển thị riêng (cờ có precision 22.43%, không tự gây AT_RISK).

### US-012 Đo recall và precision của cờ
**Story:** As a Data Analyst (Lucas), I want recall and precision of the AT_RISK flag measured against actual late shipments, so that the goal G-03 can be assessed with evidence.
**Traces to:** BR-007 | **Size:** M | **UC:** không có UC riêng (báo cáo đánh giá, xem FR-031)
- **AC-1:** **Given** một tập lô đã giao có nhãn trễ theo BRL-001 và cờ AT_RISK được ghi ≥ 24 giờ trước ngày dự kiến, **When** Lucas chạy báo cáo đánh giá, **Then** báo cáo hiển thị recall, precision và số lô của từng ô trong ma trận nhầm lẫn.
- **AC-2:** **Given** báo cáo đánh giá, **When** Lucas so sánh với mục tiêu recall 80% và precision 40%, **Then** báo cáo hiển thị rõ đạt hoặc chưa đạt cho từng chỉ số và ghi nhãn dữ liệu (thật hoặc giả lập).

### US-013 Playbook tháng cao điểm
**Story:** As the Head of Transportation (Fernanda), I want a documented peak-month playbook with trigger, reroute criteria and decision owner, so that capacity actions in Northeast and North are not improvised.
**Traces to:** BR-008 | **Size:** S | **UC:** UC-09
- **AC-1:** **Given** playbook được phê duyệt, **When** cảnh báo vượt trần xảy ra, **Then** màn hình cảnh báo liên kết tới playbook và liệt kê các hành động, tiêu chí và chủ sở hữu quyết định.
- **AC-2:** **Given** Fernanda chọn một hành động trong playbook, **When** lưu, **Then** quyết định và lý do được ghi nhật ký kèm thời điểm.

## EP-03 Exception Management

### US-014 Danh sách exception theo mức ưu tiên
**Story:** As a Control Tower Operator (Gabriel), I want all open exceptions ranked by priority at the start of my shift, so that I handle the most urgent first.
**Traces to:** BR-009 | **Size:** M | **UC:** UC-01, UC-03
- **AC-1:** **Given** 15 exception mở gồm P1, P2 và P3, **When** Gabriel mở danh sách, **Then** các P1 đứng trước P2 rồi P3, và trong cùng mức xếp theo hạn xử lý gần nhất.
- **AC-2:** **Given** lô LOST, **When** exception được tạo, **Then** mức ưu tiên là P1 theo BRL-005.

### US-015 Giao owner và hạn xử lý
**Story:** As a Control Tower Operator (Gabriel), I want every exception to have an owner and a due time, so that nothing stays unowned.
**Traces to:** BR-009 | **Size:** S | **UC:** UC-03
- **AC-1:** **Given** exception P2 được tạo lúc 10:00 Thứ Hai 2027-03-01, **When** hệ thống ghi, **Then** hạn xử lý là 10:00 Thứ Tư 2027-03-03 (24 giờ làm việc: 10 giờ còn lại của Thứ Hai, 12 giờ Thứ Ba, 2 giờ Thứ Tư; BRL-006, BRL-013).
- **AC-3:** **Given** exception P2 được tạo lúc 18:00 Thứ Bảy 2027-03-06, **When** hệ thống ghi, **Then** hạn xử lý là 18:00 Thứ Ba 2027-03-09 (Chủ Nhật không tính).
- **AC-4:** **Given** exception P3 (48 giờ làm việc) được tạo lúc 08:00 Thứ Năm 2027-03-25, **When** hệ thống ghi, **Then** hạn xử lý là 20:00 Thứ Ba 2027-03-30, vì Thứ Sáu 2027-03-26 là ngày lễ Sexta-feira Santa và Chủ Nhật không tính (BRL-013).
- **AC-2:** **Given** Gabriel nhận exception, **When** lưu, **Then** chủ sở hữu là Gabriel và danh sách không còn hiển thị exception này ở trạng thái "chưa ai nhận".

### US-016 Tạo exception khi không có sự kiện
**Story:** As a Hub Operations Manager (Paulo), I want an exception created when a shipment has no new event for longer than its stage threshold, so that stuck shipments are noticed without a customer complaint.
**Traces to:** BR-009 | **Size:** M | **UC:** UC-03
- **AC-1:** **Given** lô có sự kiện cuối PICKED_UP cách đây 73 giờ, **When** hệ thống kiểm tra, **Then** exception NO_SCAN được tạo (N = 72 giờ ở BRL-003).
- **AC-2:** **Given** lô có sự kiện cuối PICKED_UP cách đây 71 giờ, **When** hệ thống kiểm tra, **Then** không có exception NO_SCAN.

### US-017 Leo thang khi quá hạn
**Story:** As a Hub Operations Manager (Paulo), I want overdue exceptions escalated automatically, so that nothing is left past its due time without management knowing.
**Traces to:** BR-010 | **Size:** M | **UC:** UC-03
- **AC-1:** **Given** exception P1 được tạo lúc 09:00 Thứ Hai và chưa giải quyết, **When** đến 13:00 cùng ngày (4 giờ làm việc kể từ lúc tạo), **Then** Paulo nhận thông báo leo cấp 1 và có bản ghi nhật ký.
- **AC-2:** **Given** exception P1 nói trên vẫn chưa giải quyết, **When** đến 17:00 cùng ngày (8 giờ làm việc kể từ lúc tạo, gấp đôi hạn), **Then** Fernanda nhận thông báo leo cấp 2.
- **AC-3:** **Given** exception P1 được tạo lúc 18:00 Thứ Hai, **When** hệ thống tính hạn, **Then** leo cấp 1 xảy ra lúc 10:00 Thứ Ba (2 giờ còn lại của Thứ Hai cộng 2 giờ Thứ Ba) và leo cấp 2 lúc 14:00 Thứ Ba, vì giờ ngoài 08:00 đến 20:00 không được tính (BRL-013).

### US-018 Phê duyệt đổi carrier
**Story:** As the Head of Transportation (Fernanda), I want to approve or reject a carrier change proposed for a shipment, so that reroutes follow one clear authority.
**Traces to:** BR-010 | **Size:** M | **UC:** UC-03
- **AC-1:** **Given** Gabriel gửi đề xuất đổi carrier cho một lô, **When** Fernanda phê duyệt, **Then** carrier của lô được cập nhật, sự kiện đổi carrier được ghi vào dòng thời gian và nhật ký có người duyệt.
- **AC-2:** **Given** Fernanda từ chối, **When** lưu, **Then** carrier không đổi và lý do từ chối hiển thị cho Gabriel.

### US-019 Ghi nhận lần giao và kết quả cuối
**Story:** As a Control Tower Operator (Gabriel), I want every delivery attempt and the final outcome of a failed delivery recorded, so that returns and reattempts can be traced.
**Traces to:** BR-011 | **Size:** M | **UC:** UC-03
- **AC-1:** **Given** lô có 1 lần giao thất bại, **When** Gabriel đặt lần giao lại, **Then** lần giao thứ 2 được ghi với thời điểm và carrier.
- **AC-2:** **Given** lô đã thất bại 2 lần, **When** Gabriel cố đặt lần giao thứ 3 mà chưa có phê duyệt, **Then** hệ thống từ chối và yêu cầu quyết định hoàn hàng hoặc phê duyệt (BRL-004).
- **AC-3:** **Given** Paulo quyết định hoàn hàng, **When** lưu, **Then** kết quả cuối là RETURNED_TO_SENDER và Seller Success nhận thông báo.

## EP-04 Customer Communication

### US-020 Trả lời WISMO không liên hệ carrier
**Story:** As a Customer Service Agent (Larissa), I want the current status and expected date on one screen, so that I can answer a "where is my order" ticket without contacting the carrier.
**Traces to:** BR-012 | **Size:** S | **UC:** UC-02
- **AC-1:** **Given** lô đang vận chuyển, **When** Larissa mở lô, **Then** màn hình hiển thị trạng thái hiện tại, ngày dự kiến và sự kiện cuối với thời điểm.
- **AC-2:** **Given** đơn nhiều seller với một mặt hàng trễ, **When** Larissa mở đơn, **Then** trạng thái đơn là trạng thái xấu nhất của các mặt hàng theo BRL-017 và từng mặt hàng được liệt kê.

### US-021 Thông báo "có thể chậm"
**Story:** As an End Customer (Mariana), I want to be told early when my order may be delayed, so that I do not need to ask.
**Traces to:** BR-013 | **Size:** L | **UC:** UC-04
- **AC-1:** **Given** lô AT_RISK trên 24 giờ và Legal đã phê duyệt, **When** Larissa duyệt nội dung ở giai đoạn thử, **Then** Mariana nhận thông báo mức 1 chứa tên gọi, mã đơn, trạng thái và ngày dự kiến mới, không chứa dữ liệu cá nhân khác.
- **AC-2:** **Given** lô đã nhận thông báo mức 1, **When** điều kiện mức 1 xảy ra lần nữa, **Then** hệ thống không gửi thêm thông báo mức 1 (BRL-009).
- **AC-3:** **Given** khách không có kênh liên hệ hợp lệ, **When** đến giờ gửi, **Then** hệ thống không gửi, ghi lý do "không có kênh hợp lệ" và tạo một việc cho CS.

### US-022 Thông báo "chắc chắn chậm"
**Story:** As an End Customer (Mariana), I want a clear message when my order is certain to be late, so that I can plan around it.
**Traces to:** BR-013 | **Size:** M | **UC:** UC-04
- **AC-1:** **Given** lô chuyển sang LATE, **When** hệ thống gửi trong khung 08:00 đến 21:00, **Then** Mariana nhận thông báo mức 2 trong 15 phút ở p95 (NFR-004).
- **AC-2:** **Given** điều kiện xảy ra lúc 22:30, **When** hệ thống xếp gửi, **Then** thông báo được gửi lúc 08:00 sáng hôm sau.
- **AC-3:** **Given** lô đã nhận 2 thông báo, **When** có điều kiện thông báo mới, **Then** hệ thống không gửi thêm (BRL-009).

### US-023 Kiểm soát thông báo sai
**Story:** As the Customer Service Lead (Camila), I want to measure notifications sent for orders that were then delivered on time, so that I can tune thresholds before wrong alerts erode trust.
**Traces to:** BR-013 | **Size:** M | **UC:** UC-04
- **AC-1:** **Given** các thông báo mức 1 đã gửi trong 4 tuần thử, **When** Camila mở báo cáo, **Then** báo cáo hiển thị số thông báo, số lô sau đó giao đúng hạn và tỷ lệ báo sai.
- **AC-2:** **Given** Larissa từ chối một nội dung ở giai đoạn thử, **When** lưu, **Then** lý do từ chối được ghi và tổng hợp trong báo cáo.

### US-024 Căn cứ pháp lý và nhật ký thông báo
**Story:** As a Legal / DPO (SH-13), I want proactive notifications blocked until the legal basis is approved and every message logged, so that LGPD obligations are met.
**Traces to:** BR-014 | **Size:** M | **UC:** UC-04
- **AC-1:** **Given** chưa có phê duyệt pháp lý, **When** điều kiện thông báo xảy ra, **Then** hệ thống không gửi và ghi nhật ký "bị chặn do chưa có căn cứ pháp lý".
- **AC-2:** **Given** thông báo đã gửi, **When** Legal tra cứu nhật ký, **Then** nhật ký hiển thị nội dung, kênh, thời điểm, mã lô và mức, và 100% thông báo trong kỳ có bản ghi (NFR-009).

### US-034 Khách tự đổi lịch giao qua link tracking
**Story:** As an End Customer (Mariana), I want to choose a new delivery date through a link after my first delivery attempt failed, so that I do not need to call Customer Service. *(Thêm theo CR-001; MoSCoW Should, phát hành R2.)*
**Traces to:** BR-021 | **Size:** L | **UC:** UC-04
- **AC-1:** **Given** lô có lần giao thất bại đầu tiên và Legal đã phê duyệt căn cứ pháp lý cho tin nhắn có link (BRL-019), **When** hệ thống gửi thông báo, **Then** Mariana nhận một link chứa token riêng cho lô, nội dung chỉ gồm các trường của BRL-019 cùng link, trong khung 08:00 đến 21:00 (BRL-009).
- **AC-2:** **Given** Mariana mở link còn hạn của lô đã thất bại một lần, **When** chọn một ngày trong 3 ngày làm việc kế tiếp, **Then** hệ thống ghi yêu cầu là lần giao tiếp theo (BRL-021, BRL-004), hiển thị yêu cầu trên exception cho Operator xác nhận với carrier và cho Mariana thấy "đã nhận yêu cầu, chờ xác nhận".
- **AC-3:** **Given** lô đã thất bại 2 lần, **When** Mariana mở link, **Then** hệ thống không cho chọn ngày, hiển thị hướng dẫn liên hệ Customer Service và không tạo lần giao thứ 3 (BRL-004).
- **AC-4:** **Given** link đã quá 72 giờ hoặc đã dùng, **When** mở link, **Then** trang báo hết hạn, không hiển thị dữ liệu của lô và ghi nhật ký lần truy cập (NFR-016).

## EP-05 Carrier Performance

### US-025 Scorecard theo bang kèm số mẫu
**Story:** As a Carrier Relationship Manager (Renata), I want a scorecard that compares carriers within the same destination state with sample sizes, so that comparisons are fair.
**Traces to:** BR-015 | **Size:** L | **UC:** UC-05
- **AC-1:** **Given** hai carrier cùng giao vào một bang với ít nhất 30 lô mỗi carrier, **When** Renata mở scorecard, **Then** mỗi carrier hiển thị tỷ lệ giao đúng hạn và số lô của chính nó.
- **AC-2:** **Given** một ô carrier và bang có 12 lô, **When** Renata mở scorecard, **Then** ô hiển thị "không đủ mẫu" và không được xếp hạng (BRL-014).

### US-026 Cảnh báo carrier kèm bằng chứng
**Story:** As a Carrier Relationship Manager (Renata), I want to send a warning with the shipment timelines as evidence, so that the carrier can respond before any penalty.
**Traces to:** BR-016 | **Size:** M | **UC:** UC-05
- **AC-1:** **Given** Renata chọn carrier và kỳ, **When** gửi cảnh báo, **Then** cảnh báo chứa danh sách lô trễ kèm dòng thời gian và được ghi nhật ký.
- **AC-2:** **Given** cảnh báo đã gửi, **When** quá 5 ngày làm việc mà carrier không phản hồi, **Then** hệ thống ghi "không phản hồi" và cho phép Renata đề xuất chế tài.

### US-027 Carrier phản hồi và Finance phê duyệt
**Story:** As a Partner Carrier representative (SH-10), I want to see the evidence for a warning and respond to it, so that I can dispute data that is wrong.
**Traces to:** BR-016 | **Size:** M | **UC:** UC-05
- **AC-1:** **Given** carrier nhận cảnh báo, **When** đại diện carrier đăng nhập, **Then** chỉ thấy các lô của carrier mình (NFR-007) và có thể nhập phản hồi cho từng lô.
- **AC-2:** **Given** Renata đề xuất chế tài, **When** Finance chưa phê duyệt, **Then** hệ thống không đánh dấu chế tài là đã áp dụng.

### US-028 Báo cáo chi phí trễ
**Story:** As the Finance Controller (Marcos), I want late-delivery cost in one report, so that I can compare it with the cost of the solution.
**Traces to:** BR-017 | **Size:** M | **UC:** UC-05
- **AC-1:** **Given** kỳ báo cáo quý, **When** Marcos mở báo cáo, **Then** báo cáo hiển thị chi phí trễ theo hạng mục (ticket, hoàn hàng, phạt SLA) và ghi rõ từng hạng mục là số thật hay giả định.
- **AC-2:** **Given** có số phạt SLA từ hợp đồng, **When** Marcos nhập số, **Then** báo cáo thay giả định bằng số hợp đồng và ghi nhật ký thay đổi.

## EP-06 Reporting and KPI

### US-029 Báo cáo lane có tỷ lệ và số lượng
**Story:** As the Head of Transportation (Fernanda), I want a lane view showing both late rate and late order count, split between peak and other months, so that a high rate on a small lane is not mistaken for a large problem.
**Traces to:** BR-018 | **Size:** M | **UC:** UC-09
- **AC-1:** **Given** dữ liệu theo bang, **When** Fernanda mở báo cáo, **Then** mỗi bang hiển thị tỷ lệ trễ, số đơn trễ và hai tỷ lệ riêng cho tháng spike và ngoài spike.
- **AC-2:** **Given** bang có dưới 30 đơn trong kỳ, **When** Fernanda mở báo cáo, **Then** bang đó hiển thị "không đủ mẫu".

### US-030 Báo cáo khoảng đệm ngày hứa
**Story:** As the Head of Transportation (Fernanda), I want the gap between promised date and actual delivery time per lane, including the slow tail, so that I can decide on promise dates with evidence.
**Traces to:** BR-019 | **Size:** M | **UC:** UC-09
- **AC-1:** **Given** dữ liệu giao hàng của quý, **When** Fernanda mở báo cáo, **Then** mỗi lane hiển thị ngày hứa trung vị, thời gian giao thực tế trung vị và p90, và chênh lệch p90 so với ngày hứa.
- **AC-2:** **Given** báo cáo, **When** Fernanda tìm chức năng đổi ngày hứa, **Then** hệ thống không có chức năng này (BRL-020).

### US-031 Từ điển KPI dùng chung
**Story:** As a Data Analyst (Lucas), I want one KPI dictionary with the agreed definition of "late", so that every report gives the same number.
**Traces to:** BR-020 | **Size:** S | **UC:** không có UC riêng (xem BRL-001, NFR-014)
- **AC-1:** **Given** bộ dữ liệu thử có tỷ lệ trễ tính độc lập theo BRL-001 là 7.73%, **When** Lucas chạy báo cáo hệ thống, **Then** tỷ lệ hiển thị là 7.73% (NFR-014).
- **AC-2:** **Given** Lucas mở từ điển KPI, **When** xem mục "trễ", **Then** mục này ghi định nghĩa BRL-001, múi giờ và nguồn D-006.
- **AC-3:** **Given** bộ dữ liệu thử có 3 lô có dấu thời gian sai thứ tự (BRL-016), **When** hệ thống tính tỷ lệ trễ, **Then** 3 lô này bị loại khỏi cả tử số lẫn mẫu số và số lô bị loại hiển thị cạnh KPI (phần tối thiểu này thuộc US-031 ở R1; báo cáo DQ hằng tuần là US-008).

## EP-07 Platform Administration

### US-032 Cấu hình tham số quy tắc
**Story:** As a System Administrator (SH-07), I want to change rule parameters with an approval and a log, so that thresholds can be tuned without code changes.
**Traces to:** BR-007, BR-009, BR-013 | **Size:** M | **UC:** UC-06
- **AC-1:** **Given** Admin đổi ngưỡng N của PICKED_UP từ 72 sang 60 giờ, **When** Fernanda phê duyệt, **Then** giá trị mới có hiệu lực từ thời điểm hiệu lực đã chọn và nhật ký ghi giá trị trước là 72 và sau là 60.
- **AC-2:** **Given** Admin nhập giá trị ngoài miền hợp lệ, **When** lưu, **Then** hệ thống từ chối và nêu miền hợp lệ.
- **AC-3:** **Given** Admin chọn mô phỏng 30 ngày, **When** chạy, **Then** hệ thống hiển thị số cờ sẽ thay đổi mà chưa áp dụng.

### US-033 Phân quyền và nhật ký kiểm toán
**Story:** As a Legal / DPO (SH-13), I want role-based access and an immutable audit log, so that customer data and decisions can be audited.
**Traces to:** BR-010, BR-014 | **Size:** M | **UC:** không có UC riêng (xem NFR-007, NFR-009)
- **AC-1:** **Given** người dùng vai trò Executive, **When** mở lô, **Then** tên và liên hệ khách bị ẩn (NFR-007).
- **AC-2:** **Given** một hành động đổi trạng thái hoặc leo thang, **When** hoàn tất, **Then** nhật ký có người thực hiện, thời điểm, giá trị trước và sau, và không có chức năng sửa bản ghi (NFR-009).

## Coverage

| BR | Story |
|---|---|
| BR-001 | US-001, US-002 |
| BR-002 | US-003, US-004, US-005 |
| BR-003 | US-006 |
| BR-004 | US-007 |
| BR-005 | US-008 |
| BR-006 | US-009, US-010 |
| BR-007 | US-011, US-012, US-032 |
| BR-008 | US-010, US-013 |
| BR-009 | US-014, US-015, US-016, US-032 |
| BR-010 | US-017, US-018, US-033 |
| BR-011 | US-019 |
| BR-012 | US-002, US-020 |
| BR-013 | US-021, US-022, US-023, US-032 |
| BR-014 | US-024, US-033 |
| BR-015 | US-025 |
| BR-016 | US-026, US-027 |
| BR-017 | US-028 |
| BR-018 | US-029 |
| BR-019 | US-030 |
| BR-020 | US-031 |
| BR-021 | US-034 |

Tổng: 34 story (US-034 thêm theo CR-001), 7 epic; mọi BR (BR-001..BR-021) có ít nhất một story.

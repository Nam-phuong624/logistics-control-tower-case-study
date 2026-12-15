---
id: BRL-DOC-001
title: Business Rules Catalogue
version: 1.2
status: Draft
author: Lead BA
date: 2027-03-19
related: [BRD-001, TOBE-001, AR-001, RACI-001, ELS-001, DEC-LOG]
---

# Business Rules Catalogue

> **SIMULATED / giả định:** các tham số đánh dấu *(giả định)* là giả định của BA chưa được Atlas xác nhận; chúng được ghi trong D-044 và phải được hiệu chỉnh bằng dữ liệu thật hoặc xác nhận của chủ sở hữu. Tham số lấy từ dữ liệu thật ghi *(thật)*, từ lớp giả lập ghi *(SIMULATED)* kèm nguồn. Lớp sự kiện giả lập có khoảng cách giữa các sự kiện được nội suy (D-025), nên ngưỡng rút ra từ đó chỉ là điểm khởi đầu, không phải bằng chứng vận hành.

Tài liệu này **định nghĩa** BRL-001..BRL-021 (một ID chỉ định nghĩa ở một file). BR là upstream (BRD-001). Các số liệu tham số tính bằng `src/analysis/nfr_sizing.py` (kết quả: `deliverables/06-requirements/params/`).

## Business Rules

Loại: **computation** (công thức), **constraint** (ràng buộc bắt buộc), **inference** (suy ra trạng thái hoặc cờ), **escalation** (chuyển cấp theo thời gian hoặc điều kiện).

| ID | Statement | Type | Tham số | Nguồn tham số | Traces to |
|---|---|---|---|---|---|
| BRL-001 | Một đơn đã giao là **trễ** khi ngày giao thực tế (cấp ngày, theo múi giờ BRL-012) lớn hơn ngày giao dự kiến (cấp ngày). Không so sánh ở mức giờ. | computation | Mức so sánh: ngày | D-006 (thật; Y-real) | BR-020, BR-006, BR-018 |
| BRL-002 | **Trạng thái SLA** của lô chưa giao: **LATE** khi ngày hiện tại lớn hơn ngày giao dự kiến; **AT_RISK** khi chưa LATE và (a) số ngày còn lại tới ngày giao dự kiến nhỏ hơn R(vùng đích, sự kiện gần nhất) hoặc (b) có exception NO_SCAN (BRL-003) đang mở, hoặc có exception loại bất kỳ đã quá hạn xử lý (BRL-006); còn lại **ON_TRACK**. **Cờ seller muộn (BRL-010) không tự gây AT_RISK**: precision của nó chỉ 22.43% (nhiễu), nên chỉ hiển thị riêng. Lô đã giao có trạng thái theo BRL-001. | inference | R(vùng, sự kiện) là số ngày p90 còn lại tới khi giao. **Giá trị khởi điểm cho sự kiện PICKED_UP: 18.95 ngày** (p90 pickup đến khách, toàn bộ). Các sự kiện khác và từng vùng: hiệu chỉnh ở T14, T15; tín hiệu trong vận chuyển là **giả thuyết** | AR-001 (thật; Finding 8); đo recall, precision song song | BR-007, BR-009 |
| BRL-003 | Lô đang vận chuyển mà **không có sự kiện mới trong N giờ** kể từ sự kiện trước thì tạo **exception NO_SCAN**: exception được tạo khi khoảng cách **lớn hơn N giờ** (đúng bằng N chưa tạo). N tính theo **giờ lịch** (không theo giờ làm việc, vì carrier vận hành liên tục) và phụ thuộc loại sự kiện trước (xem bảng bên dưới). | inference | N theo giai đoạn, giá trị khởi điểm = p95 khoảng cách làm tròn lên 12 giờ (*giả định*) | `deliverables/06-requirements/params/gap_by_stage.csv` (SIMULATED) | BR-009, BR-002 |
| BRL-004 | Một lô được giao thất bại **tối đa 2 lần**. Sau lần thất bại thứ 2, lô phải được **hoàn về seller** hoặc chuyển người có thẩm quyền theo BRL-007 quyết định; không được xếp lần giao thứ 3 nếu thiếu phê duyệt. | constraint | Số lần tối đa = 2 | **Giả định thiết kế, chờ OQ-03** (điều khoản hợp đồng carrier). Dữ liệu giả lập được sinh với tối đa 2 lần nên nhất quán với giả định, nhưng không phải bằng chứng (SIMULATED, D-016) | BR-011 |
| BRL-005 | **Mức ưu tiên exception:** **P1** khi loại là LOST hoặc lô đã LATE; **P2** khi lô AT_RISK hoặc loại DAMAGED, MISROUTED; **P3** các trường hợp còn lại. Khi nhiều điều kiện cùng đúng, lấy mức cao nhất. | inference | Ba mức, điều kiện như trên (*giả định*) | `09_exception_detect_resolve.csv` (SIMULATED, loại exception); D-044 | BR-009 |
| BRL-006 | **Hạn xử lý và leo thang:** hạn xử lý tính theo giờ làm việc (BRL-013). Khi quá hạn, leo cấp 1; khi quá gấp đôi hạn, leo cấp 2. Mỗi lần leo thang tạo nhật ký và thông báo cho người nhận. | escalation | Xem ma trận bên dưới (*giả định*) | Trung vị từ phát hiện tới xử lý 20.61 giờ (SIMULATED, `09_exception_detect_resolve.csv`); RACI-001 | BR-009, BR-010 |
| BRL-007 | **Thẩm quyền:** Hub Ops đề xuất reattempt; **Vận tải phê duyệt** đổi carrier giữa chặng (reroute); **hoàn hàng về seller** do Hub Ops quyết định sau lần giao thất bại thứ 2 và ghi cho Seller Success. Khi OQ-08 chưa được xác nhận, áp dụng mặc định này. | constraint | Chủ sở hữu theo hành động | RACI-001; OQ-08 (mở); D-044 | BR-010, BR-008 |
| BRL-008 | **Thông báo hai mức cho khách:** mức 1 "có thể chậm" khi lô AT_RISK theo BRL-002 hơn 24 giờ; mức 2 "chắc chắn chậm" khi lô LATE, hoặc có exception P1 chưa xử lý quá hạn. Ở giai đoạn thử, CS duyệt mức 1 trước khi gửi. | inference | Chờ AT_RISK 24 giờ trước mức 1; giai đoạn thử 4 tuần (*giả định*) | C-01 (ELS-001); Finding 4, AR-001 (thật: trễ 1 đến 3 ngày đã có 32.18% chấm 1 đến 2 sao) | BR-013 |
| BRL-009 | **Giới hạn tần suất thông báo:** tối đa 1 thông báo mỗi mức cho mỗi lô, tối đa 2 thông báo cho một lô; không gửi từ 21:00 đến 08:00 giờ America/Sao_Paulo (gửi lúc 08:00 sáng hôm sau). | constraint | 1 mỗi mức; 2 tổng; cửa sổ 08:00 đến 21:00 (*giả định*) | F-07, R-03 (cảnh báo thừa); D-044 | BR-013 |
| BRL-010 | Đơn mà **hạn bàn giao của seller đã qua** (`shipping_limit_date`) và chưa có sự kiện pickup phải được gắn **cờ seller muộn** và đưa vào danh sách hằng ngày của Seller Success. Cờ là tín hiệu bổ sung, không đủ để một mình quyết định AT_RISK. | inference | Cờ ngay khi hạn qua; precision 22.43%, recall 24.77% (rule R1) | `11_early_warning_feasibility.csv`; `07_seller_handover_vs_late.csv` (thật; tương quan, D-041) | BR-003 |
| BRL-011 | **Hai phép đo, cùng trần 8.0% (BRL-001, đơn đã giao).** (a) **KPI mục tiêu G-01 (chỉ báo trễ):** tỷ lệ trễ theo **cohort tháng mua**; tháng lớn hơn 8.0% là tháng spike; chỉ chốt sau khi phần lớn đơn của tháng đã giao. (b) **Cảnh báo trong tháng (chỉ báo sớm):** tỷ lệ trễ tích lũy trên các đơn **được giao trong tháng giao hiện tại**; khi vượt 8.0% với ít nhất 300 đơn đã giao, gửi cảnh báo cho COO và Vận tải và kích hoạt playbook. Tính lại **hằng ngày lúc 06:00 America/Sao_Paulo**; cảnh báo gửi **trước 09:00 cùng ngày**. Hai cohort cho tháng spike khác nhau (xem ghi chú bên dưới). | computation | Trần 8.0%; cỡ mẫu tối thiểu 300 đơn (*giả định*); tính lại hằng ngày 06:00 | D-011 (thật, cohort mua: 3 trên 20 tháng vượt, `01_otd_by_month.csv`); cohort giao: 4 trên 20 tháng vượt (`deliverables/06-requirements/params/late_by_delivery_vs_purchase_month.csv`); CHARTER-001 G-01 | BR-006, BR-008, BR-018 |
| BRL-012 | Mọi ngày và giờ được **lưu ở UTC và so sánh, hiển thị theo múi giờ America/Sao_Paulo**. Ranh giới ngày (BRL-001, BRL-006, BRL-009) tính theo múi giờ này. | constraint | Múi giờ America/Sao_Paulo | Charter (Brazil); D-044 | BR-020, BR-006 |
| BRL-013 | **Giờ làm việc và lịch nghỉ:** giờ làm việc là thứ Hai đến thứ Bảy, 08:00 đến 20:00; hạn xử lý exception (BRL-006) không tính giờ ngoài khung và các ngày nghỉ lễ quốc gia trong danh sách bên dưới. Lịch do Hub Ops duy trì và xác nhận hằng năm. Đồng hồ SLA giao hàng của khách (BRL-001) **không** bị tạm dừng bởi ngày lễ. | constraint | Khung giờ (*giả định*); danh sách lễ năm 2027 | Lịch lễ quốc gia Brazil (thông tin công khai, Hub Ops xác nhận) | BR-009, BR-010 |
| BRL-014 | Carrier chỉ được **so sánh trong cùng bang đích hoặc vùng**, và mỗi số liệu phải kèm số lô. Ô có **dưới 30 lô** hiển thị "không đủ mẫu", không xếp hạng. | constraint | Cỡ mẫu tối thiểu 30 | Cùng ngưỡng ô tối thiểu của SDS-001 GR-11 (30 shipment); F-09 | BR-015 |
| BRL-015 | **Chế tài carrier theo ba bước:** (1) cảnh báo kèm dòng thời gian bằng chứng; (2) carrier có **5 ngày làm việc** để phản hồi; (3) chế tài chỉ áp dụng khi **Finance phê duyệt**. Không có chế tài tự động. | escalation | 5 ngày làm việc phản hồi (*giả định*) | C-02 (ELS-001); OQ-01 | BR-016 |
| BRL-016 | Bản ghi có **dấu thời gian sai thứ tự** (ví dụ pickup trước approved) bị gắn cờ DQ và **loại khỏi KPI** cho tới khi được sửa. | constraint | Thứ tự các mốc chuẩn | 1.40% đơn đã giao có pickup trước approved (thật, `17_reconcile_misc.csv`) | BR-005 |
| BRL-017 | Đơn **nhiều seller** hiển thị trạng thái theo **mặt hàng**; trạng thái SLA của đơn là mức xấu nhất trong các mặt hàng. Mặc định tạm thời cho tới khi OQ-05 được trả lời. | computation | Mức xấu nhất (LATE > AT_RISK > ON_TRACK) | OQ-05 (mở); D-044 | BR-001, BR-012 |
| BRL-018 | **Mốc bắt đầu SLA** của đơn thanh toán bằng boleto là thời điểm **thanh toán được duyệt** (`order_approved_at`), không phải lúc tạo đơn. Mặc định tạm thời cho tới khi OQ-04 được trả lời. | constraint | Mốc: order_approved_at | OQ-04 (mở); D-044 | BR-006, BR-007 |
| BRL-019 | Thông báo chủ động chỉ được gửi khi **Legal / DPO đã phê duyệt căn cứ pháp lý**; nội dung chỉ gồm tên gọi, mã đơn, trạng thái và ngày dự kiến mới; không gửi dữ liệu cá nhân khác và không chia sẻ dữ liệu khách cho carrier ngoài mức cần để giao hàng. Mọi thông báo được ghi nhật ký. | constraint | Danh sách trường nội dung | F-11, R-04, OQ-06 (mở) | BR-014, BR-013 |
| BRL-020 | Hệ thống **không tự thay đổi ngày giao hứa** cho khách; ngày hứa chỉ được đổi theo quyết định của COO và Vận tải. Báo cáo khoảng đệm theo lane chỉ cung cấp đầu vào. | constraint | Không áp dụng | C-05; OQ-02; D-038 | BR-019 |
| BRL-021 | **Đổi lịch giao tự phục vụ:** khách chỉ được đổi lịch qua link riêng **một lần cho mỗi lần giao thất bại**; yêu cầu đổi lịch được tính là **lần giao tiếp theo** theo BRL-004 (lô đã thất bại 2 lần thì không được đổi). Link hết hạn sau **72 giờ**. Ngày chọn nằm trong **3 ngày làm việc** kế tiếp theo lịch BRL-013 và chỉ được hiển thị là "đã xếp" sau khi Operator xác nhận với carrier. Tin nhắn chứa link là thông báo chủ động và chịu cổng pháp lý BRL-019. | constraint | Hạn link 72 giờ; cửa sổ 3 ngày làm việc | **Giả định thiết kế (SIMULATED), CR-001, D-057**; chưa kiểm với carrier thật (OQ-03) | BR-021 |

### Ngưỡng không có sự kiện theo giai đoạn (BRL-003)

N (giờ lịch) = p95 khoảng cách tới sự kiện kế tiếp, làm tròn lên 12 giờ. Dữ liệu là lớp **SIMULATED** có khoảng cách nội suy (D-025); các giá trị là điểm khởi đầu để kiểm thử và phải được thay bằng dữ liệu thật của Atlas và theo từng carrier (src: `deliverables/06-requirements/params/gap_by_stage.csv`).

| Sau sự kiện | Trung vị (giờ) | p95 (giờ) | N khởi điểm (giờ) |
|---|---|---|---|
| PICKED_UP | 16.73 | 62.73 | 72 |
| HUB_IN | 12.27 | 48.38 | 60 |
| HUB_OUT | 0.82 | 156.08 | 168 |
| LINEHAUL_DEPART | 91.20 | 294.06 | 300 |
| ARRIVED_DEST_HUB | 56.70 | 192.89 | 204 |
| OUT_FOR_DELIVERY | 19.98 | 77.93 | 84 |
| DELIVERY_ATTEMPT_FAILED | 52.53 | 232.45 | 240 |

**Ý nghĩa vận hành của từng ngưỡng:** PICKED_UP, HUB_IN, HUB_OUT, LINEHAUL_DEPART, ARRIVED_DEST_HUB: lô không có chuyển tiếp trong khoảng này được coi là kẹt. **OUT_FOR_DELIVERY (84 giờ) và DELIVERY_ATTEMPT_FAILED (240 giờ) không có ý nghĩa vận hành**: trong thực tế một lô đang giao phải xong trong một đến hai ngày và một lần giao thất bại phải có lần giao lại sớm; các giá trị p95 lớn ở trên là hệ quả của việc nội suy thời điểm sự kiện giữa pickup và giao thật (D-025), không phải hành vi carrier. Hai giá trị này chỉ dùng để kiểm thử và **phải được thay bằng mục tiêu vận hành** (ví dụ hết ngày làm việc kế tiếp cho OUT_FOR_DELIVERY) **khi có dữ liệu thật và xác nhận của carrier (OQ-03)**; đặt 24 giờ trên dữ liệu giả lập sẽ gắn cờ khoảng 45% lượt OUT_FOR_DELIVERY (trung vị 19.98 giờ) và gây quá tải cảnh báo.

**Khối lượng cảnh báo kỳ vọng:** ở p95 mỗi chuyển tiếp có khoảng 5% khả năng sinh exception NO_SCAN; trên 521,690 chuyển tiếp của lớp giả lập, đó là khoảng 26,085 exception (tính từ cột n của `gap_by_stage.csv`), tức cỡ vài chục mỗi ngày nếu chia theo khoảng 20 tháng (ước lượng bậc độ lớn, không phải dự báo). Con số này là rủi ro quá tải của Hub Ops (SH-03, R-03); ngưỡng cần được hiệu chỉnh ở T15 bằng đo thực tế.

### Ma trận leo thang (BRL-006)

Giờ là **giờ làm việc** theo BRL-013. Giá trị là *giả định* (D-044); hạn P2 lấy gần trung vị từ phát hiện tới xử lý 20.61 giờ (SIMULATED).

| Mức | Hạn xử lý | Leo cấp 1 khi quá hạn (người nhận) | Leo cấp 2 khi quá 2× hạn (người nhận) |
|---|---|---|---|
| P1 | 4 giờ | Hub Operations Manager (SH-03) | Head of Transportation (SH-02) |
| P2 | 24 giờ | Hub Operations Manager (SH-03) | Head of Transportation (SH-02) |
| P3 | 48 giờ | Trưởng ca Control Tower | Hub Operations Manager (SH-03) |

### Lịch nghỉ lễ quốc gia năm 2027 (BRL-013)

Danh sách công khai; Hub Ops xác nhận trước 2027-01-04 hằng năm. Carnaval (Thứ Hai và Thứ Ba) và Corpus Christi chỉ là ngày nghỉ theo thông lệ ở nhiều bang, không bắt buộc toàn quốc; coi là nghỉ nếu Hub Ops xác nhận cho từng hub.

| Ngày | Tên |
|---|---|
| 2027-01-01 | Confraternização Universal |
| 2027-02-08, 2027-02-09 | Carnaval |
| 2027-03-26 | Sexta-feira Santa |
| 2027-04-21 | Tiradentes |
| 2027-05-01 | Dia do Trabalho |
| 2027-05-27 | Corpus Christi |
| 2027-09-07 | Independência |
| 2027-10-12 | Nossa Senhora Aparecida |
| 2027-11-02 | Finados |
| 2027-11-15 | Proclamação da República |
| 2027-11-20 | Consciência Negra |
| 2027-12-25 | Natal |

Lưu ý: ngày go-live 2027-03-29 là Thứ Hai sau Sexta-feira Santa. Đợt cao điểm cuối năm (2027-11) trùng ba ngày lễ (Finados, Proclamação, Consciência Negra); hạn xử lý exception của BRL-006 cần xem xét thêm nhân lực trực ở giai đoạn này (liên quan BR-008).

### Ghi chú về cohort của trần 8.0% (BRL-011)

Tháng spike của G-01 (D-011, charter) được tính theo **tháng mua** của đơn: 2017-11 (12.40%), 2018-02 (14.13%), 2018-03 (18.96%). Theo **tháng giao** (đơn được giao trong tháng), tỷ lệ trễ vượt 8.0% ở 2017-12 (8.76%), 2018-01 (9.43%), 2018-03 (13.14%) và 2018-04 (17.07%) (src: `deliverables/06-requirements/params/late_by_delivery_vs_purchase_month.csv`, thật). Chỉ 2018-03 trùng nhau. Lý do: đơn mua trong tháng spike được giao muộn, nên đẩy tỷ lệ trễ của các tháng giao kế tiếp. Hệ quả: cảnh báo trong tháng (b) là **chỉ báo sớm theo thời điểm giao**, không báo trước tháng mua nào sẽ là spike; nó cho phép Vận tải phản ứng khi các đơn trễ đang được giao, không phải trước đó. Việc chọn cohort nào làm KPI chính thức của G-01 được giữ là cohort tháng mua (D-011, CHARTER-001); xem D-045.

## Rule coverage

| BR | BRL |
|---|---|
| BR-001 | BRL-017 |
| BR-002 | BRL-003 |
| BR-003 | BRL-010 |
| BR-004 | (chưa có quy tắc riêng: chỉ đo; ngưỡng đặt sau khi có dữ liệu thật, PP-09) |
| BR-005 | BRL-016 |
| BR-006 | BRL-001, BRL-011, BRL-012, BRL-018 |
| BR-007 | BRL-002, BRL-018 |
| BR-008 | BRL-007, BRL-011 |
| BR-009 | BRL-003, BRL-005, BRL-006, BRL-013 |
| BR-010 | BRL-006, BRL-007 |
| BR-011 | BRL-004 |
| BR-012 | BRL-017 |
| BR-013 | BRL-008, BRL-009, BRL-019 |
| BR-014 | BRL-019 |
| BR-015 | BRL-014 |
| BR-016 | BRL-015 |
| BR-017 | (báo cáo tổng hợp; không có quy tắc nghiệp vụ riêng) |
| BR-018 | BRL-001, BRL-011 |
| BR-019 | BRL-020 |
| BR-020 | BRL-001, BRL-012 |
| BR-021 | BRL-004, BRL-009, BRL-013, BRL-019, BRL-021 |

## Open parameters

| Tham số | Trạng thái | Câu hỏi mở |
|---|---|---|
| R(vùng, sự kiện) của BRL-002 | Chỉ có giá trị cho PICKED_UP; còn lại chờ hiệu chỉnh | AR-001 Finding 8; T14, T15 |
| Mốc bắt đầu SLA boleto (BRL-018) | Mặc định tạm thời | OQ-04 |
| Hiển thị đơn nhiều seller (BRL-017) | Mặc định tạm thời | OQ-05 |
| Căn cứ LGPD (BRL-019) | Chưa có phê duyệt | OQ-06 |
| Thẩm quyền reroute (BRL-007) | Mặc định tạm thời | OQ-08 |
| Mức phạt SLA hợp đồng (BRL-015) | Chưa có | OQ-01 |

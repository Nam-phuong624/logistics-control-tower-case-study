---
id: TOBE-001
title: To-Be Process – Control Tower (Phase 1 scope)
version: 1.1
status: Draft
author: Lead BA
date: 2027-01-25
related: [ASIS-001, PP-REG-001, RCA-001, AR-001, ELS-001, CHARTER-001]
---

# To-Be Process

> **SIMULATED:** thiết kế dựa trên phỏng vấn **SIMULATED** (ELS-001) và kết quả phân tích dữ liệu (AR-001). Các số liệu trích từ `deliverables/04-analysis/results/*.csv` (nhãn REAL hoặc SIMULATED giữ nguyên theo AR-001). Thiết kế này là mục tiêu cho phương án được khuyến nghị ở `options-analysis.md` và chỉ được triển khai nếu cổng go/no-go tuần 6 được thông qua; phần quy trình không cần công cụ mới (OPT-A) có thể bắt đầu ngay.

## Design Principles

| # | Nguyên tắc | Ý nghĩa thiết kế | Giải quyết |
|---|---|---|---|
| DP-1 | **Exception-based management** | Operator chỉ xem lô cần hành động trong ca, xếp theo mức rủi ro, thay vì rà toàn bộ danh sách in; mỗi cảnh báo có chủ sở hữu và hạn xử lý | PP-01, RC-01, RC-02; xung đột C-01 (cảnh báo thừa) |
| DP-2 | **Single source of truth cho tracking** | Một dòng thời gian sự kiện chuẩn hóa cho mỗi shipment, từ mọi nguồn (hub scan, API, CSV, nhập tay chuẩn hóa); CS, Hub Ops, Vận tải cùng dùng | PP-02, PP-03, RC-01, RC-04 |
| DP-3 | **Proactive communication** | Thông báo cho khách theo ngưỡng và hai mức ("có thể chậm" và "chắc chắn chậm"), qua kênh khách chọn, tuân thủ LGPD | PP-10, PP-02, RC-08; C-01 |
| DP-4 | **Data-driven carrier management** | Scorecard theo carrier và theo bang, so sánh trong cùng vùng; có giai đoạn cảnh báo và quyền phản hồi của carrier trước chế tài | PP-08, PP-11, RC-07; C-02 |
| DP-5 | **Quản lý theo hai tầng KPI** | Một KPI tổng cho COO (tỷ lệ trễ theo tháng so với trần 8.0%) cùng KPI theo lane cho Vận tải; số lượng đơn trễ đi kèm tỷ lệ | PP-04, PP-05, RC-05; C-04 |
| DP-6 | **Phát hiện sớm ở first-mile** | Theo dõi hạn bàn giao của seller và gắn cờ khi quá hạn mà chưa có pickup | PP-06, RC-03 |
| DP-7 | **Không thêm việc nhập liệu** | Chuẩn hóa nhập tay thay vì thêm trường; ưu tiên tích hợp tự động carrier có API | PP-03; F-12 |
| DP-8 | **Thiết kế theo giới hạn dữ liệu** | Cờ SLA dùng thêm tín hiệu trong vận chuyển (giả thuyết cần kiểm), vì sáu quy tắc đơn giản chỉ tại pickup không đạt mục tiêu G-03 (precision cao nhất 32.82% ở R2 nhưng recall chỉ 15.55%; recall cao nhất 65.79% ở R4 với precision 14.32%; không quy tắc nào gần 80% và 40%; in-sample; src: `deliverables/04-analysis/results/11_early_warning_feasibility.csv`) | PP-01, RC-02; G-03 |

## To-Be Level 1

Quy ước theo `docs/conventions.md`: `([Start/End])`, `[Task]`, `{Gateway}`, `[(Data store)]`. Nhãn **AUTO** là tự động hóa, **ALERT** là điểm sinh cảnh báo, **MANUAL** còn lại thủ công có chủ ý.

```mermaid
flowchart LR
    S1([Đơn được duyệt]) --> T0["0. Ngày hứa theo lane, theo dõi khoảng đệm p90 MANUAL"]
    T0 --> T1["1. Atlas lấy hàng tại seller ALERT: quá hạn bàn giao"]
    T1 --> T2["2. Quét hub gốc AUTO: sự kiện chuẩn hóa"]
    T2 --> DS[("Dòng thời gian sự kiện của lô")]
    T2 --> G1{"Cùng hub đích?"}
    G1 -- Không --> T3["3. Line-haul AUTO: sự kiện hub"]
    G1 -- Có --> T4
    T3 --> T4["4. Last-mile, carrier đẩy sự kiện qua API, CSV hoặc biểu mẫu chuẩn"]
    T4 --> DS
    DS --> R{"Quy tắc cờ rủi ro AUTO"}
    R -- AT_RISK --> A1["5. ALERT cho Hub Ops: hàng đợi ưu tiên"]
    R -- AT_RISK, vượt ngưỡng --> A2["6. ALERT cho CS: thông báo khách hai mức"]
    R -- Bình thường --> G2
    A1 --> X["7. Xử lý ngoại lệ: reattempt, reroute, claim"]
    X --> G2{"Giao thành công?"}
    T4 --> G2
    G2 -- Có --> E1([Đã giao])
    G2 -- "Thất bại, còn lượt" --> RA["7b. Reattempt: tối đa 2 lần giao, hẹn lại với khách"]
    RA --> T4
    G2 -- "Thất bại, hết lượt" --> RT["7c. Hoàn hàng về seller"]
    RT --> E2([Hoàn về seller])
    DS --> K["8. Dashboard hai tầng và scorecard carrier AUTO"]
    K --> M["9. Họp giao ban và xử lý carrier, có giai đoạn cảnh báo"]
```

## To-Be Level 2

### (a) Phát hiện sớm và xử lý ngoại lệ, exception-based

```mermaid
flowchart TB
    subgraph Carrier["Lane: Carrier và Seller"]
        C1["Đẩy sự kiện: API, CSV hoặc biểu mẫu chuẩn"]
        C2["Phản hồi yêu cầu xử lý"]
    end
    subgraph System["Lane: Control Tower, tự động"]
        S1["Chuẩn hóa mã trạng thái AUTO"] --> S2[("Dòng thời gian sự kiện")]
        S2 --> S3{"Kiểm tra: quá hạn bàn giao hoặc sắp quá hạn hứa?"}
        S3 -- Có --> S4["Tạo cảnh báo ALERT, mức rủi ro, chủ sở hữu, hạn xử lý"]
        S3 -- Không --> S2
        S2 --> S5["Gắn cờ DQ khi dấu thời gian sai thứ tự AUTO"]
    end
    subgraph HubOps["Lane: Hub Operations"]
        H1["Xem hàng đợi ưu tiên đầu ca"] --> H2{"Cần hành động?"}
        H2 -- Reattempt --> H3["Liên hệ carrier xếp lại lần giao, tối đa 2 lần; hết lượt thì hoàn hàng"]
        H2 -- Reroute --> H4["Đề xuất đổi carrier cho Vận tải"]
        H2 -- Không --> H5["Đóng cảnh báo, ghi lý do"]
    end
    subgraph Transport["Lane: Vận tải"]
        T1{"Phê duyệt đổi carrier?"} -- Có --> T2["Cập nhật carrier và ghi sự kiện"]
        T1 -- Không --> T3["Giữ carrier, ghi lý do"]
    end
    C1 --> S1
    S4 --> H1
    H3 --> C2
    C2 -. "lần giao lại là sự kiện last-mile mới" .-> C1
    H4 --> T1
    T2 --> S2
    T3 --> H5
    C2 --> S2
    H5 --> E1([Cảnh báo được đóng])
```

**Giao thất bại và reattempt:** nhánh 7b và 7c ở Level 1 nối lại last-mile (bước 4) khi còn lượt; dữ liệu giả lập cho thấy tối đa 2 lần thất bại mỗi lô, thành công ngay lần đầu 97.32% (2,619 lô thất bại lần đầu, 182 lô thất bại từ 2 lần, 75 lô hoàn về seller; src: `deliverables/03-as-is/metrics/sim_last_mile.csv`, SIMULATED). Tỷ lệ giao thành công lần đầu là đầu vào cho T12 (KPI) và chỉ là tham số thiết kế của bộ sinh dữ liệu (D-016), không phải bằng chứng về Atlas.

**Điểm tự động hóa:** chuẩn hóa mã trạng thái, kiểm tra quy tắc, tạo cảnh báo, gắn cờ DQ. **Điểm ALERT:** quá hạn bàn giao của seller, AT_RISK trong vận chuyển, đơn có dấu thời gian sai thứ tự. **Ràng buộc từ dữ liệu:** sáu quy tắc đơn giản chỉ tại pickup không đạt G-03 (in-sample); quy tắc AT_RISK nên thử dùng thêm sự kiện trong vận chuyển, đây là giả thuyết cần kiểm với dữ liệu Atlas (AR-001, Finding 8). Cờ first-mile theo hạn seller có precision 22.43% ở recall 24.77%, nên chỉ là tín hiệu bổ sung (src: `11_early_warning_feasibility.csv`, rule R1). Ngưỡng cảnh báo cụ thể thuộc T09, T10 (BRL).

### (b) Thông báo chủ động cho khách và tra cứu WISMO

```mermaid
flowchart TB
    subgraph System["Lane: Control Tower, tự động"]
        S1[("Dòng thời gian sự kiện")] --> S2{"Mức rủi ro?"}
        S2 -- Có thể chậm --> S3["Soạn thông báo mức 1 AUTO, chờ duyệt trong giai đoạn đầu"]
        S2 -- Chắc chắn chậm --> S4["Soạn thông báo mức 2 AUTO"]
        S2 -- Bình thường --> S5["Không gửi"]
        S6["Trang tra cứu trạng thái cho CS"]
    end
    subgraph CS["Lane: Customer Service"]
        C1{"Duyệt gửi?"} -- Có --> C2["Gửi thông báo qua kênh khách chọn ALERT"]
        C1 -- Không --> C3["Giữ lại, ghi lý do"]
        C4["Khách hỏi đơn ở đâu: mở trang tra cứu"] --> C5{"Có thông tin chắc chắn?"}
        C5 -- Có --> C6["Trả lời khách và đóng ticket"]
        C5 -- Không --> C7["Chuyển Hub Ops qua hàng đợi, có SLA nội bộ"]
    end
    subgraph Legal["Lane: Legal và DPO"]
        L1["Phê duyệt chính sách thông báo LGPD, một lần"]
    end
    subgraph HubOps["Lane: Hub Operations"]
        H1["Xử lý yêu cầu và cập nhật trạng thái"]
    end
    L1 -.-> C1
    S3 --> C1
    S4 --> C2
    S1 --> S6
    S6 --> C4
    C7 --> H1
    H1 --> S1
    C2 --> E1([Khách được thông báo])
    C6 --> E2([Ticket đóng])
```

**Điểm tự động hóa và ALERT:** soạn thông báo theo mức, tra cứu một nơi duy nhất, hàng đợi nội bộ có SLA. **Giai đoạn đầu:** CS duyệt thông báo mức 1 để tránh cảnh báo thừa (C-01); sau khi đo precision của cờ thì chuyển sang gửi tự động theo ngưỡng. Trễ 1 đến 3 ngày đã làm 32.18% khách chấm 1 đến 2 sao nên mục tiêu là báo sớm, không chờ trễ nặng (src: `04_review_by_lateness.csv`, REAL).

### (c) Quản lý carrier theo dữ liệu

```mermaid
flowchart TB
    subgraph System["Lane: Control Tower, tự động"]
        S1[("Dòng thời gian sự kiện")] --> S2["Tính scorecard theo carrier và bang AUTO"]
        S2 --> S3{"Dưới ngưỡng thỏa thuận?"}
    end
    subgraph Carrier["Lane: Carrier"]
        R1["Xem scorecard, phản hồi trong thời hạn"]
    end
    subgraph CRM["Lane: Carrier Relationship Manager"]
        M1["Gửi cảnh báo giai đoạn 1 kèm dòng thời gian"] --> M2{"Carrier có phản hồi hợp lệ?"}
        M2 -- Có --> M3["Điều chỉnh số liệu, ghi nhận"]
        M2 -- Không --> M4["Đề xuất chế tài cho Finance"]
    end
    subgraph Fin["Lane: Finance"]
        F1{"Phê duyệt khấu trừ?"} -- Có --> F2["Khấu trừ vào hóa đơn"]
        F1 -- Không --> F3["Ghi nhận, theo dõi kỳ sau"]
    end
    S3 -- Có --> M1
    S3 -- Không --> E0([Không hành động])
    M1 -.-> R1
    R1 --> M2
    M4 --> F1
    M3 --> E1([Kết thúc kỳ])
    F2 --> E1
    F3 --> E1
```

**Ràng buộc từ dữ liệu:** trong dữ liệu giả lập, carrier khác nhau ngay cả khi so cùng vùng (Northeast: C04 13.63% so với C03 7.16%; src: `08_carrier_performance.csv`, SIMULATED), nhưng đó là tham số thiết kế nên chỉ minh họa nguyên tắc so sánh trong cùng bang. Các ngưỡng chế tài là quyết định của Finance và Carrier Manager (C-02).

## Changes vs As-Is

| Bước | As-Is (ASIS-001) | To-Be | PP / RC giải quyết |
|---|---|---|---|
| Đặt ngày hứa (M7) | Ngày hứa theo vùng, trung vị 23.23 ngày so với thực tế 10.22 ngày; COO coi là quyết định kinh doanh | Theo dõi khoảng giữa p90 thực tế và ngày hứa theo lane; đề xuất hiệu chỉnh (giữ hoặc kéo dài ở NE/N, ứng viên rút ngắn ở Southeast). Ngoài phạm vi Phase 1 để quyết định | PP-07; RC-06 |
| First-mile pickup (M6) | Atlas không thấy bàn giao muộn; 9.03% đơn bị ảnh hưởng, trễ 20.82% so với 5.38% | Cờ khi quá `shipping_limit_date` mà chưa có pickup; danh sách seller ngắn mỗi ngày cho Seller Success | PP-06; RC-03 |
| Hub gốc (M1) | Nhập tay sau quét, danh sách in | Sự kiện chuẩn hóa vào dòng thời gian; hàng đợi ưu tiên đầu ca | PP-03, PP-01; RC-01, RC-04 |
| Line-haul (M2) | Giả thuyết lô nằm chờ, không đo được | Sự kiện hub chuẩn hóa để đo thời gian chờ thật; chưa kết luận nút thắt | PP-09; RC-01 |
| Last-mile (M3) | CSV, nhập tay; C04 50.28% nhập tay (SIMULATED) | Carrier có API tích hợp tự động; còn lại CSV hoặc biểu mẫu chuẩn hóa | PP-03; RC-04 |
| Xử lý ngoại lệ (M4) | Phát hiện nhờ carrier hoặc khách báo; 32.64% sau 24 giờ (SIMULATED) | Cảnh báo tự động theo cờ rủi ro, hàng đợi ưu tiên có chủ sở hữu và hạn xử lý | PP-01; RC-01, RC-02 |
| WISMO và thông báo (M5) | 3 đến 4 công cụ; chưa có chính sách thông báo chủ động | Tra cứu một nơi; thông báo hai mức; CS duyệt giai đoạn đầu; Legal phê duyệt chính sách LGPD | PP-02, PP-10; RC-01, RC-08 |
| Báo cáo SLA (M8) | Bảng tính thủ công từ email và file | Scorecard tự động theo carrier và bang; giai đoạn cảnh báo trước chế tài | PP-08, PP-11; RC-07 |
| Năng lực mùa cao điểm (mới) | Không có playbook; Northeast trễ cả ngoài spike (9.77%); hai tháng 2018-02 và 2018-03 chiếm 55.3% đơn trễ trong cửa sổ (src: BC-001; `14_priority_states_spike_split.csv`) | Playbook tháng cao điểm: ngưỡng kích hoạt, tiêu chí đổi carrier và cam kết năng lực theo vùng (GAP-13) | PP-05, PP-04; RC-05 |
| Theo dõi chung | Báo cáo cuối ngày; không KPI theo lane | Dashboard hai tầng: tỷ lệ trễ theo tháng so với trần 8.0% và theo lane, gồm cả tỷ lệ và số lượng đơn trễ, tách tháng spike và ngoài spike; Northeast là mục tiêu thường trực (9.77% ngoài spike), RJ và ES được theo dõi vì RJ có 871 đơn trễ nhưng 68.54% rơi vào hai tháng spike (src: `12_late_volume_by_region.csv`, `14_priority_states_spike_split.csv`) | PP-04, PP-05; RC-05 |
| Chất lượng dữ liệu | 1.40% đơn pickup trước approved | Cờ DQ tự động khi sai thứ tự | PP-12; RC-09 |

## To-Be theo phương án

Mức đạt của từng thành phần To-Be nếu chọn OPT-A (bảng tính, họp giao ban thủ công) và OPT-C (tự xây MVP gọn). Đây là đánh giá thiết kế của BA (chưa có báo giá hay prototype); GAP-09, GAP-10, GAP-11 không liệt kê vì là Out, Could hoặc phụ thuộc vào sự kiện hub chưa có ở cả hai phương án; OPT-B không liệt kê vì mô tả chung, chưa có báo giá hay RFI (xem `options-analysis.md`).

| GAP / thành phần To-Be | OPT-A (thủ công, bảng tính) | OPT-C (tự xây MVP gọn) |
|---|---|---|
| GAP-01 Dòng thời gian sự kiện chung | Một phần: bảng tính chung, nhập tay, không đồng bộ tự động | Đạt: kho sự kiện chuẩn và trang tra cứu |
| GAP-02 Tích hợp carrier, mã trạng thái | Một phần: từ điển mã và biểu mẫu chuẩn; không có API | Đạt cho 2 carrier có API và 1 CSV; còn lại biểu mẫu chuẩn |
| GAP-03 Hàng đợi exception có chủ sở hữu | Một phần: danh sách đầu ca và họp giao ban, không SLA tự động | Đạt: hàng đợi ưu tiên, chủ sở hữu, hạn xử lý |
| GAP-04 Cờ AT_RISK (G-03) | Không đạt: không có tín hiệu trong vận chuyển | Một phần: có chỗ cho quy tắc theo lane; G-03 chưa chứng minh (giả thuyết) |
| GAP-05 Cờ bàn giao muộn seller | Đạt ở mức danh sách hằng ngày (thủ công, trễ theo ngày) | Đạt: cờ tự động theo `shipping_limit_date` |
| GAP-06 Dashboard hai tầng | Một phần: báo cáo tháng bằng bảng tính; KPI theo lane thủ công | Đạt: dashboard theo tháng và lane, tách spike |
| GAP-07 Thông báo chủ động hai mức | Một phần: mẫu email gửi tay, chỉ ở giai đoạn thử | Đạt ở mức email theo quy tắc; kênh khác sau |
| GAP-08 Scorecard carrier | Một phần: scorecard bảng tính hằng tháng | Đạt: scorecard theo carrier và bang kèm số mẫu |
| GAP-12 Vai trò sở hữu | Đạt: vai trò và quy trình ca không cần công cụ | Đạt |
| GAP-13 Playbook spike và hành động theo vùng | Đạt ở mức tài liệu và họp; không có dữ liệu năng lực tự động | Một phần: dashboard cảnh báo vượt trần; quyết định năng lực vẫn do con người |

Hệ quả: OPT-A phủ đầy đủ 3 trên 10 thành phần (GAP-05, GAP-12, GAP-13) và không đạt GAP-04; OPT-C phủ đầy đủ 8 trên 10 (hai còn lại là một phần: GAP-04, GAP-13); OPT-C phủ toàn bộ các GAP Must nhưng G-03 vẫn là giả thuyết. Đây là cơ sở của bộ lọc must-have trong `options-analysis.md`.

## Xung đột đã xử lý trong thiết kế

| Xung đột (ELS-001) | Cách thiết kế xử lý |
|---|---|
| C-01 CS và Hub Ops về cảnh báo | Hai tầng: hàng đợi nội bộ chặt cho Hub Ops; thông báo khách hai mức, CS duyệt giai đoạn đầu |
| C-02 Phạt và quan hệ carrier | Giai đoạn cảnh báo kèm dòng thời gian, quyền phản hồi, chế tài cần Finance phê duyệt |
| C-03 Phạm vi tích hợp | Phase 1: carrier có API và một carrier CSV; carrier còn lại dùng biểu mẫu chuẩn hóa; Northeast phải có mặt (INT-02 Q10, INT-04 Q10) |
| C-04 KPI tổng và theo lane | Dashboard hai tầng |
| C-05 Ngày hứa | Đề xuất theo dõi và hiệu chỉnh theo lane; quyết định thuộc COO và Vận tải, ngoài Phase 1 |

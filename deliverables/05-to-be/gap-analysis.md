---
id: GAP-REG-001
title: Gap Analysis (As-Is vs To-Be)
version: 1.1
status: Draft
author: Lead BA
date: 2027-01-26
related: [ASIS-001, TOBE-001, PP-REG-001, RCA-001, AR-001]
---

# Gap Analysis

> **SIMULATED:** chỉ phần dữ liệu thật (REAL) trong AR-001 là bằng chứng; còn lại là giả thuyết từ phỏng vấn SIMULATED hoặc dữ liệu giả lập. Mỗi GAP truy được về PP-xx và RC-xx; mọi pain point mức High (PP-01, PP-03, PP-05, PP-06) có ít nhất một GAP. GAP-13 (v1.1) bổ sung hành động về năng lực và carrier theo vùng cho PP-05, PP-04.

## Gap Analysis

Type: Process, People, Technology, Data. Priority dùng cho MVP: **Must** (cần cho G-01..G-04 ở Phase 1), **Should**, **Could**, **Out** (ngoài Phase 1, ghi để quản lý kỳ vọng).

| ID | Current (As-Is) | Future (To-Be) | Gap | Type | Addresses PP / RC | Solution element | Priority |
|---|---|---|---|---|---|---|---|
| GAP-01 | Không có dòng thời gian chung; CS mở 3 đến 4 công cụ cho một ticket WISMO | Một dòng thời gian sự kiện chuẩn hóa cho mỗi shipment, dùng chung cho CS, Hub Ops, Vận tải | Thiếu mô hình sự kiện chuẩn, kho dữ liệu sự kiện và màn hình tra cứu | Technology, Data | PP-02, PP-01, PP-03; RC-01 | Mô hình sự kiện chuẩn (xem SDS-001 làm tham chiếu), trang tra cứu shipment | Must |
| GAP-02 | Carrier gửi trạng thái qua API, CSV, email, nhập tay; MANUAL 10.35% sự kiện (SIMULATED) | Sự kiện từ carrier có API vào tự động; còn lại CSV hoặc biểu mẫu chuẩn hóa; mã trạng thái thống nhất | Thiếu lớp tích hợp carrier và bảng ánh xạ mã trạng thái | Technology | PP-03, PP-08; RC-04 | Adapter cho carrier có API, import CSV, biểu mẫu chuẩn hóa; từ điển mã trạng thái | Must |
| GAP-03 | Exception được phát hiện nhờ carrier hoặc khách báo; 32.64% sau 24 giờ (SIMULATED) | Cảnh báo tự động, hàng đợi ưu tiên có chủ sở hữu và hạn xử lý | Chưa có công cụ hàng đợi exception và quy trình ca; chưa ai sở hữu | Process, Technology | PP-01; RC-01, RC-02 | Hàng đợi exception, quy trình đầu ca, phân loại mức ưu tiên | Must |
| GAP-04 | Không có cờ SLA; sáu quy tắc đơn giản chỉ tại pickup không đạt mục tiêu (precision cao nhất 32.82% ở R2 nhưng recall chỉ 15.55%; recall cao nhất 65.79% ở R4 với precision 14.32%; không quy tắc nào gần 80%/40%; in-sample; src: `11_early_warning_feasibility.csv`, REAL) | Cờ AT_RISK dựa trên sự kiện trong vận chuyển với recall ≥ 80% và precision ≥ 40% (G-03) | Giả thuyết cần kiểm: thêm tín hiệu trong vận chuyển và hiệu chỉnh ngưỡng; G-03 chỉ đo được trên dữ liệu giả lập (D-021, D-038) | Technology, Data | PP-01, PP-10; RC-02 | Quy tắc AT_RISK theo p90 transit từng bang, hiệu chỉnh khi có dữ liệu thật của Atlas | Should |
| GAP-05 | Bàn giao muộn của seller không thấy; 9.03% đơn bị ảnh hưởng, trễ 20.82% so với 5.38% (REAL) | Cờ khi quá hạn bàn giao; danh sách seller ngắn mỗi ngày | Chưa theo dõi hạn bàn giao như mốc SLA; chưa có quy trình nhắc seller | Process, Data | PP-06; RC-03 | Quy tắc cờ first-mile, báo cáo seller hằng ngày cho Seller Success | Must |
| GAP-06 | Báo cáo cuối ngày; không KPI theo lane; trễ dồn vào tháng đột biến (3 trong 20 tháng, REAL) | Dashboard hai tầng: trần 8.0% theo tháng cho COO và KPI theo lane, gồm tỷ lệ và số lượng đơn trễ | Chưa có định nghĩa KPI chung và dashboard; chưa tách tháng spike và ngoài spike; chưa theo dõi RJ, ES nơi nhiều đơn trễ rơi vào hai tháng spike (RJ 68.54%) và Northeast trễ cả ngoài spike (9.77%) | Data, Process | PP-04, PP-05; RC-05, RC-06 | Dashboard hai tầng, cảnh báo vượt trần theo tháng và tuần, KPI theo lane | Must |
| GAP-07 | Chưa có chính sách thông báo chủ động; ngưỡng chưa thống nhất; chưa có căn cứ LGPD | Thông báo hai mức, kênh theo khách chọn, duyệt giai đoạn đầu, chính sách LGPD đã phê duyệt | Thiếu chính sách, mẫu thông báo, chủ sở hữu pháp lý | Process, People | PP-10, PP-02; RC-08 | Chính sách thông báo, mẫu nội dung, quy trình duyệt, phê duyệt Legal/DPO | Should |
| GAP-08 | Scorecard thủ công từ email và file; không so sánh cùng vùng; chi phí trễ phân tán | Scorecard tự động theo carrier và bang, quy trình cảnh báo trước chế tài, báo cáo chi phí trễ hợp nhất | Chưa có công thức scorecard dùng chung và quy trình phản hồi carrier | Process, Data | PP-08, PP-11; RC-07 | Scorecard so sánh cùng bang kèm số mẫu, quy trình dispute, báo cáo chi phí trễ | Should |
| GAP-09 | Ngày hứa theo vùng, chưa hiệu chỉnh theo lane; p90 thực tế Northeast 33.11 ngày so với hứa 30.19 ngày (REAL) | Ngày hứa hiệu chỉnh theo lane, theo dõi p90 so với hứa | Thiếu phân tích lane và quyền quyết định rõ; COO coi là quyết định kinh doanh | Process | PP-07, PP-05; RC-06 | Báo cáo khoảng đệm theo lane (đầu vào); thay đổi ngày hứa là quyết định kinh doanh ngoài Phase 1 | Out |
| GAP-10 | Dấu thời gian sai thứ tự: 1.40% đơn pickup trước approved (REAL) | Cờ DQ tự động và báo cáo chất lượng | Thiếu kiểm tra chất lượng tại điểm nhập | Data | PP-12; RC-09 | Quy tắc DQ và báo cáo tuần | Could |
| GAP-11 | Lô nằm chờ ở hub chưa đo được; chặng hub là giả thuyết | Đo thời gian chờ ở hub từ sự kiện chuẩn hóa | Chưa thu thập sự kiện hub và line-haul theo mô hình chuẩn | Technology, Process | PP-09; RC-01 | Sự kiện hub scan chuẩn hóa; báo cáo thời gian chờ theo hub | Should |
| GAP-12 | Chưa ai sở hữu "dòng thời gian của lô"; trách nhiệm chia giữa Vận tải, Hub Ops, CS (RACI-001) | Vai trò sở hữu rõ ràng, vai trò Control Tower Operator, SLA nội bộ cho handoff CS và Hub Ops | Thiếu vai trò, quy trình ca và đào tạo | People, Process | PP-01, PP-02; RC-01 | Định nghĩa vai trò, quy trình ca, đào tạo, cập nhật RACI | Must |
| GAP-13 | Không có playbook cho tháng cao điểm; Northeast trễ 9.77% cả ngoài spike và 27.36% trong spike (REAL); hai tháng 2018-02, 2018-03 chiếm 55.3% đơn trễ; không thấy năng lực carrier vùng xa (giả thuyết, INT-02 Q4) | Playbook spike: ngưỡng kích hoạt theo trần 8.0% tháng và tuần, tiêu chí đổi carrier giữa các carrier cùng vùng, cam kết năng lực hoặc đa dạng hóa carrier cho Northeast và North | Thiếu quy trình vận hành cho đỉnh tải, tiêu chí reroute, và quyền quyết định cam kết năng lực (hợp đồng carrier thuộc Vận tải và Finance) | Process, People | PP-05, PP-04; RC-05 (cũng phục vụ G-01, G-02) | Playbook spike bằng tài liệu và họp (OPT-A, không cần công cụ); cảnh báo vượt trần từ dashboard GAP-06; điều khoản năng lực trong hợp đồng carrier là quyết định ngoài Phase 1 | Should |

## Coverage Matrix

Mọi pain point mức High đều có GAP; mọi PP đều được ít nhất một GAP phủ.

| PP | Mức (PP-REG-001) | GAP |
|---|---|---|
| PP-01 | High | GAP-03, GAP-04, GAP-12, GAP-01 |
| PP-03 | High | GAP-02, GAP-01 |
| PP-05 | High | GAP-06, GAP-09, GAP-13 |
| PP-06 | High | GAP-05 |
| PP-02 | Medium | GAP-01, GAP-07, GAP-12 |
| PP-04 | Medium | GAP-06, GAP-13 |
| PP-07 | Medium | GAP-09 |
| PP-09 | Medium | GAP-11 |
| PP-10 | Medium | GAP-07, GAP-04 |
| PP-11 | Medium | GAP-08 |
| PP-08 | Low | GAP-08, GAP-02 |
| PP-12 | Low | GAP-10 |

## Lean MVP scope và điều kiện cắt giảm

Business case yêu cầu chi phí build ≤ R$ 102,856.70 hoặc quyết định chiến lược của sponsor (BC-001, D-012). Ứng viên cắt giảm khi thu hẹp phạm vi:

- **Giữ trong MVP (Must):** GAP-01, GAP-02 (ở mức 2 carrier có API và một CSV cùng biểu mẫu chuẩn), GAP-03, GAP-05, GAP-06, GAP-12.
- **Làm khi còn ngân sách (Should):** GAP-13 (playbook spike bằng tài liệu, chi phí gần 0, thuộc OPT-A Phase 1a; phần cam kết năng lực với carrier là quyết định ngoài Phase 1), GAP-04 (cờ AT_RISK, cần tín hiệu trong vận chuyển), GAP-07 (chỉ email), GAP-08 (bản cơ bản), GAP-11.
- **Hoãn (Could, Out):** GAP-09 (quyết định kinh doanh), GAP-10 (báo cáo DQ nâng cao).

Phạm vi này là đề xuất để T09 và T10 chuyển thành BR và NFR; không gán chi phí cho từng thành phần vì chưa có báo giá (D-039).

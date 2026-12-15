---
marp: true
theme: default
paginate: true
title: Control Tower cho Atlas Fulfillment (dự án mô phỏng)
description: Portfolio Business Analyst, từ vấn đề đến thay đổi (15 phần)
---

# Control Tower cho Atlas Fulfillment

**Shipment Visibility & Exception Management, Phase 1**

Portfolio Lead BA · dự án **mô phỏng** (SIMULATED)

- Dữ liệu thật: Olist (Brazil, CC BY-NC-SA 4.0)
- Công ty, người, phỏng vấn, chi phí: hư cấu
- 5 phút đọc, mọi số truy được về script hoặc SQL trong repo

---

# 1. Vấn đề: trễ do đột biến, không do mức trung bình

- **7.73%** đơn giao trễ, cửa sổ 2018-01..08 (4,078 / 52,777)
- **3 trên 20 tháng** vượt trần 8.0%: 12.40%, 14.13%, 18.96%
- Các tháng còn lại chỉ khoảng 4.65% (cửa sổ 2018-01..08)
- Điểm review: **2.27** (đơn trễ) so với **4.29** (đúng hạn)

*src: `deliverables/04-analysis/results/` (dữ liệu thật)*

---

# 2. Dữ liệu: thật và giả lập tách bạch

| Lớp | Nguồn | Dùng để |
|---|---|---|
| **REAL** | Olist, ~100k đơn | Định lượng trễ, vùng, review |
| **SIMULATED** | Generator seed 42, neo vào khóa và thời gian thật | Hub, carrier, sự kiện, exception, ticket |

- Kiểm định 19 test; mọi con số giả lập gắn nhãn
- Lớp giả lập **không** là bằng chứng về Atlas

---

# 3. Stakeholder: ai muốn gì, ai mâu thuẫn

- 13 stakeholder, RACI, 4 persona, 8 phỏng vấn **SIMULATED**
- COO: một KPI tổng, cắt tháng đột biến
- Vận tải: KPI theo lane; Seller Success phản đối "seller là nguyên nhân"
- CS và Hub Ops chưa đồng ý ngưỡng thông báo (C-01)

→ quyết định: ghi tương quan, không nhân quả (D-041)

---

# 4. As-Is: 12 pain point

- Không có dòng thời gian chung; CS mở 3 đến 4 công cụ cho một ticket
- Exception phát hiện muộn, nhờ carrier hoặc khách báo
- Hạn bàn giao của seller không được giám sát
- Ngày hứa chưa hiệu chỉnh theo lane

*PP-01..PP-12 chấm điểm theo Impact × Frequency × Fix cost*

---

# 5. Root cause: sáu nguyên nhân gốc

- RC-01 không có mô hình sự kiện chuẩn và người sở hữu
- RC-03 hạn bàn giao seller không được theo dõi
- RC-06 ngày hứa không hiệu chỉnh theo lane
- **Bài học dữ liệu:** RJ trễ nhiều nhưng 68.54% do hai tháng đột biến; Northeast mới là vấn đề thường trực (14.44%)

*Fishbone + 5 Whys, mỗi nguyên nhân gắn bằng chứng và độ tin cậy*

---

# 6. To-Be: thấy sớm, xử lý có chủ

- Một dòng thời gian chuẩn hóa cho mỗi lô
- Cờ seller bàn giao muộn; cờ AT_RISK; hàng đợi exception có owner và hạn
- Thông báo khách hai mức, chỉ khi Legal duyệt (LGPD)
- KPI hai tầng: tổng so với trần 8.0% và theo lane

*Gap analysis: 13 GAP, ưu tiên MoSCoW*

---

# 7. Phương án: chọn theo rủi ro, không theo NPV

| | Chi phí năm 1 | NPV base (SIMULATED) |
|---|---|---|
| OPT-A cải tiến quy trình | R$ 25,000 | +3,703 (âm ở 7/12 tổ hợp) |
| OPT-B SaaS | R$ 90,000 | −114,397 |
| OPT-C tự xây | R$ 120,000 | −43,957 |

**Đề xuất:** OPT-A trước (lỗ tối đa chặn ở R$ 25,000), OPT-C có điều kiện sau cổng tuần 6, kèm tiêu chí dừng

---

# 8. Yêu cầu: truy vết từ BR đến test

- **21 BR** → 9 UC → **34 US** (AC kiểu Given/When/Then)
- **21 BRL**, **16 NFR**, **39 FR**
- Mỗi ID định nghĩa ở một file; RTM nối BR, PP, US, UC, FR, TC
- `trace_check.py --require-tests` → TRACE_OK

*Ưu tiên: Must 18 story / 48 điểm (R1)*

---

# 9. Thiết kế: kiểm được, không chỉ vẽ

- SRS, ERD (22 entity), máy trạng thái có script kiểm
- OpenAPI 15 đường dẫn; 13 wireframe có dữ liệu mẫu
- 4 user flow có làn bơi, 16 thông điệp lỗi

*Wireframe sinh bằng `src/design/build_wireframes.py`, không vẽ tay*

---

# 10. Kế hoạch giao hàng

- R1 (Must + playbook, 19 story, 49 điểm), go-live 2027-03-29
- R1.1: cờ AT_RISK, thông báo (sau phê duyệt Legal)
- R2: hub wait, scorecard carrier, tự đổi lịch (CR-001)
- Velocity 28 là **giả định**; Sprint 4 = 22, Sprint 5 = 26 điểm

---

# 11. KPI: 12 chỉ số, mỗi chỉ số có nguồn

- KPI-01..05 gắn mục tiêu G-01..G-04; KPI-06..12 theo dõi
- View SQL `kpi_` và dashboard sinh tự động, ổn định giữa các lần chạy
- Baseline đối chiếu với SQL gốc, ghi rõ chỗ lệch (WISMO 5.47 so với 5.86)

---

# 12. UAT: trung thực về những gì chưa chạy được

- 57 test case: **34 Pass, 1 Fail, 22 chưa chạy** (chưa có build)
- 4 defect: khối lượng NO_SCAN, mơ hồ "bằng N", thiếu playbook ở SCR-01, G-03
- **Khuyến nghị: no-go cho go-live** cho tới khi UAT thật đạt Exit Criteria

*Pass ở mức quy tắc và wireframe không phải Pass của hệ thống*

---

# 13. Change request CR-001

**Yêu cầu:** khách tự đổi lịch giao sau lần giao thất bại đầu

- Bằng chứng thô: WISMO 13.17 so với 5.18 trên 100 lô
- Tách theo trễ: đúng hạn 3.00 so với 2.52; trễ 38.82 so với 39.47
- **Trần lợi ích ≈ 3.6% WISMO, lẫn hiệu ứng trễ**
- **Quyết định (CCB SIMULATED): hoãn R2**, kèm 4 điều kiện

---

# 14. Việt Nam: điều chỉnh khi áp dụng

- **COD:** lý do thất bại và đối soát tiền thu hộ
- **Địa chỉ phi chuẩn:** cờ chất lượng địa chỉ trước pickup
- **11.11, 12.12:** ngưỡng theo ngày hoặc tuần, không theo tháng
- **Đa hãng:** biểu mẫu chuẩn và chuẩn hóa mã trạng thái

*Suy luận của tôi, chưa kiểm chứng bằng dữ liệu Việt Nam*

---

# 15. Bài học và việc sẽ làm khác

- Dữ liệu thật đổi thiết kế (ba tháng đột biến, không phải hai)
- Thử mục tiêu sớm: G-03 không đạt với quy tắc đơn giản
- Bằng chứng yếu → quyết định thận trọng (CR-001)
- Lần sau: xin dữ liệu thật sớm, dựng prototype trước UAT, ghi change-log ngay

---

# Cảm ơn

Repo: `README.md` → Deliverables Map

- Case study: `deliverables/12-portfolio/case-study.md`
- Câu hỏi phản biện: `deliverables/12-portfolio/interview-prep.md`
- Đánh giá cuối: `evaluation/final-review.md`

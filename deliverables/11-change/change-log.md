---
id: CHANGELOG-001
title: Change Log (documents)
version: 1.0
status: Draft
author: Lead BA
date: 2026-12-15
related: [SDS-001, DEC-LOG]
---

## Change Log

| Date | Document | Version | Change | Reason | Source |
|---|---|---|---|---|---|
| 2026-12-15 | synthetic-data-spec.md (SDS-001) | 1.0 → 1.1 | GR-11 tham chiếu đúng CT-01 thay vì CT-04 khi hiệu chỉnh k | Lỗi tham chiếu phát hiện khi review T04 | T04 review cycle 1; D-028 |
| 2027-01-22 | elicitation-summary.md (ELS-001) | 1.1 → 1.3 | Thêm mục Data Validation Update: hiệu chỉnh F-02 (3 tháng spike), F-03 (khối lượng RJ), F-13 (đệm không đồng đều), F-14 (đỉnh tải chỉ khớp 2017-11), xác nhận F-16 với tỷ số theo vùng và category; RJ chủ yếu do tháng spike | Kết quả phân tích T07 (sau review cycle 1) trên dữ liệu thật | T07; AR-001 |
| 2027-01-22 | pain-points.md (PP-REG-001) | 1.1 → 1.3 | Cập nhật bằng chứng PP-04, PP-05, PP-06, PP-07; PP-06 tỷ số 3.87 lần (2.13 đến 4.59 theo vùng); PP-05: RJ chủ yếu là hiệu ứng spike | Kết quả T07 | T07; AR-001 |
| 2027-01-22 | root-cause.md (RCA-001) | 1.1 → 1.3 | RC-02: Effort từ M lên H, ưu tiên từ 1 xuống 2; sáu quy tắc đơn giản tại pickup không đạt G-03 (in-sample), tín hiệu in-transit là giả thuyết | Kết quả AQ-10 | T07; AR-001 |
| 2026-12-15 | root-cause.md (RCA-001) | 1.3 → 1.4 | RC-02: sửa cách diễn đạt precision/recall của sáu quy tắc pickup (precision cao nhất 32.82% ở R2, recall cao nhất 65.79% ở R4); không đổi số liệu | Review T08 cycle 1 (câu "recall tốt nhất 15.55%" dễ gây hiểu sai) | T08; D-042 |
| 2027-02-12 | prioritization.md (PRIO-001) | 1.0 → 1.1 | US-011, 012, 021, 022, 023, 032: cột Release / Sprint đổi từ "R1 stretch" sang "R1.1" (sau go-live); MoSCoW không đổi, Must và sprint 4, 5 không đổi | Kế hoạch sprint ở T13 không còn năng lực cho stretch trong 6 sprint (velocity giả định 28) | T13; D-053 |
| 2027-03-12 | business-rules.md (BRL-DOC-001) | 1.0 → 1.1 | BRL-003: nêu rõ NO_SCAN tạo khi khoảng cách lớn hơn N giờ, đúng bằng N chưa tạo; không đổi giá trị N | Khoảng trống phát hiện khi chạy kiểm tra ranh giới TC-006 (DEF-002) | T15; D-055 |

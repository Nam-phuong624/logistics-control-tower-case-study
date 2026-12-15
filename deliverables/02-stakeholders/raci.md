---
id: RACI-001
title: RACI Matrix
version: 1.1
status: Draft
author: Lead BA
date: 2027-01-05
related: [STK-001, CHARTER-001]
---

## RACI Matrix

R = Responsible (làm), A = Accountable (chịu trách nhiệm cuối, đúng một người mỗi hàng), C = Consulted, I = Informed. Cột là ID stakeholder trong `stakeholder-register.md`; BA = Lead BA (vai trò của dự án, không nằm trong sổ stakeholder). Tên và vai trò SIMULATED.

| Hoạt động / deliverable | SH-01 COO | SH-02 Transport | SH-03 Hub Ops | SH-04 Carrier Mgr | SH-05 CS Lead | SH-06 Finance | SH-07 IT Lead | SH-08 Seller Success | SH-09 Data | SH-10 Carriers | SH-12 Marketplace | SH-13 Legal/DPO | BA |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Project charter | A | C | I | I | C | C | C | I | I | I | I | I | R |
| Business case và ngân sách | A | C | I | I | I | R | C | I | C | I | I | I | R |
| Kế hoạch elicitation và phỏng vấn | I | C | C | C | C | C | C | C | C | I | I | I | A, R |
| BRD sign-off | A | R | C | C | C | C | C | C | C | I | C | C | R |
| SRS review | I | C | C | C | C | I | A | I | C | I | I | I | R |
| Quyền truy cập dữ liệu (DWH, feed carrier) | I | C | I | C | I | I | A | I | R | C | I | C | C |
| Chính sách SLA carrier và cơ chế phạt | C | A | I | R | I | C | I | I | C | C | C | C | C |
| Chính sách thông báo khách hàng (LGPD) | I | C | C | I | R | C | R | I | C | I | I | A | R |
| Thẩm quyền đổi carrier giữa chặng | I | A | R | C | I | I | I | I | I | C | I | I | C |
| UAT sign-off | A | R | R | C | R | I | C | C | C | I | C | I | R |
| Quyết định go/no-go (tuần 6) | A | C | C | C | C | R | C | I | C | I | C | I | C |
| Go-live | A | R | R | I | R | I | R | I | I | I | I | I | C |

Ghi chú: mỗi hàng có đúng một chữ A (hoặc "A, R" khi cùng người chịu trách nhiệm và thực hiện, như BA với kế hoạch elicitation). Điểm cần xác nhận với sponsor: Finance (SH-06) là R cho go/no-go vì ngưỡng chi phí R$ 102,856.70 (D-012) cần số liệu của họ.

**Giải thích các quyết định Accountable cần lưu ý (cycle 1 của review T05):**

- **SRS review (A = SH-07 IT Lead):** BRD do COO ký vì là cam kết kinh doanh; SRS là tài liệu kỹ thuật, nên người chịu trách nhiệm tính khả thi và đầy đủ là IT Lead. COO nhận thông tin (I) và không duyệt chi tiết kỹ thuật.
- **Chính sách thông báo khách hàng, LGPD (A = SH-13 Legal/DPO):** căn cứ pháp lý thuộc Legal/DPO; CS Lead (SH-05) và IT Lead (SH-07) cùng R vì CS soạn nội dung và IT thực thi. Trước đây dự thảo ghi CS Lead là A; đã sửa theo review (xem D-034).
- **Thẩm quyền đổi carrier giữa chặng (A = SH-02 Head of Transportation):** INT-05 Follow-up cho thấy Hub Ops không tự đổi carrier; Vận tải là A, Hub Ops là R khi thực hiện. Cần xác nhận với SH-02 (OQ-08 trong ELS-001).

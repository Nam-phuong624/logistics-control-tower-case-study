---
id: DEC-LOG
title: Decision Log
version: 1.0
status: Draft
author: Lead BA
date: 2026-12-15
related: []
---

## Decision Log

Mọi quyết định và giả định của dự án. Mỗi ID `D-xxx` chỉ được định nghĩa tại file này.

| ID | Date | Decision / Assumption | Rationale | Impact | Status |
|---|---|---|---|---|---|
| D-001 | 2026-12-15 | Dùng Olist public dataset làm nền dữ liệu thật; các phần public không có (hub, carrier, tracking event, exception, ticket, chi phí) được sinh thành lớp dữ liệu giả lập neo vào khóa và timestamp thật của Olist. | Baseline và vấn đề phải đến từ dữ liệu thật để không bịa số; lớp giả lập chỉ lấp khoảng trống. | T01, T03, T04, T07 phụ thuộc; mọi bảng giả lập gắn nhãn SIMULATED. | Accepted |
| D-002 | 2026-12-15 | Giữ bối cảnh Brazil, không trộn địa danh Việt Nam vào dữ liệu. | Trộn địa danh VN vào dữ liệu Brazil là làm giả dữ liệu; không có dataset VN công khai đủ chi tiết. | Case study có mục riêng "áp dụng cho bối cảnh VN" (COD, địa chỉ phi chuẩn, mùa sale) ở T17. | Accepted |
| D-003 | 2026-12-15 | Dùng Mermaid, CSV, OpenAPI YAML và HTML thay cho công cụ GUI (Jira, Figma, Visio). | Claude Code không thao tác được các công cụ GUI; artefact dạng text import được và render được trên GitHub. | Process, state, ER dùng Mermaid; backlog dùng Jira CSV; wireframe dùng HTML. | Accepted |
| D-004 | 2026-12-15 | Heading tiếng Anh (script kiểm tra), nội dung theo `DOC_LANGUAGE` trong `config.env` (hiện là `vi`). | Heading chuẩn BA tiện kiểm tra tự động; nội dung tiếng Việt phù hợp người đọc mục tiêu. | Áp dụng cho mọi tài liệu trong `deliverables/`. | Accepted |
| D-005 | 2026-12-15 | Dữ liệu `data/raw/` được nạp thủ công (đã có sẵn trong máy) và không commit; chỉ commit mẫu ≤ 1000 dòng ở `data/samples/`. | Olist ~120 MB, GitHub chặn file > 100 MB, license CC BY-NC-SA 4.0. | Người đọc repo tái tạo dữ liệu bằng `scripts/fetch_data.py`. | Accepted |

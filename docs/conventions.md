# Conventions

## Language
- Section headings: **English** (standard BA terms, checked by script).
- Body text: **Vietnamese** (giữ thuật ngữ chuyên môn tiếng Anh). Đổi bằng `DOC_LANGUAGE` trong `config.env` (`vi` | `en`).

## Document header (mọi file .md trong deliverables/)
```
---
id: <DOC-ID, ví dụ BRD-001>
title: <title>
version: 1.0
status: Draft | Reviewed | Baselined
author: Lead BA
date: <YYYY-MM-DD>
related: [<upstream doc ids>]
---
```

## Traceability IDs (bắt buộc, 3 chữ số trừ khi ghi khác)
| Prefix | Meaning | Defined in |
|---|---|---|
| G-01 | Business objective / goal | project-charter.md |
| F-01 | Elicitation finding | elicitation-summary.md |
| PP-01 | Pain point | pain-points.md |
| RC-01 | Root cause | root-cause.md |
| GAP-01 | Gap | gap-analysis.md |
| BR-001 | Business requirement | brd.md |
| BRL-001 | Business rule | business-rules.md |
| EP-01 | Epic | user-stories.md |
| US-001 | User story | user-stories.md |
| UC-01 | Use case | use-cases.md |
| FR-001 | Functional requirement | srs.md |
| NFR-001 | Non-functional requirement | nfr.md |
| KPI-01 | KPI | kpi-definitions.md |
| TC-001 | Test case | test-cases.csv |
| DEF-001 | Defect | defect-log.csv |
| CR-001 | Change request | change-request-CR-001.md |
| D-001 | Decision / assumption | decision-log.md |
| Q-01 | Interview-prep question | interview-prep.md |

Mỗi ID chỉ được **định nghĩa** ở một file; các file khác chỉ **tham chiếu**. Downstream luôn ghi rõ upstream (ví dụ BR-003 ← PP-02, G-01).

## Evidence rules
- Mọi con số phải đến từ output của script trong `src/` (ghi tên script/SQL bên cạnh). **Không bịa số.**
- Nội dung giả lập (phỏng vấn, tên người, carrier, chi phí giả định) gắn nhãn `SIMULATED`.
- Giả định → ghi vào `deliverables/00-project/decision-log.md` (D-xxx).

## Diagrams
- Dùng Mermaid trong Markdown (GitHub render được): `flowchart` (process, có subgraph làm swimlane), `sequenceDiagram`, `stateDiagram-v2`, `erDiagram`, `quadrantChart`, `gantt`.
- BPMN: dùng flowchart, quy ước ký hiệu: `([Start/End])`, `[Task]`, `{Gateway}`, `[(Data store)]`, subgraph = lane.

## Code
- Python 3.10+, pandas, duckdb. Đường dẫn tương đối từ repo root. Seed = 42.
- Dữ liệu lớn → `data/raw/`, `data/synthetic/`, `data/warehouse.duckdb` (gitignored). Mẫu ≤ 1000 dòng → `data/samples/`.
- Không commit file > 5 MB.

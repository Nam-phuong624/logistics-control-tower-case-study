# Atlas Fulfillment — Shipment Visibility & Exception Management (Control Tower)

## Project Overview

Portfolio Business Analyst cho dự án **hư cấu** *Shipment Visibility & Exception Management (Control Tower), Phase 1* của **Atlas Fulfillment**, một 3PL tại Brazil. Bạn đóng vai Lead BA: từ định lượng vấn đề giao trễ bằng dữ liệu thật, qua elicitation, phân tích, BRD/SRS, thiết kế, backlog, KPI, UAT đến change request.

> **Disclaimer:** Công ty, nhân vật, carrier, phỏng vấn và chi phí giả định đều là **hư cấu (SIMULATED)**. Chỉ dữ liệu *Olist Brazilian E-Commerce Public Dataset* (Kaggle `olistbr/brazilian-ecommerce`, CC BY-NC-SA 4.0) là dữ liệu public thật, đã ẩn danh. Dữ liệu giả lập được sinh bằng script (seed 42) và neo vào khóa/timestamp thật của Olist.

## Repository Structure

```
.
├── CLAUDE.md, GOAL.md, HUONG-DAN.md   # quy trình chạy tự động & hướng dẫn
├── config.env                         # identity git, remote, ngôn ngữ tài liệu
├── docs/                              # scenario, conventions, phản biện thiết kế
├── tasks/                             # manifest + đặc tả task T00–T17, progress.json
├── scripts/                           # check_task, progress, complete_task, fetch_data...
├── evaluation/                        # rubric + reports của ba-reviewer
├── src/                               # code Python
│   ├── profiling/                     #   profiling dữ liệu Olist (T01)
│   ├── synthetic/                     #   generator dữ liệu giả lập (T04)
│   ├── analysis/                      #   phân tích & KPI baseline (T07)
│   ├── dashboard/                     #   dashboard KPI (T14)
│   └── uat/                           #   kiểm thử rule ở mức dữ liệu (T15)
├── tests/                             # pytest cho generator, UAT, traceability
├── data/
│   ├── raw/                           #   Olist gốc (gitignored)
│   └── samples/                       #   mẫu ≤ 1000 dòng được commit
└── deliverables/                      # sản phẩm BA
    ├── 00-project/                    #   charter, business case, decision-log
    ├── 01-data/                       #   data dictionary, profiling, thiết kế dữ liệu giả lập
    ├── 02-stakeholders/               #   stakeholder analysis, interviews (SIMULATED)
    ├── 03-as-is/                      #   quy trình As-Is, pain points, root cause
    ├── 04-analysis/                   #   SQL + charts + baseline KPI
    ├── 05-to-be/                      #   To-Be, gap analysis, solution options
    ├── 06-requirements/               #   BRD, use cases, user stories, NFR, business rules
    ├── 07-design/                     #   SRS, data model, API, wireframes
    ├── 08-delivery/                   #   backlog, release plan, RTM
    ├── 09-kpi/                        #   KPI framework & SQL
    ├── 10-uat/                        #   test cases, defect log
    ├── 11-change/                     #   change request, change-log
    └── 12-portfolio/                  #   case study, interview prep
```

## Status

| Task | Nội dung | Trạng thái |
|---|---|---|
| T00 | Repository, git and environment setup | Done |
| T01 | Public data acquisition, profiling and data dictionary | Todo |
| T02 | Business context, project charter and business case | Todo |
| T03 | Synthetic data requirements and logical design | Todo |
| T04 | Synthetic data generator and validation tests | Todo |
| T05 | Stakeholder analysis and (simulated) elicitation | Todo |
| T06 | As-Is process modelling, pain points and root cause analysis | Todo |
| T07 | Data analysis and baseline KPIs | Todo |
| T08 | To-Be process, gap analysis and solution options | Todo |
| T09 | Business Requirements Document (BRD) | Todo |
| T10 | Detailed requirements | Todo |
| T11 | Solution specification | Todo |
| T12 | Wireframes, user flows and UI specification | Todo |
| T13 | Product backlog, release plan and RTM | Todo |
| T14 | KPI framework and dashboard | Todo |
| T15 | UAT planning, test cases | Todo |
| T16 | Change request and impact analysis | Todo |
| T17 | Portfolio packaging and final review | Todo |

Tiến độ thực tế: `python scripts/progress.py` (nguồn sự thật là `tasks/progress.json`).

# Atlas Fulfillment — Shipment Visibility & Exception Management (Control Tower)

## Project Overview

Portfolio Business Analyst cho dự án **hư cấu** *Shipment Visibility & Exception Management (Control Tower), Phase 1* của **Atlas Fulfillment**, một 3PL tại Brazil. Bạn đóng vai Lead BA: từ định lượng vấn đề giao trễ bằng dữ liệu thật, qua elicitation, phân tích, BRD/SRS, thiết kế, backlog, KPI, UAT đến change request.

**Đọc nhanh (5 phút):** [case-study.md](deliverables/12-portfolio/case-study.md) → [slides.md](deliverables/12-portfolio/slides.md) (Marp) → [interview-prep.md](deliverables/12-portfolio/interview-prep.md). Đánh giá độc lập của toàn dự án: [evaluation/final-review.md](evaluation/final-review.md).

> **Disclaimer:** Công ty, nhân vật, carrier, phỏng vấn và chi phí giả định đều là **hư cấu (SIMULATED)**. Chỉ dữ liệu *Olist Brazilian E-Commerce Public Dataset* (Kaggle `olistbr/brazilian-ecommerce`, CC BY-NC-SA 4.0) là dữ liệu public thật, đã ẩn danh. Dữ liệu giả lập được sinh bằng script (seed 42) và neo vào khóa/timestamp thật của Olist.

## Business Problem

Atlas nhận hàng ở seller, phân loại ở 6 hub, chuyển giữa hub và giao qua 5 carrier, nhưng thông tin theo dõi nằm rải rác ở cổng carrier, email và bảng tính. Số liệu thật từ Olist (đơn đã giao, trễ khi ngày giao thực tế lớn hơn ngày dự kiến):

- **7.73%** đơn trễ trong cửa sổ 2018-01..08 (4,078 / 52,777); **3 trên 20 tháng** vượt trần 8.0% (tệ nhất 18.96%), các tháng còn lại khoảng 4.65%.
- **Northeast trễ 14.44%** so với Southeast 6.95%.
- Điểm review đơn trễ **2.27** so với **4.29** đơn đúng hạn.

Bốn mục tiêu của charter: G-01 không tháng nào trễ quá 8.0%; G-02 Northeast ≤ 9.4%; G-03 cờ rủi ro SLA với recall ≥ 80% và precision ≥ 40%; G-04 giảm ≥ 30% ticket WISMO. Chi tiết và nguồn từng con số: [project-charter.md](deliverables/00-project/project-charter.md), [analysis-report.md](deliverables/04-analysis/analysis-report.md). **Chưa có mục tiêu nào được đo trên hệ thống thật** vì dự án dừng ở mức đặc tả và kiểm chứng trên dữ liệu.

## Data

| Lớp | Nguồn | Nhãn | Dùng để |
|---|---|---|---|
| Olist Brazilian E-Commerce (khoảng 100 nghìn đơn, 2016 đến 2018) | Kaggle `olistbr/brazilian-ecommerce`, **CC BY-NC-SA 4.0** (không commit `data/raw/`) | **REAL** | Baseline trễ, vùng, review, seller |
| Lớp vận hành: hub, carrier, sự kiện, exception, ticket, chi phí | Script `src/synthetic/generate.py`, seed 42, neo vào khóa và dấu thời gian Olist | **SIMULATED** | Thiết kế exception, scorecard, WISMO; **không** là bằng chứng về Atlas |
| Phỏng vấn stakeholder, tên người, chi phí, velocity | Viết tay có gắn nhãn | **SIMULATED** | Minh họa kỹ thuật elicitation và lập kế hoạch |

Quy tắc: mọi con số trong tài liệu truy được về script hoặc SQL trong repo (ghi nguồn cạnh con số) và dữ liệu giả lập luôn có nhãn. Tài liệu dữ liệu: [data-profile.md](deliverables/01-data/data-profile.md), [synthetic-data-spec.md](deliverables/01-data/synthetic-data-spec.md). Chỉ commit mẫu ≤ 1000 dòng ở `data/samples/`.

## Deliverables Map

| Phase | Tài liệu chính | Kỹ năng BA thể hiện |
|---|---|---|
| Khám phá và dữ liệu | [charter](deliverables/00-project/project-charter.md), [business case](deliverables/00-project/business-case.md), [data profile](deliverables/01-data/data-profile.md), [synthetic spec](deliverables/01-data/synthetic-data-spec.md) | Data profiling, SMART objectives, cost of problem |
| Stakeholder và elicitation | [stakeholder register](deliverables/02-stakeholders/stakeholder-register.md), [RACI](deliverables/02-stakeholders/raci.md), [personas](deliverables/02-stakeholders/personas.md), [interviews](deliverables/02-stakeholders/interviews/INT-01-coo.md) | Stakeholder analysis, interview design |
| As-Is và phân tích | [as-is](deliverables/03-as-is/as-is-process.md), [pain points](deliverables/03-as-is/pain-points.md), [root cause](deliverables/03-as-is/root-cause.md), [analysis report](deliverables/04-analysis/analysis-report.md) | Process modelling, RCA, SQL analysis |
| To-Be và lựa chọn | [to-be](deliverables/05-to-be/to-be-process.md), [gap analysis](deliverables/05-to-be/gap-analysis.md), [options](deliverables/05-to-be/options-analysis.md) | Gap analysis, options và cost-benefit |
| Yêu cầu | [BRD](deliverables/06-requirements/brd.md), [use cases](deliverables/06-requirements/use-cases.md), [user stories](deliverables/06-requirements/user-stories.md), [NFR](deliverables/06-requirements/nfr.md), [business rules](deliverables/06-requirements/business-rules.md), [prioritization](deliverables/06-requirements/prioritization.md) | BRD, user story và AC, quy tắc nghiệp vụ, MoSCoW |
| Thiết kế | [SRS](deliverables/07-design/srs.md), [ERD](deliverables/07-design/erd.md), [state machine](deliverables/07-design/state-machine.md), [OpenAPI](deliverables/07-design/api/openapi.yaml), [wireframes](deliverables/07-design/wireframes/index.html), [UI spec](deliverables/07-design/ui-spec.md) | Data modelling, API design, wireframing, user flow |
| Giao hàng | [backlog (Jira CSV)](deliverables/08-delivery/backlog-jira.csv), [release plan](deliverables/08-delivery/release-plan.md), [RTM](deliverables/08-delivery/rtm.csv), [KPI](deliverables/09-kpi/kpi-definitions.md), [dashboard](deliverables/09-kpi/dashboard.html) | Backlog, release planning, traceability, KPI |
| Kiểm chứng | [UAT plan](deliverables/10-uat/uat-plan.md), [test cases](deliverables/10-uat/test-cases.csv), [execution report](deliverables/10-uat/uat-execution-report.md), [defect log](deliverables/10-uat/defect-log.csv) | UAT, thiết kế test, quản lý defect |
| Thay đổi | [CR-001](deliverables/11-change/change-request-CR-001.md), [change-log](deliverables/11-change/change-log.md) | Change control, impact analysis |
| Đóng gói | [case study](deliverables/12-portfolio/case-study.md), [slides](deliverables/12-portfolio/slides.md), [interview prep](deliverables/12-portfolio/interview-prep.md), [final review](evaluation/final-review.md) | Storytelling, tự đánh giá |

Ngoài ra: [decision-log.md](deliverables/00-project/decision-log.md) (57 quyết định và đánh đổi).

## Repository Structure

```
.
├── CLAUDE.md, GOAL.md, HUONG-DAN.md   # quy trình chạy tự động & hướng dẫn
├── config.env                         # identity git, remote, ngôn ngữ tài liệu
├── docs/                              # scenario, conventions, phản biện thiết kế
├── tasks/                             # manifest + đặc tả task T00–T17, progress.json
├── scripts/                           # check_task, trace_check, progress, fetch_data...
├── evaluation/                        # rubric, reports của ba-reviewer, final-review
├── src/                               # code Python
│   ├── profiling/                     #   profiling dữ liệu Olist (T01)
│   ├── synthetic/                     #   generator dữ liệu giả lập (T04)
│   ├── analysis/                      #   phân tích, chi phí, KPI baseline (T02, T07, T08, T10)
│   ├── design/                        #   sinh wireframe, kiểm máy trạng thái (T11, T12)
│   ├── delivery/                      #   sinh backlog, RTM (T13)
│   ├── dashboard/                     #   dashboard KPI (T14)
│   ├── uat/                           #   test case, kiểm quy tắc trên dữ liệu (T15)
│   └── change/                        #   bằng chứng cho CR-001 (T16)
├── tests/                             # pytest cho generator, UAT, traceability
├── data/
│   ├── raw/                           #   Olist gốc (gitignored)
│   └── samples/                       #   mẫu ≤ 1000 dòng được commit
└── deliverables/                      # sản phẩm BA
    ├── 00-project/ … 12-portfolio/    #   charter → case study (xem Deliverables Map)
```

## How to Reproduce

Cần Python 3.11 trở lên và tài khoản Kaggle nếu tải dữ liệu từ Kaggle (không cần API của dịch vụ AI nào để chạy lại code).

```bash
bash scripts/setup_env.sh                      # tạo .venv và cài requirements.txt
PY=.venv/Scripts/python.exe                    # Windows Git Bash; Linux/macOS: .venv/bin/python
$PY scripts/fetch_data.py                      # lấy Olist vào data/raw/olist/ (--check chỉ kiểm tra)
$PY src/profiling/profile_olist.py             # nạp schema raw vào data/warehouse.duckdb, profiling
$PY src/synthetic/generate.py --seed 42        # sinh lớp giả lập (schema syn)
$PY src/analysis/run_analysis.py               # chạy các SQL phân tích, ghi results và charts
$PY src/dashboard/build_dashboard.py           # dựng deliverables/09-kpi/dashboard.html
$PY -m pytest -q                               # kiểm generator, kiểm quy tắc, truy vết
$PY scripts/trace_check.py --require-tests     # kỳ vọng TRACE_OK
$PY scripts/check_task.py --all                # kỳ vọng ALL_CHECKS_PASSED
```

Các script sinh tài liệu (`src/delivery/build_backlog.py`, `src/uat/*.py`, `src/design/build_wireframes.py`, `src/change/cr001_evidence.py`) chạy được sau khi có warehouse. `data/warehouse.duckdb` và `data/raw/` không nằm trong git.

## Status

Task T00 đến T17 hoàn thành khi kiểm tra cuối (`check_task.py --all`) báo `ALL_CHECKS_PASSED`; T01 đến T17 đã qua review độc lập của ba-reviewer, điểm từng task ở [evaluation/final-review.md](evaluation/final-review.md). Tiến độ thực tế: `python scripts/progress.py` (nguồn sự thật là `tasks/progress.json`).

## Disclaimer

- **Công ty, người, carrier, phỏng vấn, chi phí và velocity là giả lập (SIMULATED).** Atlas Fulfillment không tồn tại; tên nhân vật là hư cấu.
- Dữ liệu vận hành (hub, sự kiện, exception, ticket) là **giả lập**; chỉ Olist là dữ liệu thật. Kết luận từ lớp giả lập là giả thuyết thiết kế, không phải bằng chứng về một doanh nghiệp thật.
- Dự án **chưa có bản build**: kết quả kiểm chứng là mức dữ liệu và wireframe; các mục tiêu G-01 đến G-04 chưa được đo.
- Dữ liệu Olist theo giấy phép **CC BY-NC-SA 4.0** (phi thương mại, ghi nguồn, chia sẻ tương tự); repo này dùng cho học tập và portfolio.
- Dự án được làm cùng một trợ lý AI; xem câu Q-20 trong [interview-prep.md](deliverables/12-portfolio/interview-prep.md) để biết cách nói trung thực về phần việc của bạn.

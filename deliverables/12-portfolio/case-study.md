---
id: CASE-001
title: Case Study — Control Tower cho Atlas Fulfillment
version: 1.0
status: Draft
author: Lead BA
date: 2027-03-26
related: [CHARTER-001, AR-001, BRD-001, SRS-001, RTM-001, UATR-001, CR-001, DEC-LOG]
---

# Case Study: Shipment Visibility & Exception Management (Control Tower)

> **Đọc trong 5 phút.** Dự án là **mô phỏng**: Atlas Fulfillment, các nhân vật, phỏng vấn, carrier và chi phí đều là hư cấu (**SIMULATED**). Chỉ dữ liệu Olist (Brazil, CC BY-NC-SA 4.0) là dữ liệu public thật; mọi số "thật" dưới đây truy được về một script hoặc SQL trong repo (ghi trong ngoặc).

## Context

Atlas Fulfillment (hư cấu) là một 3PL tại Brazil phục vụ một marketplace: nhận hàng ở seller, phân loại ở 6 hub, chuyển giữa hub, giao qua 5 carrier. Thông tin theo dõi nằm rải rác ở cổng của từng carrier, email và bảng tính. Tôi đóng vai Lead Business Analyst của Phase 1: biến một vấn đề mơ hồ ("giao trễ nhiều, khách hỏi nhiều") thành phạm vi, yêu cầu, thiết kế, kế hoạch phát hành và quy trình thay đổi có thể kiểm chứng.

Dữ liệu thật dùng để định lượng vấn đề là Olist Brazilian E-Commerce (khoảng 100 nghìn đơn, 2016 đến 2018, đã ẩn danh). Olist không có dữ liệu hub, carrier hay sự kiện vận chuyển, nên lớp vận hành đó được **sinh bằng script (seed 42)**, neo vào khóa và dấu thời gian thật của Olist và luôn gắn nhãn SIMULATED (`deliverables/01-data/synthetic-data-spec.md`).

## Problem

Các số dưới đây là dữ liệu thật (đơn đã giao, trễ khi ngày giao thực tế lớn hơn ngày dự kiến, D-006):

- **7.73%** đơn giao trễ trong cửa sổ đầy đủ gần nhất 2018-01..08 (4,078 trên 52,777; src: `deliverables/04-analysis/results/13_otd_summary.csv`).
- **Vấn đề do đột biến chi phối, không do mức trung bình.** 3 trên 20 tháng vượt 8.0%: 2017-11 (12.40%), 2018-02 (14.13%), 2018-03 (18.96%); các tháng còn lại khoảng 4.65% trong cửa sổ 2018-01..08 (src: `01_otd_by_month.csv`, charter G-01).
- **Northeast trễ 14.44%** so với Southeast 6.95% (src: `12_late_volume_by_region.csv`); RJ có nhiều đơn trễ nhất nhưng 68.54% rơi vào hai tháng đột biến, nên chỉ nhìn tỷ lệ hoặc chỉ nhìn số lượng đều dễ hiểu sai.
- **Trễ làm hỏng trải nghiệm:** điểm review trung bình của đơn trễ là 2.27 so với 4.29 đơn đúng hạn (src: `04_review_by_lateness.csv`).
- **Seller bàn giao muộn đi cùng tỷ lệ trễ cao hơn:** 20.82% so với 5.38% (3.87 lần). Tôi ghi rõ đây là tương quan, không phải nhân quả (D-041), vì Seller Success phản đối cách đọc "seller là nguyên nhân".

Phần vận hành (exception phát hiện muộn, ticket WISMO) chỉ có trong lớp **giả lập**, nên tôi dùng nó như giả thuyết thiết kế chứ không như bằng chứng về Atlas.

## My Role

Lead BA, một mình, từ khám phá đến change control. Tôi quyết định phạm vi và thứ tự làm việc, chọn kỹ thuật cho từng bước, viết và kiểm các tài liệu, và đưa mỗi sản phẩm qua một vòng review độc lập theo rubric (`evaluation/rubric.md`). Công việc được làm cùng một trợ lý AI (xem mục "Phần nào dùng AI" trong `interview-prep.md`, câu Q-20): AI hỗ trợ soạn thảo, sinh dữ liệu, viết script; tôi chịu trách nhiệm về lựa chọn, giả định và kết luận. **[CẦN TỰ VIẾT]** Người dùng repo nên thay phần này bằng mô tả trung thực về phần việc của chính mình.

## Approach

| Phase | Việc tôi làm | Kỹ thuật BA | Sản phẩm chính |
|---|---|---|---|
| 1. Khám phá và dữ liệu | Hồ sơ dữ liệu Olist, dữ liệu giả lập có kiểm định, charter và business case | Data profiling, SMART objectives, cost of problem | `01-data/`, `00-project/` |
| 2. Stakeholder và elicitation | 13 stakeholder, RACI, persona, 8 phỏng vấn SIMULATED, kiểm lại giả thuyết bằng dữ liệu | Stakeholder analysis, interview, elicitation plan | `02-stakeholders/` |
| 3. As-Is và phân tích | Quy trình As-Is, 12 pain point, root cause (fishbone, 5 Whys), 11 findings bằng SQL | Process modelling, RCA, data analysis | `03-as-is/`, `04-analysis/` |
| 4. To-Be và lựa chọn | To-Be, gap analysis, 4 phương án chấm điểm có trọng số, cost-benefit nhiều kịch bản | Gap analysis, options analysis, NPV | `05-to-be/` |
| 5. Yêu cầu | BRD (21 BR), use case, 34 user story có AC, 16 NFR, 21 business rule, MoSCoW | BRD, user story và Gherkin, BRL, prioritisation | `06-requirements/` |
| 6. Thiết kế | SRS (39 FR), ERD, từ điển dữ liệu, máy trạng thái, sequence, OpenAPI, 13 wireframe, user flow | Data modelling, state machine, API design, wireframing | `07-design/` |
| 7. Giao hàng | Backlog Jira (34 story), release plan R1 đến R2, RTM, 12 KPI, dashboard | Release planning, traceability, KPI design | `08-delivery/`, `09-kpi/` |
| 8. Kiểm chứng | Kế hoạch UAT, 57 test case, kiểm quy tắc trên dữ liệu, walkthrough wireframe, defect log | UAT, test design, defect management | `10-uat/` |
| 9. Thay đổi | CR-001 (khách tự đổi lịch giao), impact analysis, quyết định CCB, change-log đầy đủ | Change control, impact analysis, versioning | `11-change/` |

Quyết định lớn được ghi ở `deliverables/00-project/decision-log.md` (57 quyết định D-001 đến D-057), mỗi quyết định có đánh đổi.

## Key Deliverables

| Câu hỏi của người đọc | Mở file |
|---|---|
| Vấn đề lớn cỡ nào, có thật không? | [analysis-report.md](../04-analysis/analysis-report.md), [project-charter.md](../00-project/project-charter.md) |
| Vì sao chọn phương án này? | [options-analysis.md](../05-to-be/options-analysis.md), [business-case.md](../00-project/business-case.md) |
| Yêu cầu là gì? | [brd.md](../06-requirements/brd.md), [user-stories.md](../06-requirements/user-stories.md), [business-rules.md](../06-requirements/business-rules.md), [nfr.md](../06-requirements/nfr.md) |
| Thiết kế thế nào? | [srs.md](../07-design/srs.md), [erd.md](../07-design/erd.md), [state-machine.md](../07-design/state-machine.md), [openapi.yaml](../07-design/api/openapi.yaml), [wireframes](../07-design/wireframes/index.html) |
| Làm theo thứ tự nào, truy vết ra sao? | [release-plan.md](../08-delivery/release-plan.md), [rtm.csv](../08-delivery/rtm.csv), [backlog-jira.csv](../08-delivery/backlog-jira.csv) |
| Đo thành công thế nào? | [kpi-definitions.md](../09-kpi/kpi-definitions.md), [dashboard.html](../09-kpi/dashboard.html) |
| Đã kiểm chứng tới đâu? | [uat-plan.md](../10-uat/uat-plan.md), [uat-execution-report.md](../10-uat/uat-execution-report.md), [defect-log.csv](../10-uat/defect-log.csv) |
| Xử lý thay đổi ra sao? | [change-request-CR-001.md](../11-change/change-request-CR-001.md), [change-log.md](../11-change/change-log.md) |

## Results

**Đây là kết quả của một dự án mô phỏng chưa có bản build; không có số nào là "giá trị đã đạt".**

| Mục tiêu (charter) | Baseline | Target | Trạng thái |
|---|---|---|---|
| G-01: không tháng nào trễ quá 8.0% | 3 trên 20 tháng vượt; tệ nhất 18.96% (thật) | 0 tháng, T+9 | Chưa đo; cần bản build và một mùa cao điểm |
| G-02: Northeast từ 14.44% xuống ≤ 9.4% | 14.44% (thật) | ≤ 9.4%, T+6 | Chưa đo |
| G-03: cờ AT_RISK recall ≥ 80% và precision ≥ 40% | Chưa có cờ | T+3 | **Rủi ro cao:** sáu quy tắc đơn giản tại pickup chỉ đạt precision tối đa 32.82% và recall tối đa 65.79%, không quy tắc nào đạt cả hai (src: `11_early_warning_feasibility.csv`) |
| G-04: WISMO từ 5.86 xuống ≤ 4.10 trên 100 đơn | 5.86 (SIMULATED, D-009) | ≤ 4.10, T+6 | Chưa đo |

Giá trị kỳ vọng ở mức cân nhắc, không phóng đại: phương án khởi đầu OPT-A (cải tiến quy trình, R$ 25,000) có NPV dương ở kịch bản base (+3,703.42) nhưng **âm ở 7 trên 12 tổ hợp** kịch bản, còn OPT-C (tự xây) âm ở mọi kịch bản (−43,956.54 ở base) (SIMULATED, src: `deliverables/05-to-be/cost_benefit.csv`). Vì vậy tôi đề xuất hai giai đoạn: bắt đầu OPT-A với mức lỗ tối đa bị chặn ở R$ 25,000, giữ OPT-C làm đích có điều kiện sau cổng tuần 6, kèm tiêu chí dừng đo được. Quyết định dựa trên cấu trúc rủi ro, không dựa trên NPV.

Kết quả kiểm chứng ở mức dữ liệu và thiết kế (`uat-execution-report.md`): **57 test case, 34 Pass, 1 Fail, 22 chưa chạy** vì chưa có bản build. Khuyến nghị là **no-go cho go-live cho tới khi UAT thật đạt Exit Criteria**. Bốn defect: DEF-001 (khối lượng exception NO_SCAN vượt năng lực giả định), DEF-002 và DEF-003 (đã sửa), DEF-004 (quy tắc AT_RISK không đạt G-03). CR-001 được CCB (SIMULATED) **hoãn sang R2** vì lợi ích trần chỉ khoảng 3.6% WISMO và lẫn hiệu ứng trễ.

## Áp dụng cho bối cảnh Việt Nam

Cùng khung phân tích dùng được cho thương mại điện tử Việt Nam, với bốn điều chỉnh (đây là suy luận của tôi, **chưa kiểm chứng bằng dữ liệu Việt Nam**):

- **COD (thu hộ):** giao thất bại thường là khách từ chối hoặc không có mặt để trả tiền, không chỉ vắng nhà. Cần thêm lý do thất bại và trạng thái đối soát tiền thu hộ, và lần giao lại có liên quan trực tiếp đến dòng tiền.
- **Địa chỉ phi chuẩn:** địa chỉ ghi theo ngõ, hẻm, tên tòa nhà làm tăng giao thất bại và sai tuyến; cần cờ chất lượng địa chỉ trước pickup và xác nhận qua điện thoại hoặc Zalo.
- **Cao điểm 11.11 và 12.12:** đột biến theo ngày, không theo tháng như Olist; ngưỡng cảnh báo cần theo tuần hoặc ngày và playbook cao điểm cần chuẩn bị trước nhiều tuần. Logic "tháng đột biến" của charter phải đổi đơn vị thời gian.
- **Đa hãng vận chuyển:** nhiều hãng với kênh dữ liệu khác nhau (API, file, nhập tay) là điều kiện thường; thiết kế chuẩn hóa mã trạng thái và biểu mẫu chuẩn (US-004, US-005) áp dụng trực tiếp.

## Lessons Learned

1. **Số liệu thật thay đổi thiết kế.** Tôi ban đầu coi trễ là "hai tháng đột biến"; dữ liệu cho thấy ba tháng, và RJ chỉ trễ nhiều vì đột biến. Nhờ đó dashboard tách tháng đột biến ra khỏi phần còn lại (KPI-01, BR-018).
2. **Mục tiêu cần được thử sớm.** Mục tiêu G-03 trông hợp lý trên giấy nhưng sáu quy tắc đơn giản đều không đạt khi thử trên dữ liệu thật. Tôi chuyển cờ AT_RISK thành Should (R1.1) và ghi G-03 là rủi ro thay vì cam kết.
3. **Phân biệt tương quan và nhân quả.** Seller muộn đi cùng trễ cao hơn, nhưng đó chưa phải lý do để phạt seller. Tôi giữ câu chữ ở mức quan sát và để quyết định cho người có thẩm quyền.
4. **Review độc lập bắt được lỗi của chính mình.** Qua các vòng review độc lập (16 báo cáo tại thời điểm viết) có lỗi tôi không tự thấy: một ngưỡng "bằng N" mơ hồ (DEF-002), lịch sprint sai ngày trong change request, mẫu số WISMO hai nơi khác nhau.
5. **Bằng chứng yếu thì quyết định phải thận trọng.** Với CR-001, so sánh đơn giản (WISMO 13.17 so với 5.18) cho thấy lợi ích; tách theo trễ thì lợi ích biến mất. Đó là lý do hoãn thay vì làm gấp.

## What I Would Do Differently

- Xin dữ liệu ticket và sự kiện carrier thật ngay từ tuần đầu thay vì dựa vào lớp giả lập; toàn bộ phần exception và WISMO hiện chỉ là giả thuyết.
- Phỏng vấn thật hoặc ít nhất chạy workshop với người vận hành trước khi viết quy tắc ngưỡng; các ngưỡng NO_SCAN hiện là p95 của khoảng cách nội suy và tạo ra khối lượng exception vượt năng lực giả định (DEF-001).
- Dựng một bản build tối thiểu (hoặc prototype có thể bấm) trước UAT để 22 test case chưa chạy có thể chạy.
- Đặt giới hạn thay đổi và lịch change control từ đầu, để một CR như CR-001 không đến sau khi sprint cuối đã đóng.
- Ghi change-log ngay khi tăng version, không dồn lại; reviewer phát hiện khoảng 20 lần tăng version chưa được ghi.

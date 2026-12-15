---
id: INTERVIEW-001
title: Chuẩn bị phỏng vấn — câu hỏi phản biện và gợi ý trả lời
version: 1.0
status: Draft
author: Lead BA
date: 2027-03-26
related: [CASE-001, CHARTER-001, AR-001, BRD-001, UATR-001, CR-001, DEC-LOG]
---

# Interview Prep

> **Cách dùng.** Đây là bản gợi ý cho 24 câu hỏi khó nhất mà một hiring manager có thể hỏi về dự án này. Câu trả lời gợi ý bám vào bằng chứng trong repo; mục **Evidence** trỏ tới file để bạn mở ra khi bị hỏi vặn. Câu nào đánh dấu **[CẦN TỰ VIẾT]** là câu về trải nghiệm cá nhân mà không ai trả lời thay bạn được: hãy viết bằng lời của bạn trước khi đi phỏng vấn. Toàn bộ dự án là **mô phỏng**; đừng nói như thể đã triển khai thật.

## Về dữ liệu và độ tin cậy

### Q-01. Vì sao dùng dữ liệu Brazil cho một dự án portfolio?
**Gợi ý trả lời:** Olist là dữ liệu e-commerce và logistics công khai lớn nhất có dấu thời gian đủ để định nghĩa "giao trễ" (ngày dự kiến so với ngày giao thực tế), có vùng, seller và review, nên tôi tính được baseline thật thay vì bịa số. Bối cảnh Brazil (khoảng cách xa, vùng Northeast, nhiều carrier vùng) gần với logistics Đông Nam Á hơn các dataset Âu Mỹ. Điểm yếu tôi thừa nhận: không có dữ liệu vận hành (hub, carrier, sự kiện), nên phần đó là giả lập.
**Evidence:** [data-profile.md](../01-data/data-profile.md), [decision-log.md](../00-project/decision-log.md) D-001.

### Q-02. Làm sao biết dữ liệu giả lập hợp lý?
**Gợi ý trả lời:** Tôi không khẳng định nó "đúng"; tôi khẳng định nó **nhất quán và kiểm được**. Generator dùng seed 42, neo vào khóa và dấu thời gian thật; có 19 test kiểm tính chất (thứ tự sự kiện, tối đa 2 lần giao thất bại, tỷ lệ trễ khớp thật, v.v.) và báo cáo kiểm định. Mọi tham số giả định nằm trong decision log và mọi số dùng nó đều gắn nhãn SIMULATED. Kết luận từ lớp giả lập chỉ dùng làm giả thuyết thiết kế (ví dụ cờ AT_RISK), không dùng làm bằng chứng về Atlas.
**Evidence:** [synthetic-data-spec.md](../01-data/synthetic-data-spec.md), [synthetic-validation-report.md](../01-data/synthetic-validation-report.md), [test_synthetic.py](../../tests/test_synthetic.py).

### Q-03. Phỏng vấn stakeholder là giả lập, vậy giá trị của chúng là gì?
**Gợi ý trả lời:** Giá trị ở chỗ chúng ép tôi thiết kế câu hỏi, ghi mâu thuẫn và truy vết giả thuyết tới yêu cầu, không phải ở nội dung "khám phá". Mỗi phát biểu được gắn mã (F-xx), sau đó tôi **kiểm lại bằng dữ liệu** và ghi kết quả (ví dụ giả thuyết "chỉ hai tháng đột biến" bị dữ liệu sửa thành ba tháng). Trong phỏng vấn thật, tôi sẽ dùng cùng khung nhưng với người thật.
**Evidence:** [elicitation-summary.md](../02-stakeholders/elicitation-summary.md), [interviews/](../02-stakeholders/interviews/INT-03-cs-lead.md).

### Q-04. Vì sao định nghĩa "trễ" ở cấp ngày, không ở cấp giờ?
**Gợi ý trả lời:** Ngày hứa của marketplace chỉ có ngày, và báo cáo của COO, CS, Vận tải cần cùng một định nghĩa; nếu một bên tính theo giờ, con số sẽ lệch. Tôi chốt D-006 (trễ khi ngày giao thực tế lớn hơn ngày dự kiến, tính theo múi giờ America/Sao_Paulo), thêm NFR-014 yêu cầu hệ thống khớp 100% với tính lại độc lập và TC-019 kiểm ranh giới múi giờ.
**Evidence:** [kpi-definitions.md](../09-kpi/kpi-definitions.md), [nfr.md](../06-requirements/nfr.md) NFR-014, [test-cases.csv](../10-uat/test-cases.csv) TC-001, TC-019.

## Về phân tích và quyết định

### Q-05. Ngưỡng AT_RISK được chọn thế nào, và có đạt mục tiêu không?
**Gợi ý trả lời:** Không đạt, và tôi nói thẳng. Charter đặt G-03 (recall ≥ 80%, precision ≥ 40%). Tôi thử sáu quy tắc đơn giản chỉ dùng thông tin lúc pickup trên dữ liệu thật; precision tối đa 32.82% (R2) và recall tối đa 65.79% (R4), không quy tắc nào đạt cả hai, và đó là in-sample. Vì vậy cờ AT_RISK được hạ thành Should (R1.1), rule ban đầu dùng ngưỡng theo "số ngày còn lại so với thời gian vận chuyển điển hình" (BRL-002), G-03 được ghi là rủi ro, và có SPIKE-03 để thử lại trên dữ liệu thật của Atlas. Tôi không "chỉnh ngưỡng cho đẹp".
**Evidence:** [analysis-report.md](../04-analysis/analysis-report.md) Finding 8, [11_early_warning_feasibility.csv](../04-analysis/results/11_early_warning_feasibility.csv), [defect-log.csv](../10-uat/defect-log.csv) DEF-004.

### Q-06. CS muốn báo khách sớm, Hub Ops lo báo sai. Bạn xử lý mâu thuẫn thế nào?
**Gợi ý trả lời:** Tôi không chọn bên; tôi biến mâu thuẫn thành tham số đo được. Thông báo có hai mức ("có thể chậm", "chắc chắn chậm"), giai đoạn thử 4 tuần có CS duyệt nội dung, giới hạn tần suất (1 mỗi mức, 2 mỗi lô), và US-023 đo tỷ lệ báo sai để chỉnh ngưỡng. Hai bên cùng ký vào ngưỡng sau giai đoạn thử, và thông báo chỉ bật khi Legal duyệt.
**Evidence:** [brd.md](../06-requirements/brd.md) BR-013, BR-014, [business-rules.md](../06-requirements/business-rules.md) BRL-008, BRL-009, [user-stories.md](../06-requirements/user-stories.md) US-021..US-024.

### Q-07. NPV của phương án bạn đề xuất âm ở nhiều kịch bản. Vì sao vẫn đề xuất?
**Gợi ý trả lời:** Đúng: OPT-A có NPV dương ở kịch bản base (+3,703) nhưng âm ở 7 trên 12 tổ hợp, và "không làm gì" có NPV cao nhất ở 7 trên 12. Tôi không dựa vào NPV mà dựa vào cấu trúc rủi ro: lỗ tối đa bị chặn ở R$ 25,000, thời gian tới giá trị 1 tháng, đảo ngược được, và tạo dữ liệu đo. Tôi kèm tiêu chí dừng đo được (mốc tháng 3 và tháng 6) để sponsor cắt lỗ sớm. Mọi chi phí và tỷ lệ thu lợi là SIMULATED.
**Evidence:** [options-analysis.md](../05-to-be/options-analysis.md), [cost_benefit.csv](../05-to-be/cost_benefit.csv).

### Q-08. Seller bàn giao muộn có "gây ra" giao trễ không?
**Gợi ý trả lời:** Tôi chỉ khẳng định tương quan: đơn có seller bàn giao muộn trễ 20.82% so với 5.38% (3.87 lần), vẫn cao hơn 2 đến 5 lần sau khi kiểm soát vùng và category. Nhưng người phỏng vấn Seller Success chỉ ra rằng đơn đã trễ có thể làm lộ bàn giao muộn, và tôi không có dữ liệu để loại trừ. Cờ seller là chi phí thấp, tín hiệu sớm, nên vẫn là Must, nhưng tôi không cam kết "giảm trễ nhờ phạt seller" (D-041).
**Evidence:** [analysis-report.md](../04-analysis/analysis-report.md) Finding 7, [decision-log.md](../00-project/decision-log.md) D-041.

### Q-09. Vì sao KPI chính thức dùng cohort tháng mua mà cảnh báo trong tháng dùng cohort tháng giao?
**Gợi ý trả lời:** KPI G-01 phải khớp baseline trong charter (3 trên 20 tháng theo tháng mua) nên giữ cohort tháng mua. Nhưng trong tháng đang diễn ra, kết quả giao của đơn mua trong tháng chưa biết; chỉ biết các đơn đã giao, nên cảnh báo dùng cohort tháng giao, với điều kiện tối thiểu 300 đơn để tránh báo sai do mẫu nhỏ. Tôi ghi rõ hai cohort ở API và wireframe để không ai so sánh nhầm (D-045).
**Evidence:** [decision-log.md](../00-project/decision-log.md) D-045, [business-rules.md](../06-requirements/business-rules.md) BRL-011.

## Về yêu cầu và thiết kế

### Q-10. Khi nào một yêu cầu là BR, khi nào là FR?
**Gợi ý trả lời:** BR nói **cái gì doanh nghiệp cần**, độc lập giải pháp, đo được bằng chỉ số kinh doanh ("Atlas must be able to see... ") và áp dụng cho cả phương án mua lẫn tự xây. FR nói **hệ thống làm gì** (input, xử lý, output), thuộc phương án đã chọn. Quy tắc nghiệp vụ (BRL) là tham số và điều kiện (ngưỡng, hạn, giới hạn) tách riêng để đổi mà không sửa BR. Ví dụ BR-011 (ghi nhận từng lần giao) → US-019 → FR-020 và BRL-004 (tối đa 2 lần).
**Evidence:** [brd.md](../06-requirements/brd.md), [srs.md](../07-design/srs.md), [business-rules.md](../06-requirements/business-rules.md), [rtm.csv](../08-delivery/rtm.csv).

### Q-11. Nếu carrier không có API thì sao?
**Gợi ý trả lời:** Đó là giả định chính của dự án (R-02, DEP-1) nên tôi thiết kế ba kênh: webhook (API), file CSV hoặc polling mỗi 5 phút, và biểu mẫu nhập tay chuẩn (US-004) cho carrier còn lại. Phase 1 chỉ tích hợp 2 carrier có API và 1 CSV; các carrier còn lại dùng biểu mẫu. Tất cả đi qua một bảng ánh xạ mã trạng thái (US-005) nên dòng thời gian có cùng ý nghĩa. SPIKE-01 trả lời OQ-03 trước khi chốt phạm vi.
**Evidence:** [srs.md](../07-design/srs.md) IF-1, IF-2, [user-stories.md](../06-requirements/user-stories.md) US-003..US-005, [release-plan.md](../08-delivery/release-plan.md).

### Q-12. Bạn ưu tiên backlog thế nào, và velocity 28 từ đâu ra?
**Gợi ý trả lời:** MoSCoW kế thừa từ gap analysis: Must là cái cần cho G-01 đến G-04 ở Phase 1; Should và Could có lý do ghi rõ (ví dụ cờ AT_RISK là Should vì G-03 chưa khả thi). Velocity 28 **không** đo được; đó là giả định lập kế hoạch (D-053), nên kế hoạch có thứ tự cắt khi velocity thấp (US-018, rồi một phần US-029, rồi US-017) và Sprint 5 ở mức 93% công suất, tức rất chặt. Tôi nói thẳng đó là rủi ro của kế hoạch.
**Evidence:** [prioritization.md](../06-requirements/prioritization.md), [release-plan.md](../08-delivery/release-plan.md).

### Q-13. LGPD ảnh hưởng thiết kế ở đâu?
**Gợi ý trả lời:** Ba chỗ. Thứ nhất, BR-014 và BRL-019: thông báo chủ động chỉ gửi khi Legal / DPO duyệt căn cứ pháp lý (DEP-3 là điều kiện, nên nhóm thông báo có thể xây xong mà chưa bật); nội dung chỉ gồm tên gọi, mã đơn, trạng thái, ngày dự kiến mới. Thứ hai, NFR-007 và NFR-008: vai trò và che dữ liệu (Executive không thấy tên và liên hệ khách), mã hóa. Thứ ba, ẩn danh dữ liệu liên hệ sau 12 tháng (NFR-010, giả định). Link đổi lịch ở CR-001 cũng chịu cùng cổng này.
**Evidence:** [nfr.md](../06-requirements/nfr.md), [business-rules.md](../06-requirements/business-rules.md) BRL-019.

## Về kiểm chứng và thay đổi

### Q-14. Bạn nói đã làm UAT, nhưng chưa có hệ thống. UAT đó là gì?
**Gợi ý trả lời:** Tôi không gọi đó là UAT hệ thống. Báo cáo ghi "dữ liệu và walkthrough": 19 test chạy quy tắc nghiệp vụ trên dữ liệu thật hoặc giả lập, 16 test duyệt wireframe bằng script, và 22 test case **chưa chạy** vì chưa có build. Kết quả 34 Pass, 1 Fail, 22 Not run; khuyến nghị no-go cho go-live cho tới khi UAT thật đạt Exit Criteria. Pass ở mức quy tắc chỉ cho biết cách hiểu quy tắc nhất quán, không phải hệ thống đúng. Giá trị: tìm lỗi yêu cầu trước khi build (DEF-001 đến DEF-004).
**Evidence:** [uat-execution-report.md](../10-uat/uat-execution-report.md), [uat-plan.md](../10-uat/uat-plan.md), [defect-log.csv](../10-uat/defect-log.csv).

### Q-15. DEF-001 là gì và bạn xử lý ra sao?
**Gợi ý trả lời:** Ngưỡng NO_SCAN của BRL-003 là p95 của khoảng cách nội suy, nên theo thiết kế khoảng 5% chuyển tiếp vi phạm; trên lớp giả lập đó là trung bình 27.5 exception mỗi ngày, ngày thứ 95 là 110 và đỉnh 163, so với năng lực Operator **giả định** 100 mỗi ngày (D-056). Tôi không sửa bằng cách nới ngưỡng cho TC Pass; tôi ghi defect Sev2, nêu nguyên nhân (N chưa từng thử trên dữ liệu carrier thật, lớp giả lập không có NO_SCAN) và đề xuất chạy thử khối lượng ở vòng UAT đầu để chỉnh N cùng Hub Ops.
**Evidence:** [defect-log.csv](../10-uat/defect-log.csv), [decision-log.md](../00-project/decision-log.md) D-056, [rule_checks.csv](../10-uat/results/rule_checks.csv).

### Q-16. Vì sao hoãn CR-001 thay vì làm ngay như CS Lead đề nghị?
**Gợi ý trả lời:** Ba lý do. (1) Lịch: Sprint 5 đã đóng 2027-03-14 và Sprint 6 dành cho UAT, nên làm ngay nghĩa là phá UAT hoặc lùi go-live. (2) Pháp lý: tin nhắn có link là thông báo chủ động nên cần phê duyệt DEP-3, chưa có. (3) Bằng chứng: WISMO của lô thất bại cao gấp 2.5 lần (13.17 so với 5.18), nhưng khi tách theo lô trễ thì lần thất bại không làm tăng WISMO (đúng hạn 3.00 so với 2.52; trễ 38.82 so với 39.47), nên trần lợi ích chỉ khoảng 3.6% WISMO và lẫn hiệu ứng trễ. Tôi vẫn ghi yêu cầu (BR-021, US-034, API v1.2.0, 6 TC) để R2 khởi động nhanh, kèm 4 điều kiện đo lại bằng dữ liệu thật.
**Evidence:** [change-request-CR-001.md](../11-change/change-request-CR-001.md), [cr001_evidence.csv](../11-change/cr001_evidence.csv), [change-log.md](../11-change/change-log.md).

### Q-17. Bạn đảm bảo truy vết đầy đủ bằng cách nào?
**Gợi ý trả lời:** Mỗi ID chỉ định nghĩa ở một file, tài liệu downstream tham chiếu upstream, và RTM nối BR, PP, US, UC, FR, TC. Một script (`trace_check.py --require-tests`) kiểm: mọi BR và US có dòng RTM, mọi ID trong RTM tồn tại, mọi dòng đang hoạt động có test case. Sau CR-001 script vẫn cho TRACE_OK với 21 BR, 34 US, 39 FR. Khi sửa tài liệu đã baseline, tôi tăng version và ghi change-log.
**Evidence:** [rtm.csv](../08-delivery/rtm.csv), [trace_check.py](../../scripts/trace_check.py), [change-log.md](../11-change/change-log.md).

## Về bối cảnh, bài học và cá nhân

### Q-18. Áp dụng vào Việt Nam thì thay đổi gì?
**Gợi ý trả lời:** Khung giữ nguyên, tham số đổi: COD (lý do giao thất bại và đối soát tiền thu hộ), địa chỉ phi chuẩn (cờ chất lượng địa chỉ trước pickup), cao điểm 11.11 và 12.12 (ngưỡng theo ngày hoặc tuần thay vì tháng), và nhiều hãng vận chuyển với kênh dữ liệu khác nhau. Tôi nói rõ đây là suy luận, chưa kiểm chứng bằng dữ liệu Việt Nam; bước đầu sẽ là profiling dữ liệu thật của doanh nghiệp.
**Evidence:** [case-study.md](case-study.md) mục "Áp dụng cho bối cảnh Việt Nam".

### Q-19. Điều gì trong dự án này bạn tự hào nhất và điều gì đã làm sai?
**[CẦN TỰ VIẾT]** Gợi ý khung: chọn một quyết định mà dữ liệu đã đổi ý kiến của bạn (ví dụ ba tháng đột biến thay vì hai, hoặc G-03 không khả thi) và một lỗi bị reviewer bắt (ví dụ ngưỡng "bằng N" mơ hồ, lịch sprint sai ngày trong CR). Nói cách bạn phát hiện và sửa.
**Evidence:** [evaluation/reports/](../../evaluation/reports/T16.md), [decision-log.md](../00-project/decision-log.md).

### Q-20. Phần nào bạn làm, phần nào dùng AI?
**[CẦN TỰ VIẾT]** Câu hỏi này gần như chắc chắn sẽ được hỏi; hãy trả lời trung thực bằng lời của bạn. **Gợi ý trả lời trung thực:** Dự án được làm cùng một trợ lý AI (Claude) trong một quy trình có kiểm soát: AI soạn thảo tài liệu, viết script sinh dữ liệu, phân tích SQL, wireframe và test; một subagent reviewer độc lập chấm điểm từng task theo rubric; các script kiểm máy (check_task, trace_check, pytest) chặn tài liệu thiếu. Phần **của bạn** là phần bạn thực sự làm và hiểu: chọn bài toán và phạm vi, đọc và kiểm tra các con số, quyết định ưu tiên và đánh đổi, và chịu trách nhiệm cho kết luận. Đừng nhận phần bạn không giải thích được. Cách chắc chắn nhất: chọn ba quyết định (ví dụ Q-05, Q-07, Q-16), đọc lại bằng chứng của chúng và tự giải thích bằng lời mình; nếu không giải thích được, đó là phần cần học thêm trước khi đưa vào CV.
**Evidence:** [CLAUDE.md](../../CLAUDE.md), [evaluation/final-review.md](../../evaluation/final-review.md), [decision-log.md](../00-project/decision-log.md).

### Q-21. Bạn xử lý stakeholder không đồng ý (ví dụ Legal chưa duyệt) thế nào?
**Gợi ý trả lời:** Tôi coi sự phê duyệt là một **phụ thuộc có chủ**, không phải việc chờ: ghi DEP-3, ghi OQ-06, tách phần cần phê duyệt (R1.1, R2) khỏi phần không cần (R1), và thiết kế để tính năng xây xong vẫn tắt được. SPIKE-02 là việc xin phê duyệt có hạn. Trong sign-off, hàng của Legal ghi "Pending" và nêu hệ quả: BR-013 không được bật.
**Evidence:** [brd.md](../06-requirements/brd.md) Sign-off, Dependencies, [backlog-jira.csv](../08-delivery/backlog-jira.csv) SPIKE-02.

### Q-22. Nếu chỉ có 2 tuần thay vì 12, bạn bỏ gì?
**Gợi ý trả lời:** Giữ trục bằng chứng: baseline thật, charter với mục tiêu SMART, danh sách seller bàn giao muộn hằng ngày và playbook cao điểm (OPT-A, giá trị trong 1 tháng), KPI thống nhất (BR-020). Bỏ cờ AT_RISK, thông báo chủ động, scorecard và dashboard tự động. Lý do: các phần bỏ đều phụ thuộc dữ liệu hoặc phê duyệt chưa có, còn phần giữ tạo ra dữ liệu để quyết định bước sau.
**Evidence:** [options-analysis.md](../05-to-be/options-analysis.md), [prioritization.md](../06-requirements/prioritization.md).

### Q-23. Bạn học được gì về công cụ và về bản thân qua dự án?
**[CẦN TỰ VIẾT]** Câu hỏi về trải nghiệm cá nhân, không có đáp án gợi ý. Gợi ý khung: một kỹ năng mới (ví dụ viết SQL để kiểm giả thuyết, dựng RTM), một thói quen bạn sẽ giữ (ghi giả định cạnh con số, tách tương quan và nhân quả), một điều bạn sẽ làm khác (xem phần "What I Would Do Differently" của case study).
**Evidence:** [case-study.md](case-study.md).

### Q-24. OTD của marketplace khác SLA của carrier thế nào, và bạn đo cái nào?
**Gợi ý trả lời:** Hai thứ khác nhau. OTD theo **ngày hứa của marketplace** (khách thấy) gồm cả thời gian seller chuẩn bị, hub và last-mile; SLA của **carrier** chỉ tính từ lúc nhận hàng. Dự án đo OTD theo ngày hứa (D-006) cho KPI-01, KPI-02 vì đó là điều khách và COO quan tâm, nhưng scorecard carrier (BR-015, KPI-11) chỉ so cùng bang hoặc vùng với cỡ mẫu tối thiểu 30 lô để không đổ lỗi cho carrier phần trễ do seller bàn giao muộn. Tôi cũng theo dõi tỷ lệ giao thành công lần đầu (KPI-06: 97.32%, SIMULATED) như chỉ số riêng của last-mile.
**Evidence:** [kpi-definitions.md](../09-kpi/kpi-definitions.md), [business-rules.md](../06-requirements/business-rules.md) BRL-014.

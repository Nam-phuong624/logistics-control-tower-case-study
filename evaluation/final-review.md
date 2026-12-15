---
id: FINAL-REVIEW-001
title: Final Review — Control Tower portfolio
version: 1.0
status: Draft
author: Lead BA (tự đánh giá)
date: 2027-03-26
related: [CASE-001, RTM-001, UATR-001, CR-001, DEC-LOG]
---

# Final Review

> Đây là tự đánh giá của Lead BA, dựa trên các báo cáo của reviewer độc lập ở `evaluation/reports/` (reviewer chấm theo `evaluation/rubric.md`, không phải tôi). Dự án là **mô phỏng**: chưa có bản build, không có số liệu vận hành thật.

## Overall Assessment

| Task | Nội dung | Điểm reviewer (1 đến 5) | Kết luận |
|---|---|---|---|
| T01 | Dữ liệu public, profiling | 4.00 | PASS |
| T02 | Charter, business case | 4.00 | PASS |
| T03 | Đặc tả dữ liệu giả lập | 4.00 | PASS |
| T04 | Generator và kiểm định | 4.33 | PASS |
| T05 | Stakeholder, elicitation | 4.00 | PASS |
| T06 | As-Is, pain point, root cause | 4.00 | PASS |
| T07 | Phân tích dữ liệu, baseline KPI | 4.17 | PASS |
| T08 | To-Be, gap, phương án | 4.33 | PASS |
| T09 | BRD | 4.17 | PASS |
| T10 | Use case, user story, NFR, BRL | 4.17 | PASS |
| T11 | SRS, ERD, state machine, API | 4.17 | PASS |
| T12 | Wireframe, user flow, UI spec | 4.00 | PASS |
| T13 | Backlog, release plan, RTM | 4.17 | PASS |
| T14 | KPI, dashboard | 4.00 | PASS |
| T15 | UAT | 4.00 | PASS |
| T16 | Change request | 4.17 | PASS |
| T17 | Đóng gói portfolio | 4.00 | PASS |

T00 (khởi tạo repo) không có báo cáo review. Điểm trung bình T01 đến T17: **4.10** (T01 đến T16: 4.10; T17: 4.00). Mọi task đều đạt PASS: T01 sau một vòng, T02 sau ba vòng, các task còn lại sau hai vòng.

**Điểm mạnh.**
- Truy vết đầy đủ từ pain point đến test case; một script kiểm máy (`trace_check.py --require-tests`) và mỗi ID chỉ định nghĩa ở một file.
- Trung thực về giới hạn: dữ liệu giả lập luôn có nhãn, G-03 được ghi là rủi ro sau khi thử sáu quy tắc đơn giản không đạt, UAT báo cáo "34 Pass, 1 Fail, 22 chưa chạy" thay vì tuyên bố thành công.
- Quyết định có đánh đổi (57 mục trong `decision-log.md`), gồm cả những quyết định đảo lại kết quả mong đợi (OPT-A có NPV âm ở 7 trên 12 tổ hợp; CR-001 bị hoãn vì lợi ích lẫn hiệu ứng trễ).
- Tài liệu sinh từ script (wireframe, backlog, dashboard, test case) nên tái lập được.

**Điểm yếu.**
- **Không có người dùng thật và không có bản build.** Phỏng vấn và phê duyệt là giả lập; 22 test case chưa chạy; mục tiêu G-01 đến G-04 chưa đo.
- **Phần vận hành dựa trên dữ liệu sinh ra.** Exception, WISMO và tỷ lệ giao thất bại là tham số của generator; chúng minh họa thiết kế, không chứng minh hành vi của Atlas.
- **Một số tham số là giả định chưa kiểm chứng:** velocity 28, năng lực Operator 100 exception mỗi ngày (DEF-001), ngưỡng NO_SCAN, hạn link 72 giờ.
- **Wireframe low-fidelity** vẽ bằng HTML sinh tự động, chưa qua usability test.
- **Lần tăng version tài liệu** ở các task đầu được bổ sung vào change-log muộn (T16), khi reviewer phát hiện thiếu.

## Traceability Check

Output của `python scripts/trace_check.py --require-tests` tại thời điểm viết:

```
BR=21 US=34 PP=12 UC=9 FR=39 RTM_ROWS=36
TRACE_OK
```

Nghĩa là: 21 BR, 34 US, 12 PP, 9 UC, 39 FR đều có mặt trong RTM (36 dòng); mọi dòng đang hoạt động có test case; dòng US-034 mang Status `Deferred (CR-001)` và vẫn có TC-052 đến TC-057. Kiểm tra cuối (chạy trước commit T17):

```
$ python -m pytest -q
26 passed
$ python scripts/check_task.py --all
CHECK T00 ... CHECK T17: PASS (0 issue(s)) cho cả 18 task
ALL_CHECKS_PASSED
```

Ghi chú vận hành: `check_task.py --all` chạy lại các lệnh của từng task (có cả `git ls-remote origin` ở T00 và sinh lại dữ liệu giả lập ở T04). Hai lệnh này lần lượt treo khi Git Credential Manager chờ đăng nhập và lỗi khi một tiến trình khác giữ `data/warehouse.duckdb`; kết quả trên đạt được khi chạy một bản duy nhất với `GIT_TERMINAL_PROMPT=0` và credential helper của `gh` đặt qua biến môi trường (không đổi cấu hình git).

## Gaps and Next Steps

Việc **bạn** nên tự làm (tôi không làm thay được hoặc không nên):

1. **Viết lại phần cá nhân:** các mục đánh dấu **[CẦN TỰ VIẾT]** trong `interview-prep.md` (Q-19, Q-20, Q-23) và đoạn "My Role" của `case-study.md`. Hãy trả lời Q-20 (phần nào dùng AI) bằng lời của bạn trước khi gửi portfolio.
2. **Import backlog vào Jira:** dùng `deliverables/08-delivery/backlog-jira-import.csv` (cột Labels lặp lại, có Epic Name); kiểm mapping Epic và Parent ở lần import đầu.
3. **Dựng lại wireframe trên Figma** từ `deliverables/07-design/wireframes/` và `ui-spec.md`; chạy thử với 2 đến 3 người dùng thật.
4. **Chạy bản thử dữ liệu thật** nếu có (một doanh nghiệp, dữ liệu ticket hoặc vận đơn bất kỳ): thử lại cờ AT_RISK (SPIKE-03), khối lượng NO_SCAN (DEF-001) và phép tách WISMO theo trễ (CR-001) để thay giả định bằng số thật.
5. **Làm UAT thật** nếu có prototype: 22 test case Not run là danh sách việc.
6. **Đọc lại ba quyết định** (D-038, D-041, D-057) và tự giải thích đánh đổi; đó là phần hiring manager sẽ vặn.
7. **Kiểm giấy phép:** dữ liệu Olist là CC BY-NC-SA 4.0; giữ ghi nguồn và dùng phi thương mại.

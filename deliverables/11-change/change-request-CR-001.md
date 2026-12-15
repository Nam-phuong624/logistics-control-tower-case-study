---
id: CR-001
title: Change Request CR-001 — Khách tự đổi lịch giao qua link tracking
version: 1.0
status: Reviewed
author: Lead BA
date: 2027-03-19
related: [BRD-001, US-DOC-001, BRL-DOC-001, NFR-DOC-001, SRS-001, API-001, PRIO-001, REL-001, RTM-001, UAT-001, CHANGELOG-001, DEC-LOG]
---

# Change Request CR-001

> **SIMULATED:** người yêu cầu, thành viên CCB, cuộc họp và quyết định là hư cấu, chỉ minh họa quy trình change control. Số liệu bằng chứng lấy từ lớp dữ liệu giả lập (seed 42, D-028) ghép với bang của khách trong dữ liệu Olist thật; chúng **không** là bằng chứng về Atlas thật. Ước lượng effort, lịch và chi phí là giả định của BA.

## Request

| Trường | Giá trị |
|---|---|
| Mã | CR-001 |
| Người yêu cầu | Camila Souza, Customer Service Lead (SH-05, SIMULATED) |
| Ngày yêu cầu | 2027-03-17, sau khi đọc `uat-execution-report.md` (UATR-001) và dữ liệu lần giao thất bại |
| Loại | Chức năng mới, ảnh hưởng yêu cầu nghiệp vụ, đã baseline ở BRD-001 v1.0 |
| Mô tả | Sau lần giao thất bại đầu tiên, khách nhận một link tracking riêng và tự chọn ngày giao lại, thay vì gọi Customer Service. Yêu cầu của khách được tính là lần giao tiếp theo (tối đa 2 lần thất bại, BRL-004), Operator xác nhận với carrier. |
| Mức khẩn | Người yêu cầu muốn vào R1 (go-live 2027-03-29); BA đánh giá là Should. **Quyết định của CCB ở mục Decision** (tài liệu này ở trạng thái Reviewed) |
| Yêu cầu mới được tạo | BR-021, US-034, BRL-021, NFR-016, FR-038, FR-039, `GET /public/tracking/{token}` và `POST /public/tracking/{token}/reschedule`, TC-052 đến TC-057 |

## Justification

Bằng chứng dưới đây tính bằng `src/change/cr001_evidence.py` và lưu ở `deliverables/11-change/cr001_evidence.csv`. Nhãn **SIMULATED** áp dụng cho mọi dòng vì sự kiện giao thất bại và ticket đều từ lớp giả lập (D-016, D-035). Mẫu số là 97,885 lô DELIVERED hoặc RETURNED (5,279 ticket WISMO của các lô này, trên tổng 5,755 WISMO trong `syn.support_ticket` gồm cả lô LOST và IN_TRANSIT).

**Giả thuyết của người yêu cầu:** lần giao thất bại làm tăng WISMO, đặc biệt ở các bang xa. Phần đúng và phần chưa chứng minh được tách ở dưới.

| Chỉ số | Giá trị | Cơ sở |
|---|---|---|
| Tỷ lệ lô thất bại lần giao đầu, toàn bộ | 2.68% | 2,619 trên 97,885 |
| Northeast / North | 6.03% / 5.56% | 551 trên 9,136; 101 trên 1,818 |
| Southeast / South / Central-West | 2.27% / 1.94% / 2.94% | 1,527 trên 67,199; 272 trên 14,023; 168 trên 5,709 |
| WISMO trên 100 lô: có / không có lần thất bại | 13.17 / 5.18 | 345 ticket trên 2,619 lô; 4,934 ticket trên 95,266 lô |
| WISMO trên 100 lô có lần thất bại, Northeast / Southeast | 20.15 / 11.26 | 111 trên 551; 172 trên 1,527 |
| WISMO trên 100 lô không thất bại, Northeast / Southeast | 6.91 / 4.95 | 593 trên 8,585; 3,252 trên 65,672 |
| Lô thất bại lần đầu mà cũng giao trễ | 755 trên 2,619 (28.8%) | so với 6.7% lô trễ trong toàn bộ 97,885 lô |
| Từ lần thất bại đầu tới giao thành công | trung vị 3.78 ngày, p90 11.6 ngày | 2,619 lô giao sau thất bại |

**Phần đúng.** Lô thất bại có WISMO cao gấp khoảng 2.5 lần (13.17 so với 5.18), cao nhất ở Northeast (20.15), và vùng xa có tỷ lệ thất bại gấp 2.4 đến 2.7 lần Southeast. Dữ liệu ủng hộ lập luận "bang xa thất bại nhiều hơn và hỏi nhiều hơn".

**Phần chưa chứng minh: thất bại hay trễ?** Lô thất bại giao chậm (trung vị 3.78 ngày sau lần thất bại) nên 28.8% trong số đó cũng bị trễ so với ngày hứa. Khi tách theo trễ, ảnh hưởng của lần thất bại **biến mất** trong dữ liệu giả lập:

| Nhóm | WISMO trên 100 lô, **không** thất bại | WISMO trên 100 lô, **có** thất bại |
|---|---|---|
| Giao đúng hạn | 3.00 (2,686 trên 89,475) | 2.52 (47 trên 1,864) |
| Giao trễ | 38.82 (2,248 trên 5,791) | 39.47 (298 trên 755) |

Nghĩa là WISMO do **trễ** gây ra chứ không do bản thân lần thất bại. Đây là hệ quả của cách bộ sinh gán ticket theo trễ (D-035), nên cũng không chứng minh điều ngược lại ở Atlas thật. Với CR-001, ý nghĩa là: đổi lịch tự phục vụ chỉ giảm WISMO nếu nó **rút ngắn thời gian chờ sau lần thất bại** (trung vị 3.78 ngày) để lô không trễ, chứ không phải vì khách thôi hỏi sau khi thất bại.

**Trần lợi ích.** Phần WISMO tăng thêm của nhóm thất bại là 345 − 2,619 × 5.18 / 100 ≈ 209 ticket, tức khoảng 3.6% trong 5,755 WISMO (4.0% trong 5,279 của lô đã giao hoặc hoàn). Đây là trần trên và đã lẫn hiệu ứng trễ; phần thực sự gắn với đổi lịch còn nhỏ hơn. Mục tiêu G-04 chủ yếu phải đến từ BR-012 và BR-013 (R1 và R1.1), không phải từ CR-001. Pain point liên quan: PP-01 (exception phát hiện muộn, gồm giao thất bại), PP-02 (WISMO).

**Giới hạn của bằng chứng.** Tỷ lệ thất bại theo vùng là tham số của bộ sinh dữ liệu, không phải quan sát của Atlas; mối liên hệ giữa ticket, trễ và lần thất bại cũng do bộ sinh gán. Vì vậy CR chỉ được đánh giá là *hợp lý*, chưa được *chứng minh*; điều kiện của quyết định yêu cầu đo lại bằng dữ liệu thật.

## Impact Analysis

Cột "Trạng thái" cho biết phần đã sửa tài liệu ở T16 và phần hoãn tới khi R2 được kích hoạt.

### Tài liệu và ID bị ảnh hưởng

| Loại | ID | Thay đổi | Tài liệu, version | Trạng thái |
|---|---|---|---|---|
| Business requirement | BR-021 | Thêm: khách đổi lịch giao qua link riêng sau lần thất bại đầu, Should, R2 | `brd.md` 1.0 → 1.1 (bảng phase, Customer Communication, Success Metrics) | Đã sửa |
| Business requirement | BR-011, BR-012, BR-013, BR-014 | Không đổi nội dung; BR-021 phụ thuộc BR-011 (lần giao), BR-012 (WISMO) và BR-014 (cổng pháp lý) | `brd.md` | Không đổi |
| User story | US-034 | Thêm (EP-04, Size L, AC-1 đến AC-4: gửi link, đổi ngày, giới hạn 2 lần, link hết hạn) | `user-stories.md` 1.0 → 1.1 | Đã sửa |
| User story | US-019, US-024 | Không đổi; cần chạy hồi quy khi R2 kích hoạt (ghi lần giao, cổng pháp lý) | n/a | Không đổi |
| Business rule | BRL-021 | Thêm: đổi lịch là lần giao tiếp theo, hạn link 72 giờ, cửa sổ 3 ngày làm việc | `business-rules.md` 1.1 → 1.2 | Đã sửa |
| Business rule | BRL-004, BRL-009, BRL-013, BRL-019 | Không đổi giá trị; BRL-021 tham chiếu cả bốn. Nếu Legal duyệt, BRL-019 cần thêm "link" vào danh sách trường nội dung | `business-rules.md` | BRL-019 sửa khi Legal duyệt |
| NFR | NFR-016 | Thêm: token ≥ 128 bit, hạn 72 giờ, 10 yêu cầu mỗi phút mỗi IP, không dữ liệu cá nhân | `nfr.md` 1.0 → 1.1 | Đã sửa |
| NFR | NFR-008, NFR-009 | Không đổi; trang công khai chịu NFR-008 (LGPD) và nhật ký NFR-009 | n/a | Không đổi |
| SRS | FR-038, FR-039, IF-7 | Thêm: phát hành link qua đường thông báo của FR-023; ghi yêu cầu đổi lịch là lần giao tiếp theo | `srs.md` 1.1 → 1.2 | Đã sửa |
| API | `GET /public/tracking/{token}`, `POST /public/tracking/{token}/reschedule` | Thêm hai endpoint không đăng nhập, mã lỗi 404, 409, 410, 429 | `api/openapi.yaml` 1.1.0 → 1.2.0 | Đã sửa |
| Data model | Entity yêu cầu đổi lịch và entity token (chưa đặt tên; tên và ID do `erd.md` và `data-dictionary.md` cấp khi R2 kích hoạt) | Thêm hai entity gắn `exception` và `shipment` | `erd.md`, `data-dictionary.md` | **Hoãn** tới R2 |
| State machine | SM-001 | Thêm trạng thái con "đã yêu cầu đổi lịch" của exception giao thất bại; không đổi trạng thái lô | `state-machine.md`, `sequence-diagrams.md` | **Hoãn** tới R2 |
| Screen | SCR-05 (hiện có); trang công khai cho khách (chưa có ID) | SCR-05 hiển thị yêu cầu đổi lịch cho Operator; một màn hình công khai mới và thông điệp lỗi link hết hạn. ID màn hình mới sẽ được cấp trong `ui-spec.md` khi R2 kích hoạt, CR này không định nghĩa SCR mới | `ui-spec.md`, `wireframes/` | **Hoãn** tới R2 |
| Use case | UC-04 | Thêm luồng thay thế "khách đổi lịch" | `use-cases.md` | **Hoãn** tới R2 |
| Priority và release | US-034 | Should, R2; tổng Should 13 story, 45 điểm; tổng 34 story, 100 điểm | `prioritization.md` 1.1 → 1.2; `release-plan.md` 1.1 → 1.2 | Đã sửa |
| RTM và backlog | BR-021, US-034, FR-038, FR-039, TC-052 đến TC-057 | Thêm dòng RTM với Status `Deferred (CR-001)`; backlog 34 story | `rtm.csv`, `backlog-jira*.csv` | Đã sửa |
| Test case | TC-052 đến TC-057 | Thêm sáu TC (link sau cổng pháp lý, đổi ngày, không có lần giao thứ 3, link hết hạn, token và giới hạn tần suất, không dữ liệu cá nhân) | `test-cases.csv` | Đã sửa (chạy ở UAT R2) |
| Test case hồi quy | TC-011, TC-017, TC-018, TC-048 | Chạy lại khi R2 kích hoạt (tối đa 2 lần thất bại, khung gửi, cổng pháp lý, che dữ liệu khách) | `test-cases.csv` | Không đổi |

### Effort, schedule, cost, risk

Mọi con số trong bảng này là giả định của BA (SIMULATED), không có đơn giá nhân sự thật.

| Chiều | Đánh giá |
|---|---|
| Effort | US-034 = 5 điểm (Size L). Cộng việc không có điểm: cập nhật ERD, DD, SM, SEQ, wireframe, UC-04 (khoảng 2 ngày BA) và kiểm thử bảo mật NFR-016 (khoảng 3 ngày). |
| Schedule (nếu vào R1) | Vào ngày yêu cầu (2027-03-17) và ngày quyết định (2027-03-19), Sprint 5 đã kết thúc 2027-03-14 và Sprint 6 (từ 2027-03-15) dành cho UAT, sửa lỗi, "không thêm story" (REL-001). Hai cách đưa US-034 vào R1: (a) **nhồi vào Sprint 6**: US-034 (5 điểm) cộng thiết kế và kiểm thử bảo mật chen vào đúng lúc UAT, bản build đổi giữa chừng nên các TC đã chạy phải chạy lại, Exit Criteria của UAT-001 (100% Critical Pass) không còn đo được trên một bản build ổn định; (b) **thêm một sprint trước go-live**: lùi go-live khỏi 2027-03-29 ít nhất 2 tuần (một sprint). Cả hai đều trực tiếp đe dọa mốc go-live. |
| Schedule (nếu R2) | R2 từ 17 lên 22 điểm; không chạm R1 và R1.1; go-live 2027-03-29 giữ nguyên. |
| Cost | Nếu chi phí build tỷ lệ tuyến tính theo điểm (giả định): 5 trên 100 điểm = 5% × trần R$ 102,856.70 (D-012) ≈ **R$ 5,142.84**, chưa gồm kiểm thử bảo mật và giấy phép gateway. Không đổi chi phí R1 nếu hoãn. |
| Benefit (trần) | Khoảng 209 ticket WISMO trong dữ liệu giả lập (3.6% trong 5,755 WISMO), đã lẫn hiệu ứng trễ; đổi lịch chỉ lấy một phần. Chưa quy ra R$ vì chưa có chi phí xử lý mỗi ticket đã xác nhận. |
| Risk | (1) **Pháp lý:** tin nhắn có link là thông báo chủ động nên chịu BRL-019 và BR-014; DEP-3 (căn cứ LGPD, OQ-06) chưa có, vì vậy vào R1 sẽ bị chặn như nhóm thông báo. (2) **Bảo mật:** link công khai là bề mặt tấn công mới (đoán token, lộ dữ liệu); giảm bằng NFR-016. (3) **Vận hành:** ngày khách chọn chỉ là yêu cầu cho tới khi carrier xác nhận (IF-5, OQ-03); nếu hiển thị như đã xếp, khách sẽ gọi CS khi carrier từ chối. (4) **Lợi ích:** trần thấp và dựa trên dữ liệu giả lập. |

## Options

| Phương án | Nội dung | Ưu | Nhược |
|---|---|---|---|
| A. Chấp nhận vào R1 | Làm US-034 ngay: nhồi vào Sprint 6 (đang UAT) hoặc thêm một sprint và lùi go-live 2027-03-29 | Người yêu cầu hài lòng; xử lý sớm vùng xa | Làm hỏng UAT đang chạy trên bản build ổn định hoặc lùi go-live ít nhất 2 tuần; DEP-3 chưa có nên không bật được; thêm bề mặt bảo mật trước go-live; lợi ích trần 3.6% WISMO và chưa tách khỏi hiệu ứng trễ |
| **B. Hoãn sang R2** | Ghi nhận yêu cầu và API ngay, build ở R2 sau khi Legal và dữ liệu thật xác nhận | Giữ R1 nguyên vẹn; có thời gian xin phê duyệt Legal; đo lại bằng dữ liệu thật trước khi build; chi phí thiết kế đã được ghi nhận | Khách vùng xa chưa có tự phục vụ trong 3 tháng đầu; Customer Service tiếp tục xử lý bằng tay |
| C. Từ chối | Không làm | Không tốn công; không thêm rủi ro | Mất cơ hội giảm WISMO ở nhóm có tỷ lệ cao nhất; người yêu cầu có thể tự dựng quy trình ngoài hệ thống |

## Decision

| Trường | Giá trị |
|---|---|
| Quyết định | **Phương án B: hoãn sang R2** (Deferred) |
| Ngày | 2027-03-19 |
| CCB (SIMULATED) | Ricardo Alves (COO, chủ tọa), Camila Souza (Customer Service Lead, người yêu cầu), Fernanda Costa (Head of Transportation), André Nogueira (IT Lead), Legal / DPO (chưa gán tên, tham dự) |
| Lý do | R1 đã khóa phạm vi, Sprint 5 đã đóng (2027-03-14) và Sprint 6 dành cho UAT; DEP-3 chưa có nên R1 không thể bật link; lợi ích trần thấp (3.6% WISMO), chưa tách khỏi hiệu ứng trễ và chỉ có bằng chứng giả lập |
| Điều kiện | (1) Legal / DPO xác nhận bằng văn bản căn cứ pháp lý cho tin nhắn có link trước khi R2 bắt đầu; (2) sau 8 tuần vận hành R1, đo lại WISMO trên lô có và không có lần giao thất bại **tách theo lô trễ và đúng hạn** bằng dữ liệu ticket thật, và đo thời gian từ lần thất bại tới giao lại, rồi mới chốt mục tiêu của BR-021; nếu lô thất bại đúng hạn không có WISMO cao hơn thì CR chuyển thành mục tiêu giảm thời gian giao lại, không phải giảm WISMO; (3) carrier xác nhận cách nhận yêu cầu đổi lịch (OQ-03) trước khi bắt đầu build; (4) khi R2 kích hoạt, cập nhật ERD, DD, SM-001, SEQ-001, UC-04, wireframe và chạy hồi quy TC-011, 017, 018, 048 cùng TC-052 đến TC-057 |
| Trạng thái RTM | Dòng US-034 của `rtm.csv` có Status `Deferred (CR-001)` và vẫn mang TC-052 đến TC-057 (viết trước để R2 chạy; `trace_check.py` miễn kiểm tra TC cho dòng Deferred nhưng ở đây TC có sẵn) |
| Ghi nhận | `change-log.md` (các dòng ngày 2027-03-19), D-057 trong `decision-log.md` |

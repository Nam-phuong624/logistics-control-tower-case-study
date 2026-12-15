---
id: OPT-ANALYSIS-001
title: Options Analysis and Recommendation
version: 1.1
status: Draft
author: Lead BA
date: 2027-01-27
related: [BC-001, CHARTER-001, TOBE-001, GAP-REG-001, AR-001, RCA-001]
---

# Options Analysis

> **SIMULATED:** chi phí, tỷ lệ thu lợi, tiến độ đưa vào giá trị và tỷ lệ chiết khấu là giả định (D-014, D-023, D-039, D-040). Lợi ích tính trên khối lượng đơn thật (REAL) nhân đơn giá giả định. Mô tả phương án B là chung, **không nêu tên vendor thật**. Tính toán bởi `src/analysis/cost_benefit.py` → `cost_benefit.csv`, `cost_benefit_incremental.csv`, `weighted_scores.csv`, `weighted_scores_sensitivity.csv`, `weighted_scores_score_sensitivity.csv` (cùng thư mục). Tiền tố ID `OPT-*` chưa có trong `docs/conventions.md`; được định nghĩa duy nhất tại file này (D-039).

## Options

T08 dùng nhãn **OPT-0, OPT-A, OPT-B, OPT-C**; business case BC-001 dùng nhãn A đến D (A là Do nothing). Bảng ánh xạ để tránh nhầm; chi phí và tỷ lệ thu lợi lấy nguyên từ BC-001 (không ước lượng lại).

| T08 | BC-001 | Mô tả | Chi phí năm 1 (R$) | Vận hành năm 2 đến 3 (R$/năm) | Tỷ lệ thu lợi low / base / high |
|---|---|---|---|---|---|
| **OPT-0** | A | **Do nothing** (baseline): giữ quy trình hiện tại | 0 | 0 | 0% |
| **OPT-A** | B | **Cải tiến quy trình**: bảng tính theo dõi, họp giao ban hằng ngày, điều chỉnh SLA và quy trình với carrier, danh sách seller bàn giao muộn thủ công, playbook cho tháng cao điểm | 25,000 | 0 | 15% / 25% / 40% |
| **OPT-B** | C | **Mua nền tảng SaaS visibility** (mô tả chung): bộ tích hợp carrier có sẵn, theo dõi và cảnh báo chuẩn của nhà cung cấp; hạn chế với định dạng carrier Brazil và quy tắc tùy biến | 90,000 | 60,000 | 50% / 70% / 90% |
| **OPT-C** | D | **Tự xây module Control Tower** (MVP gọn): tích hợp API carrier, dòng thời gian sự kiện, hàng đợi exception, dashboard hai tầng, scorecard (phạm vi: GAP-REG-001) | 120,000 | 20,000 | 80% / 100% / 100% |

Ghi chú: (src: `src/analysis/cost_of_problem.py` OPTIONS; `deliverables/00-project/cost_outputs/options_comparison.csv`). OPT-A không đáp ứng G-03 (không có cờ sớm); OPT-B đáp ứng một phần (hạn chế tích hợp carrier Brazil); OPT-C đáp ứng đầy đủ trên thiết kế (BC-001).

## Evaluation Criteria

Trọng số tổng 100, chọn theo ưu tiên của dự án: chi phí và khả năng chi trả (Finance, ngân sách R$ 120,000, D-012), mức khớp yêu cầu G-01..G-04 (sponsor), tiến độ 12 tuần (charter), rủi ro tích hợp (IT, C-03).

| Tiêu chí | Trọng số | Cách chấm (1 đến 5, cao là tốt) |
|---|---|---|
| Cost | 20 | Quy tắc cố định theo tổng chi phí 3 năm: ≤ R$ 30,000 là 5; ≤ 100,000 là 4; ≤ 170,000 là 3; ≤ 250,000 là 2; lớn hơn là 1 |
| Time-to-value | 15 | Số tháng tới khi có giá trị: 5 là ≤ 1 tháng; 3 là 3 đến 5 tháng; 1 là không có |
| Fit with requirements | 20 | Mức đáp ứng G-01..G-04 và GAP Must: cờ sớm trong vận chuyển, dashboard theo lane, hàng đợi exception, thông báo hai mức |
| Integration effort | 10 | Công sức tích hợp 5 carrier và hệ thống hiện có: 5 là không cần, 2 là nhiều |
| Scalability | 10 | Khả năng tăng khối lượng và thêm client, thêm carrier |
| Risk | 15 | Rủi ro thực hiện và rủi ro kết quả (phạm vi, tiến độ, adoption, dữ liệu): 5 là thấp |
| Vendor lock-in | 10 | 5 là không phụ thuộc nhà cung cấp |
| **Tổng** | **100** | |

**Thang Time-to-value (đầy đủ):** 5 là ≤ 1 tháng; 4 là 2 tháng; 3 là 3 đến 5 tháng; 2 là 6 đến 9 tháng; 1 là từ 10 tháng trở lên hoặc không bao giờ (OPT-0). **Thang Fit:** 5 là đáp ứng đầy đủ và đã có bằng chứng cho G-03; 4 là đáp ứng các GAP Must bằng công cụ nhưng G-03 chưa chứng minh; 3 là đáp ứng một phần các GAP Must bằng công cụ; 2 là chỉ đáp ứng bằng quy trình thủ công; 1 là không đáp ứng. Điểm Fit và Risk là **phán đoán của BA** (SIMULATED), được kiểm bằng độ nhạy điểm (xem dưới).

**Bộ lọc loại trừ (must-have gate):** một phương án chỉ được chọn làm *giải pháp đích* nếu **Fit ≥ 3**, tức công cụ tự động hóa được ít nhất một phần các GAP Must chính (GAP-01, GAP-02, GAP-03; bảng tính thủ công không tính). Bộ lọc tách khỏi điểm có trọng số vì điểm cộng dồn cho phép phương án rẻ và nhanh che mất việc không đáp ứng yêu cầu bắt buộc (src: `weighted_scores.csv`, cột `passes_must_have_gate`).

## Weighted Scoring

Điểm 1 đến 5 × trọng số; điểm cuối = tổng / 100 (thang 1 đến 5). (src: `weighted_scores.csv`)

| Tiêu chí (trọng số) | OPT-0 | OPT-A | OPT-B | OPT-C |
|---|---|---|---|---|
| Cost (20) | 5 | 5 | 2 | 3 |
| Time-to-value (15) | 1 | 5 | 3 | 3 |
| Fit with requirements (20) | 1 | 2 | 3 | 4 |
| Integration effort (10) | 5 | 4 | 3 | 2 |
| Scalability (10) | 1 | 1 | 4 | 4 |
| Risk (15) | 2 | 4 | 3 | 2 |
| Vendor lock-in (10) | 5 | 5 | 2 | 4 |
| **Tổng có trọng số (tối đa 500)** | 275 | **375** | 280 | 315 |
| **Điểm 1 đến 5** | 2.75 | **3.75** | 2.80 | 3.15 |
| **Hạng (chưa lọc)** | 4 | **1** | 3 | 2 |
| **Qua bộ lọc must-have (Fit ≥ 3)** | Không | Không | Có | Có |
| **Hạng sau bộ lọc** | loại | loại | 2 | **1** |

**Giải thích điểm:**

- **Cost:** theo quy tắc: tổng 3 năm OPT-0 R$ 0, OPT-A R$ 25,000, OPT-C R$ 160,000 (120,000 + 2 × 20,000), OPT-B R$ 210,000 (90,000 + 2 × 60,000).
- **Time-to-value:** OPT-A có giá trị sau khoảng 1 tháng (họp giao ban, danh sách thủ công); OPT-B khoảng 5 tháng (chọn nhà cung cấp, mua sắm, cấu hình tích hợp); OPT-C khoảng 3 tháng theo gantt 12 tuần của charter, go-live 2027-03-29. OPT-0 không tạo giá trị.
- **Fit:** OPT-A chỉ đáp ứng bằng quy trình thủ công và không có cờ trong vận chuyển (2). Dữ liệu thật cho thấy không quy tắc đơn giản chỉ tại pickup nào đạt G-03: precision cao nhất 32.82% (R2) nhưng recall chỉ 15.55%; recall cao nhất 65.79% (R4) ở precision 14.32%; không quy tắc nào gần 80% và 40% (in-sample; src: `deliverables/04-analysis/results/11_early_warning_feasibility.csv`). OPT-B đáp ứng một phần vì tích hợp carrier Brazil và quy tắc lane tùy biến có thể bị giới hạn (3; giả định, chưa có RFI). OPT-C đáp ứng toàn bộ GAP Must bằng công cụ và cho phép tùy biến quy tắc theo lane tốt nhất; nhưng cờ G-03 là giả thuyết chưa chứng minh nên chấm **4**, không phải 5. OPT-B có thể có sẵn tính năng ETA và cảnh báo rủi ro, nhưng chưa có báo giá hay RFI để khẳng định mức đạt G-03 của OPT-B hay OPT-C.
- **Integration effort:** OPT-A chỉ cần email và bảng tính (4); OPT-B có bộ tích hợp sẵn một phần nhưng vẫn phải cấu hình 5 carrier với định dạng khác nhau (3); OPT-C phải xây adapter cho từng carrier (2). IT lo phạm vi tích hợp (INT-07, C-03).
- **Scalability:** bảng tính không mở rộng khi khối lượng tăng (1); nền tảng SaaS và module tự xây đều mở rộng được (4).
- **Risk:** OPT-A thấp (4); OPT-B có rủi ro phù hợp và hạn chế tùy biến (3); OPT-C có rủi ro phạm vi 12 tuần và tích hợp (2); OPT-0 giữ rủi ro tháng đột biến tiếp tục (2).
- **Vendor lock-in:** OPT-B phụ thuộc nhà cung cấp (2); OPT-C tự sở hữu nhưng phụ thuộc đội ngũ nội bộ (4).

**Độ nhạy của điểm:** dịch từng điểm phán đoán ±1 (OPT-C: Fit, Risk, Integration; OPT-B: Fit, Risk; OPT-A: Fit), 12 trường hợp (src: `weighted_scores_score_sensitivity.csv`): **OPT-A vẫn hạng nhất khi chưa lọc ở cả 12 trường hợp**; sau bộ lọc must-have, **OPT-C hạng nhất ở 11 trên 12**, trường hợp còn lại (OPT-A Fit +1 lên 3) OPT-A qua bộ lọc và thắng. OPT-C hơn OPT-B từ 0.15 đến 0.55 điểm ở các dịch chuyển đơn; dịch chuyển kép (OPT-C Fit −1 và OPT-B Fit +1) đảo thứ tự (2.95 so với 3.00), nên thứ tự OPT-C trước OPT-B chưa chắc chắn và cần RFI.

**Độ nhạy của trọng số:** dịch ±5 điểm trọng số của từng tiêu chí (chia đều cho các tiêu chí còn lại), OPT-A vẫn xếp hạng nhất ở cả 14 trường hợp (src: `weighted_scores_sensitivity.csv`). Khoảng cách OPT-A với OPT-C là 0.60 điểm (3.75 so với 3.15). Điểm này phản ánh một lựa chọn rẻ và nhanh, không phản ánh khả năng đáp ứng G-03; vì vậy "Fit" được xem xét riêng ở phần Recommendation.

## Cost-Benefit

Phân tích 3 năm bằng `src/analysis/cost_benefit.py` (kết quả: `cost_benefit.csv`, 4 phương án × 4 kịch bản lợi ích × 3 bộ tỷ lệ thu lợi = 48 dòng).

**Giả định mới (SIMULATED, D-039, D-040):** tỷ lệ chiết khấu 10% (độ nhạy 8% và 15%); chi phí năm 1 phát sinh tại t = 0, chi phí vận hành cuối năm 2 và 3; lợi ích cuối mỗi năm; lợi ích năm 1 nhân hệ số ramp = (12 − số tháng tới giá trị) / 12: OPT-A 0.917, OPT-C 0.750, OPT-B 0.583. Lợi ích đầy đủ lấy từ `benefit_scenario.csv` (kịch bản base R$ 47,618.90/năm, tức dữ liệu thật nhân đơn giá giả định), nhân tỷ lệ thu lợi của từng phương án.

**Kịch bản base (trần 8%, tỷ lệ thu lợi base):**

| Phương án | Chi phí 3 năm (R$) | Lợi ích 3 năm (R$) | Net 3 năm (R$) | NPV 10% (R$) | Payback (năm) | ROI 3 năm |
|---|---|---|---|---|---|---|
| OPT-0 | 0 | 0 | 0 | 0 | không áp dụng | không áp dụng |
| **OPT-A** | 25,000 | 34,722.11 | +9,722.11 | **+3,703.42** | **2.18** | +38.89% |
| OPT-B | 210,000 | 86,110.84 | −123,889.16 | −114,397.08 | không hoàn vốn trong 3 năm | −58.99% |
| OPT-C | 160,000 | 130,951.98 | −29,048.02 | −43,956.54 | không hoàn vốn trong 3 năm | −18.16% |

(src: `cost_benefit.csv`. Net của OPT-A và OPT-B lệch với BC-001 (+10,714.18 và −110,000.31) vì T08 có thêm hệ số ramp năm 1; OPT-C −29,048.02 so với −17,143.30 trong BC-001 cũng vì ramp.)

**Độ nhạy theo kịch bản lợi ích (NPV 10%, tỷ lệ thu lợi base, R$):**

| Kịch bản lợi ích | OPT-A | OPT-B | OPT-C |
|---|---|---|---|
| Base (trần 8%, ×12/8) | +3,703.42 | −114,397.08 | −43,956.54 |
| Optimistic (trần 6%) | +10,498.31 | −97,762.55 | −18,484.94 (payback 2.95 năm) |
| Conservative (trần 10%) | −2,033.61 | −128,441.85 | −65,462.59 |
| Cơ sở 20 tháng (×12/20) | −9,468.71 | −146,643.64 | −93,334.04 |

- Trong 12 tổ hợp (4 kịch bản × 3 bộ tỷ lệ thu lợi), phương án có NPV cao nhất là **OPT-A ở 5 tổ hợp** và **OPT-0 ở 7 tổ hợp** (cơ sở 20 tháng và mọi tổ hợp tỷ lệ thu lợi thấp); **OPT-B và OPT-C không bao giờ cao nhất**. Ngay cả ở kịch bản optimistic với tỷ lệ thu lợi tối đa, NPV của OPT-C vẫn âm (−18,484.94).
- Độ nhạy chiết khấu: ở kịch bản base, NPV của OPT-C là −41,327.79 (8%) và −49,900.46 (15%); OPT-A +4,761.06 và +1,318.51 (src: `cost_benefit.csv`). Kết luận không đổi theo tỷ lệ chiết khấu.
- **Phân tích tăng thêm** (OPT-C trên nền OPT-A đã thực hiện, chi phí OPT-A đã chìm, không tính ramp nên là cận trên): lợi ích tăng thêm R$ 35,714.18/năm, chi phí tăng thêm 3 năm R$ 160,000, net tăng thêm −52,857.47; chi phí năm 1 tối đa để hòa vốn là **R$ 67,142.53** (src: `cost_benefit_incremental.csv`). Cao hơn nhiều so với 102,856.70 của BC-001 vì nền A đã lấy 25% lợi ích.
- **Giới hạn:** lợi ích tính từ chi phí mỗi đơn trễ giả định (D-009, D-010, D-022); các tháng đột biến chỉ xảy ra 3 trong 20 tháng; giá trị chiến lược (giữ hợp đồng client, giảm rủi ro đột biến) chưa được định lượng và có thể lớn hơn tiền ticket (INT-01). Bảng NPV vì thế đánh giá thấp OPT-C nếu giá trị chiến lược có thật.

## Recommendation

**Đề xuất:** hai giai đoạn. OPT-A là bước đi đầu có rủi ro bị chặn trên; OPT-C là giải pháp đích có điều kiện. Đề xuất này dựa trên cấu trúc rủi ro, không dựa trên NPV, vì NPV không phân biệt rõ.

**Số liệu cần nói thẳng (src: `cost_benefit.csv`):** NPV của OPT-A dương ở kịch bản base (+3,703.42) và optimistic (+10,498.31), nhưng **âm ở 7 trên 12 tổ hợp** (4 kịch bản lợi ích × 3 bộ tỷ lệ thu lợi), gồm conservative (−2,033.61) và cơ sở 20 tháng (−9,468.71) ở tỷ lệ base. **OPT-0 (không làm gì) có NPV cao nhất ở 7 trên 12 tổ hợp**, OPT-A ở 5. Kết quả này cho thấy lợi ích của OPT-A mỏng và phụ thuộc giả định đơn giá và sự xuất hiện của tháng spike (3 trong 20 tháng); nó không chứng minh OPT-A sinh lời.

**Vì sao vẫn bắt đầu OPT-A:** (1) **thua lỗ tối đa bị chặn ở R$ 25,000**, thấp hơn nhiều so với R$ 160,000 đến 210,000 của OPT-C và OPT-B; (2) **1 tháng tới giá trị**, nhanh nhất; (3) **đảo ngược được**: không có hợp đồng dài hạn, rút về OPT-0 bất cứ lúc nào; (4) **tạo dữ liệu đo đạc** (danh sách seller muộn, tỷ lệ xử lý, tháng spike) mà cổng tuần 6 và quyết định OPT-C cần, vì hiện chưa có dữ liệu thật của Atlas. OPT-A cũng là bước chuẩn bị không hối tiếc cho OPT-C (từ điển mã trạng thái, vai trò, quy trình ca).

1. **Bắt đầu ngay OPT-A (Phase 1a, Sprint 1 đến 3):** cải tiến quy trình, danh sách seller bàn giao muộn hằng ngày (GAP-05), họp giao ban và quy trình cảnh báo hai tầng thử bằng bảng tính (GAP-03, GAP-07 bản thủ công), chuẩn hóa mã trạng thái và biểu mẫu carrier (GAP-02 bước đầu), thiết lập quy trình cảnh báo trước chế tài (GAP-08), **playbook tháng cao điểm và tiêu chí đổi carrier (GAP-13)**.
2. **Giữ OPT-C (tự xây MVP gọn) làm giải pháp đích có điều kiện**, ra quyết định ở cổng go/no-go tuần 6. OPT-A không qua bộ lọc must-have (Fit 2) nên không thể là giải pháp đích; OPT-C là phương án qua bộ lọc có điểm cao nhất (3.15) và cho phép tùy biến quy tắc theo lane tốt nhất. NPV của OPT-C âm ở mọi kịch bản (−43,956.54 ở base), nên chỉ đi tiếp nếu **một** trong các điều kiện của BC-001 (D-012) thỏa: chi phí build ≤ R$ 102,856.70 (hoặc ≤ R$ 67,142.53 khi tính tăng thêm trên nền OPT-A); hoặc sponsor chấp nhận rõ giá trị chiến lược chưa định lượng; hoặc Finance xác nhận phạt SLA thực lớn hơn giả định D-022.
3. **OPT-B (SaaS)** không được chọn: hạng 3 (2.80) và NPV âm nhất (−114,397.08); chỉ dùng làm điểm so sánh bằng báo giá thật (RFI). OPT-B có thể có sẵn tính năng ETA và cảnh báo nhưng hạn chế tùy biến theo lane và tích hợp carrier Brazil (giả định, chưa có RFI). Thứ tự OPT-C trước OPT-B không chắc chắn (chênh 0.35 điểm, dịch chuyển kép đảo thứ tự); nếu báo giá thấp hơn nhiều so với R$ 210,000 3 năm thì xét lại.

**Tiêu chí dừng OPT-A (đề xuất, SIMULATED, cần sponsor phê duyệt):** mức hòa vốn 3 năm không chiết khấu của R$ 25,000 là R$ 8,333/năm, tương đương **17.5%** khoản lợi ích tiềm năng R$ 47,618.90/năm (kịch bản base; so với tỷ lệ thu lợi giả định 25%, thấp nhất 15%).
- **Mốc tháng 3 (chỉ số dẫn):** dừng và rút về OPT-0 nếu cả hai: (a) dưới 80% đơn có cờ seller muộn được liên hệ trong ngày; (b) tỷ lệ trễ của nhóm đơn có cờ và đã được xử lý không thấp hơn đáng kể so với nền 20.82% (không giảm ít nhất 3 điểm phần trăm).
- **Mốc tháng 6 hoặc sau tháng spike đầu tiên (chỉ số kết quả), tùy cái nào đến sau:** dừng nếu khoản tiết kiệm đo được dưới 17.5% lợi ích tiềm năng (dưới R$ 8,333/năm quy đổi). Lý do chờ: tháng spike chỉ 3 trong 20 tháng, nên 3 tháng đầu có thể không có spike nào.
- Chi phí chìm tối đa khi dừng: R$ 25,000.

**Rủi ro:**

| Rủi ro | Mức | Giảm thiểu |
|---|---|---|
| Mọi chi phí, tỷ lệ thu lợi, ramp, chiết khấu là SIMULATED | Cao | Báo giá thật cho OPT-B và OPT-C trước cổng tuần 6; xác nhận phạt SLA với Finance (OQ-01) |
| G-03 (recall ≥ 80%, precision ≥ 40%) có thể không đạt: sáu quy tắc đơn giản tại pickup không đạt (Finding 8, AR-001); tín hiệu in-transit là giả thuyết | Cao | Đo trên dữ liệu thật của Atlas khi có; coi G-03 là rủi ro và cho phép điều chỉnh mục tiêu (D-038) |
| Lợi ích chỉ xuất hiện ở các tháng đột biến (3 trong 20 tháng) | Cao | Báo cáo cả cơ sở 20 tháng; giá trị chiến lược cần sponsor xác nhận |
| Phạm vi tích hợp 5 carrier không kịp 12 tuần (C-03) | Trung bình | Phase 1 chỉ 2 carrier có API và 1 CSV; carrier còn lại biểu mẫu chuẩn |
| Đội vận hành không dùng công cụ (R-06) | Trung bình | OPT-A tạo thói quen vận hành trước; đồng thiết kế với Hub Ops |
| Hiểu sai RJ, ES là lane thường trực: 68.54% đơn trễ của RJ rơi vào hai tháng spike (D-038) | Thấp | Giữ G-02 ở Northeast; dashboard tách spike và ngoài spike; playbook spike cho RJ, ES |

**Điều kiện tiên quyết:** (1) sponsor phê duyệt OPT-A ngay; (2) báo giá thật cho OPT-B và OPT-C trước tuần 6; (3) Finance xác nhận mức phạt SLA; (4) danh sách carrier có API (OQ-03); (5) Legal/DPO xác nhận căn cứ thông báo chủ động (OQ-06).

**Phương án dự phòng:** nếu cổng tuần 6 không đạt, dừng ở OPT-A (đã triển khai) kết hợp playbook cho tháng cao điểm (GAP-13); nếu OPT-A chạm tiêu chí dừng ở trên, rút về OPT-0.

**Nhất quán với BC-001:** BC-001 khuyến nghị tiếp tục Discovery và đặt cổng tuần 6, với phương án dự phòng là cải tiến quy trình (BC-001 phương án B, ở đây là OPT-A) và loại SaaS. T08 xác nhận và làm rõ hai điểm: OPT-A nên bắt đầu ngay chứ không chỉ là dự phòng (vì rủi ro bị chặn trên, không vì NPV), OPT-A không qua bộ lọc must-have nên chỉ là bước đệm, và OPT-C có điều kiện kèm ngưỡng tăng thêm R$ 67,142.53 nếu OPT-A đã làm.

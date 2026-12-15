---
id: BC-001
title: Business Case — Control Tower Phase 1
version: 1.1
status: Draft
author: Lead BA
date: 2026-12-15
related: [CHARTER-001, DATA-PROFILE-001, DEC-LOG]
---

## Current Situation

Số liệu thật từ Olist (đơn delivered, định nghĩa trễ D-006); đơn giá và tỷ lệ giả lập gắn nhãn **SIMULATED**. Nguồn: `deliverables/00-project/cost_outputs/` (ghi tắt `co/`, do `src/analysis/cost_of_problem.py` sinh ra) và `deliverables/01-data/profile_outputs/`.

- 8 tháng đầy đủ gần nhất (đơn mua 2018-01..2018-08): **52,777** đơn delivered, **4,078** đơn trễ, tức **7.73%**. Quy đổi năm (x12/8, D-013): **79,166** đơn và **6,117** đơn trễ (src: `co/cost_of_problem.csv`).
- **Vấn đề nằm ở đỉnh, không phải ở mức trung bình.** 2018-02 (14.13%) và 2018-03 (18.96%) chiếm **55.3%** số đơn trễ của cửa sổ; các tháng khác trễ **4.65%**, và 5 tháng gần nhất **4.42%** (src: `co/late_by_month.csv`, `co/baseline_metrics.csv`). Vì vậy lợi ích của Control Tower được mô hình hóa là **cắt các tháng đột biến**, không phải giảm trung bình (D-011).
- Northeast trễ **14.44%**, Southeast **6.95%** trong cùng giai đoạn (src: `co/baseline_by_region.csv`).
- Đơn trễ có điểm review trung bình **2.27**, đơn đúng hạn **4.29** (src: `deliverables/01-data/profile_outputs/review_by_lateness.csv`).
- Hiện không có timeline thống nhất và không có cờ rủi ro SLA; ngoại lệ xử lý thủ công (scenario).

## Cost of the Problem

Công thức: số lượng **thật** × đơn giá **SIMULATED** (D-009, D-010, D-022). Mỗi đơn giá là giả định, không phải số đo.

| Hạng mục | Số lượng (năm) | Đơn giá (R$) | Chi phí/năm (R$) | Cơ sở |
|---|---|---|---|---|
| Ticket WISMO từ đơn trễ (40% đơn trễ) | 2,447 | 6.00 | 14,680.80 | SIMULATED |
| Ticket WISMO từ đơn đúng hạn (3%) | 2,191 | 6.00 | 13,148.82 | SIMULATED |
| Voucher đền bù (20% đơn trễ) | 1,223 | 15.00 | 18,351.00 | SIMULATED |
| Xử lý exception thủ công | 6,117 | 8.00 | 48,936.00 | SIMULATED |
| Phạt SLA từ marketplace client (giả định hợp đồng, D-022) | 6,117 | 10.00 | 61,170.00 | SIMULATED |
| **Tổng** | | | **156,286.62** | SIMULATED |
| **Tổng nếu không có phạt SLA** | | | **95,116.62** | SIMULATED |

(src: `co/cost_of_problem.csv`)

**Lưu ý về phạt SLA:** scenario không nói client phạt Atlas; khoản R$ 10.00/đơn trễ là giả định cấu trúc hợp đồng và chiếm 39% tổng. Nếu không có phạt, chi phí vấn đề là R$ 95,116.62/năm. **Độ nhạy ±50% đơn giá:** R$ 78,143.31 đến R$ 234,429.93 (có phạt) và R$ 47,558.31 đến R$ 142,674.93 (không phạt) (src: `co/cost_sensitivity.csv`).

GMV của đơn trễ quy đổi năm là R$ 1,053,875.34 (src: `co/cost_of_problem.csv`); đây chỉ là bối cảnh, **không** nằm trong tổng chi phí. **Chưa định lượng:** giá trị khách hàng mất sau review thấp, rủi ro mất hợp đồng với client, uy tín thương hiệu.

## Options Considered

Mức tổng quan; chi tiết ở T08. Chi phí là **SIMULATED** (D-014), tỷ lệ thu lợi là **SIMULATED** (D-023).

**Mô hình lợi ích (kịch bản).** Lợi ích = số đơn trễ tránh được (cắt các tháng có tỷ lệ trễ vượt trần xuống đúng trần, dùng khối lượng đơn thật từng tháng) × chi phí mỗi đơn trễ, cộng 50% ticket WISMO của đơn đúng hạn được tránh nhờ visibility (D-021). Ticket WISMO của đơn trễ chỉ tính một lần, ở dòng "đơn trễ" (không tính trùng giữa G-01 và G-04).

| Kịch bản | Trần tháng | Tỷ lệ trễ sau (cửa sổ) | Đơn trễ tránh được/năm | Lợi ích/năm (R$) | WISMO/100 đơn trước → sau |
|---|---|---|---|---|---|
| Conservative | 10% | 6.02% | 1,347 | 38,101.18 | 5.86 → 3.82 (−34.8%) |
| **Base** | **8%** | 5.51% | 1,754 | **47,618.90** | 5.86 → 3.62 (−38.2%) |
| Optimistic | 6% | 4.90% | 2,236 | 58,891.62 | 5.86 → 3.39 (−42.2%) |

(src: `co/benefit_scenario.csv`)

**So sánh phương án ở kịch bản base** (lợi ích đầy đủ R$ 47,618.90/năm nhân với tỷ lệ thu lợi):

| Phương án | Chi phí năm 1 (R$) | Vận hành năm 2-3 (R$/năm) | Thu lợi (low / base / high) | Lợi ích/năm base (R$) | Net 3 năm base (R$) | Đáp ứng G-03 (cờ sớm)? |
|---|---|---|---|---|---|---|
| A. Do nothing | 0 | 0 | 0% | 0.00 | 0.00 | Không |
| B. Cải tiến quy trình (bảng tính, họp giao ban) | 25,000 | 0 | 15% / 25% / 40% | 11,904.73 | 10,714.18 | Không (phản ứng, không có cờ sớm) |
| C. Mua SaaS visibility | 90,000 | 60,000 | 50% / 70% / 90% | 33,333.23 | -110,000.31 | Một phần |
| D. Tự xây Control Tower (MVP gọn) | 120,000 | 20,000 | 80% / 100% / 100% | 47,618.90 | -17,143.30 | Có |

(src: `co/options_comparison.csv`; net 3 năm không chiết khấu = 3 x lợi ích - (chi phí năm 1 + 2 x vận hành))

**Độ nhạy.** Lưới 27 ô (3 kịch bản lợi ích × 3 hệ số đơn giá ×0.5/×1.0/×1.5 × 3 bộ tỷ lệ thu lợi): phương án có net cao nhất là **B ở 13 ô, A ở 9 ô, D ở 5 ô, C không bao giờ** (src: `co/options_winner_count.csv`). Với tỷ lệ thu lợi base, net 3 năm của D là −88,572 (đơn giá ×0.5), **−17,143 (×1.0)**, +54,285 (×1.5) ở kịch bản base; và +16,675 (×1.0) ở kịch bản optimistic (src: `co/options_sensitivity.csv`). Thứ hạng B > D vì vậy phụ thuộc mạnh vào giả định; tỷ lệ thu lợi và đơn giá đều là SIMULATED.

**Cận dưới theo cơ sở 20 tháng.** Quy đổi x12/8 ngầm định 3 tháng đột biến mỗi năm (2 trong 8 tháng), trong khi từ 2017-01 chỉ có 3 tháng đột biến trong 20 tháng (1.8 tháng/năm) và khối lượng 2017 thấp hơn. Với cùng trần 8% nhưng quy đổi x12/20 từ cả 20 tháng, lợi ích chỉ còn **R$ 25,766.38/năm** và net 3 năm của D là **−82,700.86** (src: `co/benefit_scenario.csv` dòng `base_cap_20month_basis`, `co/breakeven.csv`). Đây là cận dưới thận trọng; kết luận "không hòa vốn bằng tiết kiệm trực tiếp" vì vậy càng chắc chắn hơn, và lợi ích phụ thuộc vào việc đột biến có lặp lại với tần suất như 2018 hay không.

**Break-even của D** (src: `co/breakeven.csv`): net 3 năm ≥ 0 khi chi phí năm 1 ≤ **R$ 102,856.70** ở kịch bản base, hoặc khi trần tỷ lệ trễ tháng được cắt xuống ≤ **6.7%** (lợi ích cần ≥ R$ 53,333.33/năm) ở chi phí R$ 120,000.

## Expected Benefits

Kịch bản base (SIMULATED trên khối lượng thật): **R$ 47,618.90/năm** (gồm R$ 41,044.54 từ đơn trễ tránh được và R$ 6,574.36 từ ticket WISMO đơn đúng hạn); giảm 1,754 đơn trễ/năm; WISMO/100 đơn từ 5.86 xuống 3.62 (src: `co/benefit_scenario.csv`). Khoảng giá trị: R$ 38,101.18 đến R$ 58,891.62 theo kịch bản trần 10% đến 6%.

Lợi ích định tính (chưa tính tiền): một nguồn sự thật cho trạng thái vận đơn; phát hiện sớm ngoại lệ; scorecard carrier có dữ liệu để thương lượng SLA; thông báo chủ động cho khách; nền KPI cho quản trị. Giá trị tăng khi khối lượng tăng hoặc khi Atlas phục vụ thêm client (chưa mô hình hóa).

## Recommendation

**Đề xuất: tiếp tục Sprint 1–3 (Discovery và Definition, chủ yếu thời gian BA) và đặt cổng Go/No-Go ở tuần 6; chưa phê duyệt build ở mức R$ 120,000.** Business case, như được tính, **không** đứng vững bằng tiết kiệm trực tiếp: phương án D có net 3 năm −17,143.30 ở kịch bản base.

Điều kiện đi tiếp vào build (khớp D-012):

1. Ước tính chi phí build sau T08/T11 **≤ R$ 102,856.70** (mức hòa vốn 3 năm của D, kịch bản base), tức phải thu hẹp MVP (đẩy scorecard nâng cao và thông báo đa kênh sang release sau); **hoặc**
2. COO (sponsor) chấp nhận rõ ràng lợi ích chiến lược chưa định lượng (giữ hợp đồng client, giảm rủi ro đột biến mùa cao điểm); **hoặc**
3. Xác nhận từ Finance (Marcos Lima, SIMULATED) rằng phạt SLA hoặc đền bù thật lớn hơn giả định D-022/D-010.

Nếu cổng không đạt, **phương án dự phòng là B** (net 3 năm +10,714.18, rủi ro thấp nhất) kết hợp playbook cho tháng cao điểm; B không đáp ứng G-03 nên không thay thế được Control Tower. Phương án C bị loại ở mọi ô độ nhạy của lưới.

**Rủi ro của kết luận:** mọi đơn giá, tỷ lệ thu lợi và chi phí phương án là SIMULATED; lợi ích chỉ xuất hiện khi có tháng đột biến (2018: 2 tháng/8; 2017: 1 tháng/12); mô hình không chiết khấu, quy đổi x12/8 giả định tần suất đột biến như 2018 (cận dưới 20 tháng ở trên cho kết quả tệ hơn) và giả định cắt trần hoàn toàn trong các tháng đột biến. Các bước tiếp theo để giảm bất định: đo baseline WISMO và ngoại lệ trên lớp synthetic (T07), báo giá thật cho C và D (T08), đo precision của cờ SLA (T14/T15).

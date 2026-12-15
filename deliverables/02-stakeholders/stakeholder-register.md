---
id: STK-001
title: Stakeholder Register and Engagement Strategy
version: 1.1
status: Draft
author: Lead BA
date: 2027-01-05
related: [CHARTER-001, DEC-LOG, ELP-001]
---

## Stakeholder Register

Tất cả tên, vai trò và quan điểm là **hư cấu (SIMULATED)** theo `docs/scenario.md`; chỉ dữ liệu Olist là thật. Mức ảnh hưởng và quan tâm: H (cao), M (trung bình), L (thấp). Cột *Key needs* tham chiếu mục tiêu G-01..G-04 trong `deliverables/00-project/project-charter.md`.

| ID | Name (SIMULATED) | Role | Department | Interest | Influence | Attitude | Key needs | Channel / frequency |
|---|---|---|---|---|---|---|---|---|
| SH-01 | Ricardo Alves | COO (Sponsor) | Executive | H | H | Ủng hộ có điều kiện | Cắt các tháng giao trễ đột biến (G-01), kiểm soát chi phí, quyết định go/no-go tuần 6 | Họp steering 2 tuần/lần; báo cáo tóm tắt 1 trang hằng tuần |
| SH-02 | Fernanda Costa | Head of Transportation | Transportation | H | H | Ủng hộ | Hiệu quả theo lane, giảm trễ Northeast (G-02), năng lực xử lý đỉnh | Workshop theo sprint; họp 1:1 hằng tuần |
| SH-03 | Paulo Mendes | Hub Operations Manager (SP hub) | Hub Operations | H | M | Trung lập, lo quá tải | Hàng đợi exception dùng được ngay, tránh cảnh báo thừa (G-03) | Job shadowing; họp đầu ca; demo cuối sprint |
| SH-04 | Juliana Rocha | Carrier Relationship Manager | Carrier Management | H | M | Lo ngại về scorecard | Scorecard công bằng, giữ quan hệ, dữ liệu SLA dùng chung | Phỏng vấn; họp carrier hằng tháng |
| SH-05 | Camila Souza | Customer Service Lead | Customer Service | H | M | Ủng hộ mạnh | Giảm ticket WISMO (G-04), thông báo chủ động, một nơi tra cứu trạng thái | Workshop; kênh chat nhóm CS |
| SH-06 | Marcos Lima | Finance Controller | Finance | M | H | Hoài nghi | Business case dựa trên số đo được, phạt carrier có căn cứ, ngân sách R$ 120,000 (D-012) | Họp tài chính theo mốc; email tóm tắt |
| SH-07 | André Nogueira | IT Lead / Solution Architect | IT | H | H | Thận trọng | Tích hợp nhiều định dạng tracking, bảo mật, LGPD, phạm vi 12 tuần | Họp kỹ thuật hằng tuần; review kiến trúc |
| SH-08 | Beatriz Martins | Seller Success Manager | Seller Success | M | L | Ủng hộ | Cảnh báo seller bàn giao muộn (first-mile) | Phỏng vấn; cập nhật theo sprint |
| SH-09 | Lucas Pereira | Data Analyst | Data and Analytics | M | L | Ủng hộ | Định nghĩa KPI thống nhất (D-006), quyền truy cập dữ liệu | Họp hằng tuần; Slack |
| SH-10 | (đại diện 5 carrier) | Partner carrier ops contacts | Đối tác ngoài | M | M | Trung lập | Giảm yêu cầu báo cáo thủ công, định dạng dữ liệu rõ ràng | Họp qua Juliana Rocha; email |
| SH-12 | (đại diện marketplace client) | Marketplace client (bên đặt hàng và hưởng SLA) | Đối tác ngoài | H | H | Kỳ vọng SLA, leo thang khi trễ | Giảm trễ nặng, báo cáo SLA tin cậy, không bị bất ngờ (nguồn leo thang INT-01 Q1; phạt SLA D-022) | Qua COO; báo cáo SLA hằng tháng |
| SH-13 | (chưa gán tên) | Legal / DPO (LGPD) | Pháp lý | L | M | Chưa tham gia | Căn cứ pháp lý cho thông báo chủ động và chia sẻ dữ liệu khách cho carrier (OQ-06) | Review theo mốc; email |
| SH-11 | (đại diện bởi review Olist) | End customer | Bên ngoài | H | L | Không hài lòng khi trễ | Biết đơn đang ở đâu, thông báo sớm khi chậm | Dữ liệu review (không phỏng vấn trực tiếp) |

Bằng chứng về mức quan tâm của SH-11: điểm review trung bình đơn trễ **2.27** so với **4.29** đơn đúng hạn, và **62.42%** đơn trễ nhận 1–2 sao (src: `deliverables/01-data/profile_outputs/review_by_lateness.csv`).

## Power-Interest Grid

**Quy ước đổi H/M/L sang tọa độ** (cùng thang cho hai trục): H = 0.85, M = 0.55, L = 0.2. Quadrant dùng ngưỡng 0.5: giá trị ≥ 0.5 là "cao". Vì vậy M nằm phía cao của trục và không còn điểm nào nằm trên đường biên.

```mermaid
quadrantChart
    title Power-Interest Grid
    x-axis Low Interest --> High Interest
    y-axis Low Power --> High Power
    quadrant-1 Manage closely
    quadrant-2 Keep satisfied
    quadrant-3 Monitor
    quadrant-4 Keep informed
    COO: [0.85, 0.85]
    HeadTransport: [0.85, 0.85]
    ITLead: [0.85, 0.85]
    Marketplace: [0.85, 0.85]
    Finance: [0.55, 0.85]
    HubOps: [0.85, 0.55]
    CarrierMgr: [0.85, 0.55]
    CSLead: [0.85, 0.55]
    Carriers: [0.55, 0.55]
    LegalDPO: [0.2, 0.55]
    SellerSuccess: [0.55, 0.2]
    DataAnalyst: [0.55, 0.2]
    EndCustomer: [0.85, 0.2]
```

## Engagement Strategy

| Nhóm | Stakeholder | Chiến lược | Hoạt động chính | Rủi ro nếu bỏ qua |
|---|---|---|---|---|
| Manage closely | SH-01, SH-02, SH-07, SH-12 | Tham gia ra quyết định | Steering, review kiến trúc, quyết định cổng go/no-go tuần 6 | Mất tài trợ; thiết kế không khả thi (R-02) |
| Manage closely | SH-03, SH-04, SH-05, SH-10 | Đồng thiết kế quy trình | Job shadowing, workshop exception, UAT sớm; carrier (SH-10) tham gia qua Juliana Rocha (SH-04) | Đội vận hành không chấp nhận quy trình mới (R-06) |
| Manage closely | SH-06 | Minh bạch số liệu | Chia sẻ `cost_outputs` và độ nhạy; xin xác nhận giả định phạt SLA (D-022) | Business case bị bác |
| Keep satisfied | SH-13 | Tham vấn đúng mốc | Review chính sách thông báo khách và chia sẻ dữ liệu theo LGPD trước khi chốt NFR | Vi phạm LGPD; thiết kế phải làm lại |
| Keep informed | SH-08, SH-09, SH-11 | Thông tin định kỳ, lấy phản hồi; SH-11 được đại diện qua dữ liệu review | Cập nhật theo sprint; kiểm chứng định nghĩa KPI; phân tích điểm review theo trễ ở T07 | Rủi ro dữ liệu và định nghĩa (R-01); bỏ sót góc nhìn khách hàng |

Các mâu thuẫn quan điểm giữa các stakeholder được xử lý ở `elicitation-summary.md` (mục Conflicts).

**Ghi chú thêm stakeholder (cycle 1 của review T05):** marketplace client (SH-12) và Legal/DPO (SH-13) được bổ sung vì INT-01 Q1 coi marketplace là nơi leo thang, phạt SLA (D-022) phát sinh từ họ, và OQ-06 cần căn cứ pháp lý LGPD. Cả hai chưa được phỏng vấn trong đợt đầu; xem D-034.

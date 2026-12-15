---
id: UF-001
title: User Flows
version: 1.1
status: Draft
author: Lead BA
date: 2027-02-22
related: [UC-DOC-001, US-DOC-001, SRS-001, UI-001, BRL-DOC-001]
---

# User Flows

> **SIMULATED / giả định:** persona và tham số là hư cấu hoặc giả định (D-044). Mỗi luồng nêu màn hình (SCR-xx, wireframe ở `wireframes/`), có nhánh lỗi, và trỏ tới use case và story. Quy ước Mermaid: `([Start/End])`, `[Task]`, `{Gateway}`.

## Flow 1: Operator xử lý lô AT_RISK và exception

Persona Gabriel (Operator). Use case UC-01, UC-03; US-011, US-014 đến US-019; màn hình SCR-01, SCR-04, SCR-03, SCR-05. Làn: Operator, Hệ thống, Hub Ops Manager (Paulo), Head of Transportation (Fernanda).

```mermaid
flowchart TB
    subgraph SYS["Hệ thống"]
        direction TB
        SY1["Tạo exception, mức ưu tiên và hạn (BRL-005, BRL-006)"]
        SY2["Chặn lần giao thứ 3, MSG-05"]
        SY3["Leo cấp 1 rồi cấp 2, MSG-06"]
        SY4["Ghi sự kiện CARRIER_CHANGED"]
    end
    subgraph OPL["Operator"]
        direction TB
        S([Bắt đầu ca]) --> A["SCR-01: xem tổng quan, banner leo thang"]
        A --> B["SCR-04: danh sách exception xếp theo ưu tiên"]
        B --> C{"Có exception mở?"}
        C -- Không --> C1["SCR-01: danh sách lô AT_RISK"]
        C1 --> C2{"Lô AT_RISK có exception?"}
        C2 -- Không --> C3["SCR-03: đọc dòng thời gian, liên hệ carrier hỏi tiến độ"]
        C3 --> C4{"Có vấn đề thật?"}
        C4 -- Có --> C5["Mở exception thủ công ở SCR-03"] --> D
        C4 -- Không --> C6["Ghi chú theo dõi, xem lại ở lần quét sau"] --> Z([Bàn giao ca])
        C2 -- Có --> D
        C -- Có --> D["Nhận exception đầu danh sách (ASSIGN)"]
        D --> E["SCR-05: đọc dòng thời gian và lịch sử hành động"]
        E --> F{"Loại hành động?"}
        F -- Giao lại --> G{"Số lần thất bại dưới 2?"}
        G -- Có --> H["Liên hệ carrier, đặt lần giao lại"]
        H --> P{"Giao lại thành công?"}
        P -- Có --> Q["RESOLVE (REATTEMPT) rồi CLOSE"]
        P -- Không --> G
        F -- Đổi carrier --> I["Gửi đề xuất reroute kèm carrier đề xuất"]
        F -- Lô LOST --> LO["Xác nhận mất với carrier, mở yêu cầu bồi thường ngoài hệ thống"]
        LO --> LO2["Ghi kết quả LOST, báo CS và Finance"]
        F -- Carrier không phản hồi --> M["Ghi nhận, chờ hạn xử lý"]
        M --> N{"Quá hạn?"}
        N -- Không --> M
    end
    subgraph HOL["Hub Ops Manager"]
        direction TB
        G2{"Quyết định hoàn hàng?"}
        G2 -- Hoàn --> R["DECIDE_RETURN, ghi RETURNED, báo Seller Success"]
        G2 -- Thử lại với phê duyệt --> G3["Duyệt lần giao thứ 3 có lý do"]
    end
    subgraph HTL["Head of Transportation"]
        direction TB
        J{"Duyệt reroute?"}
        J -- Duyệt --> K["APPROVE_REROUTE"]
        J -- Từ chối --> L["REJECT_REROUTE kèm lý do"]
    end
    SY1 --> B
    G -- Không --> SY2 --> G2
    G3 --> H
    R --> B
    I --> J
    K --> SY4 --> Q
    L --> H
    N -- Có --> SY3 --> G2
    LO2 --> B
    Q --> B
```

**Nhánh lỗi:** MSG-05 (lần giao thứ 3 chưa được duyệt), MSG-06 (leo thang tự động), dữ liệu carrier cũ (banner NFR-015), carrier không phản hồi, lô LOST (không có lần giao lại, chuyển sang bồi thường và thông báo CS).

## Flow 2: CS trả lời WISMO

Persona Larissa (CS). Use case UC-02, UC-04; US-001, US-002, US-020, US-021; màn hình SCR-02, SCR-03, SCR-12.

```mermaid
flowchart TB
    S([Khách hỏi đơn ở đâu]) --> A["SCR-02: nhập mã đơn hoặc mã vận đơn"]
    A --> B{"Tìm thấy lô?"}
    B -- Không --> B1["MSG-02: không có lô khớp, kiểm tra mã"]
    B1 --> B2{"Thử mã khác?"}
    B2 -- Có --> A
    B2 -- Không --> B3["Chuyển ticket cho Operator"] --> Z([Kết thúc])
    B -- Có --> C{"Nhiều lô cho một đơn?"}
    C -- Có --> C1["Chọn lô, xem trạng thái xấu nhất của đơn"] --> D
    C -- Không --> D["SCR-03: xem trạng thái, ngày dự kiến, dòng thời gian"]
    D --> E{"Trạng thái SLA?"}
    E -- ON_TRACK --> F["Trả lời khách bằng trạng thái hiện tại"]
    E -- AT_RISK hoặc LATE --> G["Trả lời và đề xuất thông báo chủ động"]
    G --> G1{"AT_RISK quá 24 giờ (BRL-008) và chưa vượt 1 thông báo mỗi mức, 2 mỗi lô (BRL-009)?"}
    G1 -- Không --> G2["Chỉ trả lời khách, không tạo thông báo"]
    G1 -- Có --> H{"Căn cứ pháp lý đã duyệt?"}
    H -- Chưa --> H1["MSG-08: thông báo bị chặn, chỉ ghi nhật ký"]
    H -- Rồi --> H2{"Mức thông báo?"}
    H2 -- "Mức 1 (AT_RISK), giai đoạn thử" --> I["SCR-12: duyệt nội dung mức 1"]
    H2 -- "Mức 2 (LATE)" --> K
    I --> J{"CS duyệt?"}
    J -- Duyệt --> K["Gửi trong khung 08:00 đến 21:00"]
    J -- Từ chối --> L["Ghi lý do từ chối"]
    F --> M["Ghi kết quả vào ticket"]
    G2 --> M
    H1 --> M
    K --> M
    L --> M
    M --> Z
```

**Nhánh lỗi:** không tìm thấy lô (MSG-02), chưa có căn cứ pháp lý (MSG-08), khách không có kênh hợp lệ (MSG-09), dữ liệu có cờ DQ.

## Flow 3: Admin cấu hình quy tắc

Persona System Administrator và Head of Transportation (Fernanda). Use case UC-06; US-032, US-033; màn hình SCR-07, SCR-13.

```mermaid
flowchart TB
    S([Cần đổi tham số]) --> A["SCR-07: chọn quy tắc và tham số"]
    A --> B["Xem giá trị hiện tại, nguồn, lần đổi gần nhất"]
    B --> C["Nhập giá trị mới và lý do"]
    C --> D{"Giá trị trong miền hợp lệ?"}
    D -- Không --> D1["MSG-07: nêu miền hợp lệ"] --> C
    D -- Có --> E{"Mô phỏng 30 ngày?"}
    E -- Có --> E1["Hiển thị số cờ sẽ đổi, chưa áp dụng"] --> F
    E -- Không --> F{"Ảnh hưởng ngưỡng cờ hoặc hạn xử lý?"}
    F -- Không --> H["Áp dụng từ thời điểm hiệu lực"]
    F -- Có --> G["Gửi phê duyệt cho Head of Transportation"]
    G --> I{"Phê duyệt?"}
    I -- Có --> H
    I -- Không --> J["Giữ nguyên, ghi lý do từ chối, MSG-10"]
    H --> K["SCR-13: ghi nhật ký giá trị trước và sau"]
    J --> K
    K --> Z([Kết thúc])
```

**Nhánh lỗi:** giá trị ngoài miền (MSG-07), phê duyệt bị từ chối (MSG-10), thiếu lý do (MSG-11).

## Flow 4: Seller Success xử lý danh sách bàn giao muộn

Persona Beatriz (Seller Success). Use case UC-08; US-006; màn hình SCR-09.

```mermaid
flowchart TB
    S([Đầu ngày làm việc]) --> A["SCR-09: mở danh sách seller bàn giao muộn"]
    A --> B{"Có đơn quá hạn?"}
    B -- Không --> Z([Kết thúc])
    B -- Có --> C["Chọn seller theo mức trễ giảm dần"]
    C --> D["Liên hệ seller"]
    D --> E{"Liên lạc được?"}
    E -- Có --> F["Ghi kết quả: đã hẹn hoặc đã bàn giao"]
    E -- Không --> G["Ghi không liên lạc được, báo Vận tải"]
    F --> H{"Còn seller trong danh sách?"}
    G --> H
    H -- Có --> C
    H -- Không --> Z
    D --> I["Sự kiện pickup đến từ carrier"]
    I --> J["Hệ thống gỡ cờ trong 15 phút, đơn rời danh sách"]
    J --> H
```

**Nhánh lỗi:** đơn thiếu hạn bàn giao không được gắn cờ (MSG-12), seller không liên lạc được.

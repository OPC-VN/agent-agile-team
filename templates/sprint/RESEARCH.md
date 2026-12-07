---
id: SPR-01-research
doc: research
locale: vi
title: Sprint goal title
sprint: SPR-01
request: RQ-001
created: 2026-01-15
updated: 2026-01-15
---

# Tên mục tiêu sprint — Nghiên cứu (RESEARCH)

<!-- Bước 1b (method/process.md mục 2b): một tệp ở gốc thư mục sprint, viết sau khi mở sprint và trước khi viết SPEC;
     bắt buộc từ cỡ vừa. `init` không chép mẫu này: người mở sprint tự chép vào gốc thư mục sprint, SPEC trỏ tới qua
     `links.research`. Việc rất nhỏ / nhỏ không lập tệp này: nguồn đã đọc ghi ngắn trong TASK.md / SPRINT.md.
     Đã có `RESEARCH*.md` (kể cả hồ sơ cũ `evidence/RESEARCH-<chủ-đề>.md`): dùng làm nguồn, gộp phần dùng vào đây, không
     lập tệp nghiên cứu theo chủ đề mới, không xoá tệp cũ.
     Researcher (Tier 1) tìm, đọc, trích ≤2 dòng kèm nguồn. Analyst (Tier 3) gắn trạng thái cho từng nhận định và viết
     kết luận. Ba trạng thái: quan sát (đã đọc hay đã chạy, có nguồn) · suy ra (rút từ quan sát, nêu căn cứ) · chưa biết
     (chưa kiểm được). Đánh số nhận định bằng số trơn 1, 2, 3…, không đặt tiền tố mã. -->

> **Kết luận:** <!-- hai đến bốn câu, viết sau cùng: đầu bài cần gì, điều chắc, điều còn đoán. -->

## Kết luận

<!-- Ý chính rút từ bảng Nhận định; mỗi ý trỏ số nhận định. -->

## Câu hỏi nghiên cứu

1. …
2. …

## Nguồn

<!-- Mỗi nguồn một dòng: đường `file:dòng` hoặc URL + ngày đọc + nhãn chính thức / cộng đồng; ai đọc (Researcher, hoặc
     Analyst tự đọc kèm lý do khi nguồn gọn trong repo và sổ). -->

| Số | Nguồn | Ai đọc · ngày | Ghi chú |
|---|---|---|---|
| 1 | `path/to/file.md:10-20` | Researcher · 2026-01-15 | chính thức |

## Nhận định

| Số | Trạng thái | Nhận định | Nguồn |
|---|---|---|---|
| 1 | quan sát | … | nguồn 1 |
| 2 | suy ra | … (căn cứ: nhận định 1) | nguồn 1 |
| 3 | chưa biết | … | — |

## Thảo luận

<!-- Analyst ↔ Architect: mặc định một lượt; lượt hai chỉ khi còn bất đồng mức Chặn; không quá hai lượt.
     Ghi: lượt, ý mỗi bên, điều đã chốt, điều còn mở. -->

- **Lượt 1:** …

## Chuyển sang SPEC

<!-- quan sát → Bối cảnh hoặc FR · suy ra → ASSUMPTION · chưa biết → CQ hoặc ASSUMPTION. Không FR / SC nào dựa trên
     nhận định chưa biết mà thiếu một trong hai. -->

| Nhận định | Vào SPEC ở đâu |
|---|---|
| 1 | Bối cảnh |
| 2 | ASSUMPTION |
| 3 | CQ |

## Đã đọc, không xác minh được

- …

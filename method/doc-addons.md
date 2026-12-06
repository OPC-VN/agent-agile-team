---
title: Document add-ons by signal and size
type: method
status: active
updated: 2026-12-06
---

# Phần kèm của hồ sơ

File này trả lời “việc này cần thêm tài liệu gì”; đọc khi lập SPEC hoặc PLAN, không nạp mỗi phiên.

## 1. Sáu dấu hiệu

| Tên máy đọc | Thấy gì | Phần kèm bắt buộc |
|---|---|---|
| `external-source` | dùng hoặc nâng thứ không thuộc dự án (thư viện, repo, chương trình chạy) | `ANALYSIS.md` và kết quả quét an toàn |
| `measured-metric` | tiêu chí thành công có con số đo trên máy | môi trường đo, bằng chứng phép đo chạy đúng mã, đối chứng khi cần (`evidence/CLAIMS.md`) |
| `other-executor` | người làm là phiên khác hoặc agent hãng khác | ô “Môi trường thực thi” trong PLAN và `HANDOFF.md` |
| `live-consumer` | có tiến trình, lịch hay phiên đang nạp thẳng thứ sắp sửa | danh sách bên đang dùng và mục “Sau Cổng 2” có điểm lùi |
| `dirty-tree` | thư mục có việc dở chưa commit trùng file sắp sửa | một câu hỏi chốt (`CQ`) về cách xử lý |
| `delegated-research` | số liệu hay kết luận lấy từ agent tra cứu khác | ghi kèm nguồn, thêm dòng “đính chính” khi số sai |

## 2. Co phần kèm theo cỡ

Định nghĩa các cỡ ở mục 1 của [sizing.md](sizing.md#1-làm-thẳng-và-bốn-cỡ).

| Cỡ | Phần kèm viết thế nào |
|---|---|
| Làm thẳng và rất nhỏ | một câu mỗi dấu hiệu |
| Nhỏ | 1–3 dòng |
| Vừa | một mục trong SPEC hoặc PLAN, quá 30 dòng thì đưa vào `evidence/` |
| Lớn | file trong `evidence/` và bản ghi quyết định kiến trúc (ADR) |

## 3. Ba luật áp dụng

1. Dấu hiệu không bao giờ nâng cỡ việc, chỉ `risk_tags` nâng cỡ ([sizing.md](sizing.md)).
2. `dirty-tree` chỉ sinh **một** `CQ`, và chỉ khi việc dở trùng file sẽ sửa.
3. Bậc làm thẳng và rất nhỏ chỉ dùng một câu cho mỗi dấu hiệu, chẳng hạn “Tiến trình Y đang dùng file này, sửa sau khi dừng Y.”

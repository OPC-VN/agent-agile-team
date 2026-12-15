---
id: SPR-900-spec
doc: spec
title: Kiểm phán quyết Tier 4
sprint: SPR-900
request: null
feature: null
status: draft
size: large
risk: high
created: 2026-12-15
updated: 2026-12-15
risk_tags: [auth]
roles:
  analyst: [T1, fixture-analyst]
links:
  plan: PLAN.md
  progress: PROGRESS.md
  report: REPORT.md
gate_1: pending
gate_1_at: null
gate_1_quote: null
---

# Yêu cầu mẫu

> **Kết luận:** Bộ hồ sơ mẫu dùng để đối chiếu phán quyết khi đổi quyền.

## Tóm tắt cho người không chuyên

Người kiểm mở hồ sơ để xem quyết định đã được ghi vào sổ hay chưa. Công cụ đối chiếu tên người ký và văn bản phán quyết.

## Bối cảnh

Thay đổi quyền cần phán quyết có bằng chứng trong sổ duyệt.

## Câu chuyện người dùng

SPEC có 1 **user story** (US).

| Mã | Câu chuyện | Ưu tiên |
|---|---|---|
| US1 (đối chiếu phán quyết) | Người kiểm cần thấy phán quyết khớp với sổ duyệt. | Bắt buộc |

## Yêu cầu chức năng

### FR1 — Đối chiếu phán quyết (→ US1)

Kiểm bằng chứng phê duyệt cho một sprint mẫu.

## Tiêu chí thành công

SPEC có 1 **success criterion** (SC).

| Mã | Tiêu chí | Cách đo |
|---|---|---|
| SC1 (hồ sơ hợp lệ) | Hồ sơ và sổ khớp nhau. | Chạy `check.py` trên hồ sơ, kết quả 0 phát hiện. |

## Ngoài phạm vi

Áp dụng thay đổi quyền trên hệ thống thật.

## Câu hỏi cần làm rõ

Không có.

## Truy vết

| Câu chuyện | Yêu cầu | Tiêu chí |
|---|---|---|
| US1 (đối chiếu phán quyết) | FR1 (đối chiếu phán quyết) | SC1 (hồ sơ hợp lệ) |

## Checklist soát SPEC

- [x] Phạm vi và tiêu chí thành công đã có.

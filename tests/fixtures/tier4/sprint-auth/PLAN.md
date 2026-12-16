---
id: SPR-900-plan
doc: plan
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
  architect: [T1, fixture-architect]
links:
  spec: SPEC.md
  progress: PROGRESS.md
  report: REPORT.md
gate_1: pending
gate_1_at: null
gate_1_quote: null
---

# Kế hoạch mẫu

> **Kết luận:** Kiểm một thay đổi quyền trong bộ hồ sơ mẫu.

## Tóm tắt cho người không chuyên

Hồ sơ ghi hai phán quyết và sổ lưu bằng chứng tương ứng. Kiểm tra hai nguồn giúp phát hiện hồ sơ thiếu hoặc lệch.

## Mục tiêu

- **Mục tiêu sprint:** Đối chiếu phán quyết của hồ sơ mẫu.
- **Kết quả mong muốn / xong khi:** SC1 (hồ sơ hợp lệ) đạt.
- **Rủi ro cần chú ý:** Hồ sơ sửa sau khi ký có thể lệch sổ.

## Kiến trúc

Hồ sơ nằm cạnh thư mục bằng chứng và được đối chiếu với sổ duyệt.

## Ràng buộc chung

Dùng dữ liệu giả trong kho tạm.

## Trọng tâm review

Đường dẫn bằng chứng, mã băm và người ký.

## Việc

### TK1 — Đối chiếu hồ sơ (→ FR1, SC1)

Kiểm một thay đổi quyền trong bộ hồ sơ mẫu.

## Rủi ro

Phán quyết bị sửa sau khi ghi sổ.

## Quyết định cần người

Không có.

## Ước lượng

Một lượt kiểm.

## Cách kiểm

Đối chiếu bộ hồ sơ với bằng chứng trong sổ.

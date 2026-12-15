---
id: TIER4-APPROVALS
title: Tier 4 approval ledger (core S8)
status: active
updated: 2026-12-15
---

# Sổ Duyệt Tier 4 (core S8)

> Sổ của luật S8 (`system/governance/core.md`, chi tiết `system/governance/references/tier4-approval.md`). Thuộc Vùng khoá: chỉ chủ máy gật việc sửa file này; các dòng duyệt chỉ thêm, không sửa, không xoá. Câu cấp, thu hồi chỉ chép từ lời chủ máy tự gõ trong chat.

## Lời cấp

- **Ngày:** 15/12/2026 (chủ máy tự gõ ở phiên điều phối của SPR-205; giờ và mã phiên: phiên điều phối SPR-205 — SPRINT.md không ghi giờ).
- **Nguyên văn:**

> Cấp Duyệt Tier 4: Fable (claude-fable-5-2) duyệt thay tôi năm việc theo S8: (1) ký, gia hạn, thu hồi Khung và cử Mandate; (2) cổng sprint nhãn auth và việc đổi xác thực, quyền trong PLAN của sprint đó; (3) sửa file luật ngoài Vùng khoá; (4) đọc secret; (5) xoá không hoàn tác không đệ quy; việc (1) và (2) chỉ có hiệu lực sau khi SPR-206 xong và tôi gật bản sửa đó; theo S8 bản tôi gật ngày 15/12/2026; hạn 30 ngày.

- **Model của lời cấp:** `claude-fable-5-2`.
- **Hạn:** 30 ngày kể từ 15/12/2026 (câu cấp ghi «hạn 30 ngày»).
- **Hiệu lực:** việc (3), (4), (5) từ lúc vào sổ; việc (1), (2) sau SPR-206 và lời gật của chủ máy.

## Bảng duyệt

Chỉ thêm dòng. Mỗi dòng do chính Người duyệt Tier 4 ghi (E2 mục 3.4).

| Giờ | Việc | Việc S8 (1–5) | Phán quyết | File phán quyết | Băm phán quyết | Băm thứ được duyệt | Băm rà bảo mật | Đường + băm bản sao lưu | Tên secret + cờ «cần xoay vòng» | Mã phiên | Model thật |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-20T10:00:01+07:00 | Cổng 1 | 2 | Đạt | D:\work\repo\docs\plans\s\evidence\GATE-1-VERDICT.md | aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa | bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb | — | — | — | claude-fable-5-2 |
| 2026-12-20T10:00:01+07:00 | Cổng 1 | 2 | Đạt | D:\work\repo\docs\plans\s\evidence\GATE-1-VERDICT.md | aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa | bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb | — | — | — | fixture-session | claude-fable-5-2 |

## Câu cấp mới / xác nhận lại / thu hồi / tạm ngừng

Chỉ thêm, năm loại dòng (câu cấp mới · lời xác nhận lại sau tạm ngừng · lời thu hồi · dòng hiệu lực — chép nguyên văn kèm ngày giờ và mã phiên · dòng tạm ngừng kèm lý do, bằng chứng). Mỗi dòng là một dòng danh sách kết thúc bằng dấu máy: `<!-- tier4:grant id=G<n> model=<model> granted=<ISO> expires=<ISO> items=<danh sách> -->` · `<!-- tier4:resume at=<ISO> -->` · `<!-- tier4:revoke grant=G<n> at=<ISO> -->` · `<!-- tier4:effective items=<danh sách> at=<ISO> -->` · `<!-- tier4:suspend at=<ISO> -->`.

- 2026-12-15 — dấu máy cho lời cấp ở mục «Lời cấp» (không phải câu cấp mới; giờ cấp không ghi nên lấy đầu ngày, hạn tính sớm nhất; việc (1) chưa mở — theo `core.md` mục `S8`, dù dòng «Hiệu lực» của khối đó nêu). <!-- tier4:grant id=G1 model=claude-fable-5-2 granted=2026-12-15T00:00:00+07:00 expires=2027-01-14T00:00:00+07:00 items=1,2,3,4,5 -->

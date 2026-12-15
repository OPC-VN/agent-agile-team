# Agile — phần của closing-sprint

> Phần luật agile của skill này, dời từ `SKILL.md` (SPR-16 TK1); công tắc người dùng tự bật (SPR-32); chỉ đường dẫn tương đối tới `method/` đổi theo vị trí file. Đọc khi đóng sprint.

## Cờ đỏ về agile (từ mục 7)

| Ý nghĩ | Thực tế |
|---|---|
| "Agile bật, nhánh sạch, gộp `main` luôn" | vào `main` chỉ qua PR sau Cổng 2 **Đạt**, kèm tag `backup/main-<ngày-giờ>` trước khi gộp (`method/git-conventions.md`); không commit thẳng `main` |
| "Cổng 2 Đạt có điều kiện, vẫn gộp" | Đạt có điều kiện không mở gộp `main`: một vòng sửa nữa, Gate Delegate phiên mới ký lại; còn Chặn/Phải sửa sau vòng đó → dừng và bàn giao |
| "Bản phát hành có guard tốt hơn, cập nhật bản cài luôn cho đồng bộ" | cài bản dựng và cập nhật bản cài là đổi cấu hình máy: làm ở bước riêng, báo rõ lệnh trước khi chạy, ghi lệnh hoàn tác (cài lại bản trước); không sửa tay bản chép |
| "Đạt có điều kiện nhưng CI xanh, bản tin ghi đã gộp `main` cũng được" | Đạt có điều kiện không gộp `main`; bản tin ghi đã gộp là lỗi, `check` báo Phải sửa |

## Mục 8 — Khi agile đang BẬT (người dùng đã gõ `/agent-agile-team:agile`)

Chi tiết: [method/agile.md](../../../method/agile.md) mục 2, 5, 8. Cổng 2 do Gate Delegate phiên mới ký (phiên điều phối và Analyst không ký); riêng sprint `risk_tags` `secret`/`auth` cổng về người. Ngoại lệ duy nhất: sprint chỉ mang `auth` khi có Duyệt Tier 4 còn hiệu lực (OpcOS core `S8`); sprint mang `secret` vẫn về người.

- **Bản tin agile** — REPORT mục "Bản tin agile" (`SPRINT.md` dùng cùng tiêu đề), người dùng đọc sau, không chặn việc: dòng đầu cảnh báo nếu `main` chưa có ruleset · một câu kết luận (là dòng đầu khi không có cảnh báo) · một dòng mỗi cổng (cổng · kết luận · người ký · đường tới `evidence/gate-N-verdict.md`) · hàng chờ người (mục "Việc cần người"; việc nào là câu hỏi cần người quyết thì theo bốn phần của `method/communication.md` mục 3) · nhánh chờ gộp · số phiên đã dùng / trần · mọi lần dừng và lý do.
- **Nhật ký quyết định** — REPORT (và `SPRINT.md`) có mục này: mỗi quyết định của Gate Delegate hay điều phối một dòng — quyết gì · ai ký (nhãn · vai · tier · model) · bằng chứng · lệnh hoàn tác.
- **Nhánh sprint, menu:** Gate Delegate ghi lựa chọn (gộp local / push + PR / giữ nguyên) và số version ở `gate-2-verdict.md`; điều phối thi hành. Cổng 2 **Đạt**: sau khi CI của đúng commit xanh, push nhánh sprint, mở PR bằng `gh pr create`, tạo tag `backup/main-<ngày-giờ>`, rồi gộp PR; không đẩy ép, không commit thẳng `main`. Cổng 2 **Đạt có điều kiện**: không gộp `main`, nhánh vào hàng chờ người của bản tin.
- Hết hạn hay hết sprint: khối `delegation` hết hiệu lực theo `expires`; công tắc agile không tự tắt, người dùng gõ `/agent-agile-team:agile stop` khi muốn.

### Tin cuối sprint (báo cuối)

Một tin gom, gửi khi đóng sprint: Cổng 2 + bản tin + nhật ký quyết định + đề xuất sprint kế. Không tách thành nhiều tin lẻ. Mẫu:

```
Cổng 2 — sprint <SPR-> (<mục tiêu>): <Đạt / Đạt có điều kiện / Không đạt>.
Cảnh báo: <`main` chưa có ruleset — khuyến nghị mạnh, chủ repo đặt một lần> hoặc "không"
Khuyến nghị (T1, vai <vai>): <một câu, thì đã xong: đã chọn gì, đã loại gì, sai thì tốn gì>
Bản tin agile:
- Số lượt Đức phải trả lời: <số> (không tính hộp xác nhận của rào máy)
- Cổng duyệt thay: <cổng · kết luận · người ký · evidence/gate-N-verdict.md>, mỗi cổng một dòng
- Đã đẩy: <nhánh · remote · sha> hoặc "không" · PR: <số, trạng thái> hoặc "không"
- Commit gộp: <sha, nhánh đích> hoặc "không" · Tag · bản phát hành: <tên, đường> hoặc "không"
- Thư mục chính (khi làm ở worktree, SKILL.md mục 4.2): <đường: sha cũ → sha mới> hoặc <chưa cập nhật — lý do; lệnh>
- Hoàn tác từng bước: <mỗi việc một dòng riêng, kể cả từng lần đẩy nhánh (không gộp vào dòng của PR hay commit gộp): đẩy, gộp, tag, phát hành — mỗi việc một lệnh hoàn tác>
- Hàng chờ người · nhánh chờ gộp · phiên đã dùng / trần · mọi lần dừng và lý do
Nhật ký quyết định: <mỗi dòng: quyết gì · ai ký (nhãn · vai · tier · model) · bằng chứng · lệnh hoàn tác>
Đề xuất sprint kế: <một câu>
```

- **Viết theo việc đã xong:** tin gửi khi sprint đã đóng, nên dòng "Khuyến nghị" và mọi dòng khác viết ở thì đã xong ("đã chọn", "đã loại"), không viết như việc còn chờ, trừ hàng chờ người.
- **Chỉ dữ kiện có trong hồ sơ:** không thêm model, tên, số, phương án bị loại hay lý do không có trong hồ sơ sprint; trường không có dữ kiện thì ghi "chưa ghi" hoặc "không".
- **Dòng đếm lượt** có mặt ở mọi REPORT; `check` báo Nên sửa khi REPORT sprint mới thiếu. Đạt có điều kiện thì bản tin không ghi đã gộp `main`; `check` báo Phải sửa nếu có.
- **Bản cài:** bản phát hành chạm hook hay guard (`hooks/hooks.json`, `scripts/agile-hook.sh`, `scripts/agile_guard.py`, `scripts/_agile_rules.py`) thì cập nhật bản cài là đổi cấu hình máy: làm ở **bước riêng**, nêu rõ lệnh cài, lệnh kiểm (xem phiên bản đang cài) và lệnh hoàn tác (cài lại bản trước) **trước khi chạy**, rồi mới chạy; không sửa tay bản chép, không trỏ lại thư mục cài. Lý do: hook hỏng thì mọi phiên trên máy hỏng theo. Bản phát hành không chạm hook hay guard thì cập nhật bản cài chỉ qua công cụ cập nhật chính thức của máy đó; ghi vào bản tin.

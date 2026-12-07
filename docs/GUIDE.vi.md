# Hướng dẫn dùng — sprint đầu tiên

> **Kết luận:** trong Claude Code, gõ `/agent-agile-team:agile` để bật chế độ auto. Gate Delegate ký hai cổng
> trong phạm vi bạn cấp (trừ khi sprint chạm tệp sàn cứng, tệp rào hoặc rủi ro `secret`/`auth`: cổng về bạn), bạn đọc báo cáo cuối và mục «Việc cần người». Muốn tự ký, gõ `/agent-agile-team:agile manual`
> rồi trả lời "duyệt" ở Cổng 1 và "Đạt / Đạt có điều kiện / Không đạt" ở Cổng 2. Agent thực thi, ghi sổ và nhờ
> **agent khác** kiểm. Việc 1–2 thao tác rõ, hay bạn nói "không cần sprint", thì agent **làm thẳng**, không hồ sơ.
> File này dẫn bạn đi một sprint thật từ đầu tới cuối.

Chưa cài: xem [`INSTALL.md`](INSTALL.md). Vai ba tài liệu: `README.md` ở gốc là cửa vào (giới thiệu và cài), file này đi một sprint đầu tiên từng bước, `OVERVIEW.md` là toàn cảnh và tra cứu. Luật đầy đủ: [`method/process.md`](../method/process.md). Muốn nhìn
toàn cảnh trước khi đi sprint — bộ này làm gì, có gì, cấu trúc ra sao: [`docs/OVERVIEW.md`](OVERVIEW.md),
hoặc bản trang web <https://github.com/OPC-VN/agent-agile-team>.

## 1. Ba khái niệm cần biết

- **Sprint** = một mục tiêu (một tính năng, một lần sửa lỗi, một đợt chỉnh), dài ngắn tùy việc, không đo theo
  tuần. Mỗi sprint có một thư mục với bốn tài liệu: SPEC (làm gì), PLAN (làm thế nào), PROGRESS (đang tới
  đâu), REPORT (kết quả). Việc **rất nhỏ** chỉ cần một file `TASK.md` hai phần (Kế hoạch, Kết quả); việc **nhỏ** một
  `SPRINT.md` đủ bốn phần; từ cỡ vừa mới dùng bốn tài liệu.
- **Sổ gốc** — ba file sống lâu của dự án: REQUESTS (mọi yêu cầu theo thời gian, mã `RQ-001`…), SPRINTS
  (mọi sprint, mã `SPR-01`…), SPECS (mọi tính năng đang chạy, mã `FS-001`…). Đầu mỗi sổ có khối "Đang mở" để
  agent tra nhanh.
- **Vai và tier** — agent nhận vai (Analyst điều phối, Architect, Implementer, QA, Researcher tìm đọc không kết luận,
  Business Reviewer, Tech Reviewer, Gate Delegate, Advisor — chín vai thuộc ba nhóm thực thi, kiểm định và tư vấn). Vai quyết định tier dùng để chọn model. Xem [bảng tier theo vai](../tiers/README.md#1-quy-đổi-tier-theo-vai).
  Người kiểm định độc lập với người làm.

## 2. Dựng khung cho dự án (một lần)

Trong thư mục dự án của bạn (không phải thư mục repo này), nhờ agent chạy — hoặc tự chạy:

```bash
python3 ~/agent-agile-team/scripts/init.py .            # macOS: chạy thử — in sẽ tạo gì, không ghi
python3 ~/agent-agile-team/scripts/init.py . --apply    # tạo .agile.json + REQUESTS, SPRINTS, SPECS
```

```powershell
python "$HOME\agent-agile-team\scripts\init.py" .            # Windows PowerShell: chạy thử
python "$HOME\agent-agile-team\scripts\init.py" . --apply
```

`init` không bao giờ ghi đè file có sẵn; chạy lại không đổi gì. Đường dẫn mặc định (`docs/plans/`,
`docs/specs/`) đổi được trong `.agile.json`. Muốn xem trước một dự án đã dùng thật:
[`samples/order-desk/`](../samples/README.md).

## 3. Sáu bước — bạn làm gì, agent làm gì

| Bước | Bạn | Agent |
|---|---|---|
| 1. Tiếp nhận | Nói yêu cầu bằng lời thường. Bạn có thể điều chỉnh mục tiêu, bậc việc hoặc quyết định mở sprint trong **một tin** của agent | Gửi **một tin gom** với mục tiêu, câu hỏi, bậc khuyến nghị và có mở sprint không. Agent tiếp tục theo khuyến nghị nếu bạn không điều chỉnh, ghi yêu cầu vào REQUESTS khi mở sprint. Việc **làm thẳng** (1–2 thao tác rõ, hoặc bạn nói "không cần sprint") thì làm ngay, không mở hồ sơ, vẫn kiểm và báo trong lời trả lời |
| 2. SPEC rồi PLAN | **Cổng 1** ở chế độ manual: đọc bản tóm tắt và trả lời "duyệt" hoặc "điều chỉnh: …". Ở auto, Gate Delegate ký trong phạm vi bạn cấp | Mở sprint bằng `init --sprint`, viết SPEC + PLAN; từ cỡ vừa nhờ reviewer soát PLAN trước khi trình. Chưa duyệt thì **không viết code** |
| 3. Thực thi | Không cần làm gì | Làm từng việc theo PLAN, cập nhật PROGRESS kèm bằng chứng; chỗ PLAN chưa nói thì tự quyết và ghi một dòng `Phán quyết:` |
| 4. Kiểm định | Ở chế độ manual, quyết làm tiếp hay dừng nếu sau ba vòng kiểm định vẫn còn phát hiện mức Chặn hoặc Phải sửa | Agent độc lập kiểm. Còn phát hiện mức Chặn hoặc Phải sửa thì quay lại bước 3. Nếu sau ba vòng vẫn còn, ở chế độ auto, Gate Delegate quyết trong phạm vi bạn cấp |
| 5. REPORT | **Cổng 2** ở chế độ manual: ký Đạt / Đạt có điều kiện / Không đạt. Ở auto, Gate Delegate ký trong phạm vi bạn cấp và bạn đọc báo cáo cuối | Viết REPORT (kết luận trước, cách dùng, cách hoàn tác, việc để lại), nợ còn lại thành dòng `RQ-` mới |
| 6. Bài học | Quyết có nâng bài học thành luật hay không | Ghi bài học vào nơi môi trường quy định; bài quan trọng chỉ **đề xuất** nâng |

Ở mỗi cổng, bạn có thể xin vai kiểm định (Tier 3–4) **khuyến nghị** về lựa chọn, lý do và chi phí nếu sai.
Ở auto, Gate Delegate **duyệt thay** theo lời cấp thường trực ghi trong khối `delegation` của PLAN, bạn không cần nói lại; muốn giới hạn phạm vi hoặc hạn, nói rõ khi giao việc. Nói "Thu hồi duyệt thay SPR-NN." để dừng ngay. [Duyệt thay](../method/process.md#duyệt-thay-mặc-định)

Trong Claude Code, gõ `/agent-agile-team:agile` hoặc `/agent-agile-team:agile manual`, rồi giao việc bằng lời thường. Ví dụ, *"Thêm chức năng tra cứu đơn theo mã cho dự án này."*

Khi chạy sprint hiện nay, dùng sáu bước ở trên. Quy trình bảy bước (lộ trình) dự kiến thêm bước Nghiên cứu trước SPEC và PLAN, còn Autopilot (lộ trình) thêm các mức uỷ quyền ký cổng.
Xem các lệnh dùng được và quy trình dự kiến trong [tài liệu quy trình](PROCESS.vi.md).

## 4. Khi nào agent dừng và ai quyết

Agent ghi vướng mắc khi gặp (a) **hành động không hoàn tác được**, (b) **bảo mật hoặc secret**, (c) tác động **ra ngoài
phạm vi** đã giao, hoặc (d) **PLAN hỏng vì giả định sai**. Ở auto, agent dừng bước liên quan khi gặp (a), (b) hoặc một trong
[bảy mục luôn chặn](PROCESS.vi.md#always-blocked), rồi đưa vào mục «Việc cần người» của báo cáo cuối. Với (c), agent dừng
bước liên quan. Gate Delegate quyết trong phạm vi lời cấp hoặc ghi việc cần quyết vào báo cáo cuối. PLAN hỏng (d) thì dừng sprint. Ở manual,
bạn quyết tại các điểm dừng và ký hai cổng. Nếu model của một tier cạn hạn mức, agent dừng phần việc đó và ghi vướng mắc vào báo cáo cuối.

## 5. Ba công cụ giữ sổ sách

```bash
python3 ~/agent-agile-team/scripts/check.py docs/plans      # macOS: kiểm tài liệu — đủ phần, mã đúng chuẩn, không tự chấm
python3 ~/agent-agile-team/scripts/index.py .               # sinh lại khối "Đang mở" ở đầu ba sổ gốc
python3 ~/agent-agile-team/scripts/check.py --self --root ~/agent-agile-team   # kiểm chính repo phương pháp
```

```powershell
python "$HOME\agent-agile-team\scripts\check.py" docs\plans      # Windows PowerShell
python "$HOME\agent-agile-team\scripts\index.py" .
python "$HOME\agent-agile-team\scripts\check.py" --self --root "$HOME\agent-agile-team"
```

`check` thoát 0 = Đạt, 1 = Không đạt (in từng phát hiện kèm file và dòng), 2 = lỗi đầu vào. Agent chạy chúng
trước mỗi cổng; bạn chỉ cần đọc dòng cuối. Windows PowerShell 5.1 không hiểu `~` trong lệnh `python`/`git` — dùng
`"$HOME\…"` như khối trên. Gặp cảnh báo hay mất dấu tiếng
Việt: [`docs/troubleshooting.md`](troubleshooting.md).

## 6. Đọc tài liệu sprint thế nào cho nhanh

- **Câu đầu** của mọi tài liệu và mọi lời trình là kết luận — đọc câu đầu là đủ để quyết phần lớn trường hợp.
- Mã luôn đi kèm tên ngắn, ví dụ "`FR3` (tra theo mã đơn)"; gặp mã lạ thì hỏi "`FR3` là gì?".
- Muốn biết "tính năng X đang ở đâu, sprint nào đang mở": hỏi agent — nó tra khối "Đang mở" của ba sổ gốc,
  không phải mở từng sprint cũ.
- Gặp tên skill cũ trong hồ sơ lịch sử: [`docs/MIGRATION.md`](MIGRATION.md).

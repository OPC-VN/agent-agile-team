---
title: Process — six steps, two gates signed by an independent Gate Delegate
type: method
status: active
updated: 2026-12-08
---

# Quy trình: sáu bước, hai cổng

> **Kết luận:** mọi sprint đi đúng sáu bước; agent gửi **một tin mở agile** (mục tiêu, bậc việc, có mở
> sprint không — mục 2) rồi đi qua **hai cổng** (Cổng 1 duyệt SPEC + PLAN, Cổng 2 nghiệm thu) do **Gate Delegate**
> ký mặc định. Người dùng đọc báo cuối; việc về người chỉ khi chạm **bốn điều kiện dừng** mà Gate Delegate không
> quyết được. Mọi điểm còn lại agent tự quyết, ghi phán quyết vào PROGRESS và đi tiếp. Sprint = một mục tiêu, không đo theo thời gian. Việc **làm thẳng** ([sizing.md](sizing.md) mục 1)
> không mở sprint và không đi sáu bước. Từ cỡ vừa, giữa tiếp nhận và SPEC có **Bước 1b — Nghiên cứu**: gom nguồn và
> nhận định vào một `RESEARCH.md` (mục 2b).

Thuật ngữ: **sprint** — một lượt làm việc phục vụ đúng một mục tiêu · **cổng** — điểm dừng chờ người ký
quyết (mặc định Gate Delegate) · **vòng** — một lần quay từ kiểm định về thực thi · **điều phối** — vai Analyst khi nó
dẫn sprint · **frontmatter** — khối khoá–giá trị ở đầu file tài liệu, máy đọc được · **subagent** —
agent con được agent chính giao một việc kèm brief riêng · **worktree** — bản chép riêng của repo để
làm một việc mà không đụng bản chính. Mã mục (`TK`, `RF`, `BR`…) theo
[skills/id-convention](../skills/id-convention/SKILL.md); thang mức theo [severity.md](severity.md);
cỡ việc theo [sizing.md](sizing.md). Gặp tên skill cũ trong hồ sơ lịch sử: `docs/MIGRATION.md`.

## 1. Sơ đồ

| Bước | Tên | Ai làm | Tài liệu ra | Cổng |
|---|---|---|---|---|
| 1 | Tiếp nhận | Analyst (Tier 3) | **một** tin trao đổi gom với người dùng; sau xác nhận: dòng `RQ-` trong REQUESTS (hoặc làm thẳng, không hồ sơ) | Không phải cổng — tin mở agile nêu mục tiêu, bậc từng việc, có mở sprint không; không chờ trả lời, bỏ khi đã rõ (mục 2) |
| 1b | Nghiên cứu và làm rõ (từ cỡ vừa) | Researcher (Tier 1), Analyst (Tier 3), Architect | `RESEARCH.md` ở gốc thư mục sprint | không — sau khi mở sprint, trước khi viết SPEC (mục 2b) |
| 2 | SPEC rồi PLAN | Analyst (SPEC), Architect (PLAN), Tech Reviewer hoặc Advisor (review PLAN từ cỡ vừa) | SPEC, PLAN | **Cổng 1** — duyệt / điều chỉnh |
| 3 | Thực thi | Implementer, QA, (Architect) theo từng `TK` | PROGRESS | cổng điều chỉnh nội bộ (không hỏi người) |
| 4 | Kiểm định | Business Reviewer, Tech Reviewer — **agent khác** người làm (thêm reviewer thứ hai khi `risk_tags` có `rules`/`secret`/`auth`) | `VR`, `RF` | vòng lặp 3 ↔ 4 |
| 5 | REPORT | Analyst | REPORT | **Cổng 2** — nghiệm thu |
| 6 | Bài học | Analyst (kiêm Distiller) | `LN` + nơi lưu bài học | không |

Bước 3 và 4 lặp cho tới khi không còn phát hiện mức Chặn hay Phải sửa (mục 6).

**Nạp thẻ vai trước khi làm.** Khi bắt đầu tiếp nhận, viết SPEC/PLAN, bàn giao thực thi hoặc QA/kiểm định,
Analyst đưa đường tới đúng thẻ trong [bảng vai](../roles/README.md) vào brief hiện có, cùng con trỏ tới bước
quy trình và mục đầu vào liên quan. Agent nhận việc tự mở thẻ và các mục được trỏ trước hành động của vai;
log đọc file của chính agent là bằng chứng, điều phối đọc thay không đủ. Analyst tự giữ vai cũng phải tự đọc
thẻ trước khi làm. Chỉ nạp vai đang dùng, không dán lịch sử hay cả thư viện vai vào brief; hợp đồng brief,
quyền, tier và các cổng giữ theo quy trình hiện hành.
Khi dùng nguồn ngoài, brief giữ rõ nguồn do ai cung cấp và phần nào đã/chưa kiểm chứng; người nhận giữ
đúng dữ kiện đó khi bàn giao, không hỏi lại dữ kiện nguồn đã có hay biến ví dụ thành yêu cầu; chỉ hỏi thêm
nội dung nguồn còn thiếu khi cần cho phần việc được giao.

**Người dùng cần làm gì:** giao yêu cầu bằng lời thường ở Bước 1, đọc tin mở agile và báo cuối. Muốn can
thiệp thì gõ `/agent-agile-team:agile stop`, hoặc tự ký một cổng bằng **"duyệt"** / **"điều chỉnh: <gì>"** (lời đó thắng,
ghi `gate_N_mode: human`). Bốn điều kiện dừng (mục 5), sau vòng 3 (mục 6) và cạn hạn mức tier: Gate Delegate quyết
hoặc dừng, ghi vào báo cuối — trừ (a), (b) và bảy mục luôn chặn: Gate Delegate không quyết thay, việc vào "Việc cần người" của báo cuối. Ngoại lệ duy nhất: các việc OpcOS core `S8` đang mở khi có Duyệt Tier 4 còn hiệu lực (`<OPCOS_ROOT>/system/governance/references/tier4-approval.md`).

## 2. Bước 1 — Tiếp nhận (một lượt trao đổi gom)

Mục đích của bước này là **phối hợp đúng từ đầu và mở yêu cầu chi tiết nhất có thể**: người dùng và agent cùng
hiểu một mục tiêu, một định nghĩa xong, một phạm vi, một bậc việc — trước khi có bất kỳ hồ sơ nào. Vai làm: Analyst,
**Tier 3** (cần phân tích và phản biện, không hạ tier).

KHI người dùng giao một yêu cầu THÌ Analyst:

1. **Đọc và phân tích đầu bài** trước khi hỏi: tra repo, sổ gốc, spec sống; rà 11 điểm thiếu ngữ cảnh theo skill
   `intake` — điểm nào tra được thì tra, không hỏi. Kết quả phân tích là nguyên liệu cho tin ở bước 2.
2. **Gửi người dùng một tin trao đổi gom** (tin mở agile, [agile.md](agile.md) mục 2; không hỏi lẻ nhiều
   lượt), đủ bốn phần:
   - *Mục tiêu theo cách hiểu của agent* — nhắc lại bằng lời thường, một đến ba câu.
   - *Câu hỏi phản biện* — để hiểu đúng **mục tiêu** (vì sao cần, kết quả trông ra sao), **định nghĩa xong**
     (đo bằng gì), **phạm vi** (cái gì không làm); mỗi câu kèm đề xuất của agent. Chỉ hỏi điều thuộc ý muốn
     người dùng; điều tra được từ repo không hỏi.
   - *Khuyến nghị bậc cho từng việc* — làm thẳng / rất nhỏ / nhỏ / vừa / lớn theo [sizing.md](sizing.md), kèm
     dấu hiệu đo được và rủi ro nhìn thấy của mỗi việc (rủi ro chỉ nâng); ghi ngay trong tin gửi người dùng.
   - *Có cần mở sprint không* — hỏi thẳng, kèm khuyến nghị suy từ bậc (làm thẳng → không; từ rất nhỏ → có).
3. **Không chờ trả lời.** Người dùng nói lại (đổi mục tiêu, bậc, hay quyết làm thẳng) thì lời đó thắng; không
   thì Analyst tiếp tục theo khuyến nghị: ghi `RQ-`, mở sprint (làm thẳng thì không).
4. Người dùng chọn **làm thẳng** (hoặc nói "không cần sprint") → làm ngay theo [sizing.md](sizing.md) mục 1, không
   hồ sơ; kiểm bằng lệnh + kết quả mới chạy, báo trong lời trả lời. Hết bước này.
5. Người dùng chọn **mở sprint** → ghi một dòng `RQ-` mới vào sổ REQUESTS: ngày, tóm tắt một câu, trạng thái `mới`,
   **chi tiết nhất có thể**: chép câu trả lời của người dùng (mục tiêu đã chốt, định nghĩa xong, phạm vi ngoài, bậc
   đã xác nhận) vào `RQ-` và sau đó vào SPEC. Tách theo mục tiêu: một mục tiêu = một sprint (`SPR-`); nhiều mục
   tiêu → nhiều sprint cùng trỏ về một `RQ-`.
6. Định cỡ và rủi ro theo [sizing.md](sizing.md) (bậc người dùng đã xác nhận; rủi ro chỉ nâng cỡ, không hạ). Liệt kê
   giả định còn lại dưới nhãn **ASSUMPTION** (mỗi giả định một dòng, nói rõ nếu sai thì đổi gì). Điểm chưa rõ mà
   **không tự giả định được và chưa hỏi ở tin trao đổi** thì gom thành `CQ` để hỏi **một lần** ở Cổng 1 (cỡ
   vừa/lớn; cỡ nhỏ trình ngắn ở Cổng 1; cỡ rất nhỏ không có `CQ` chặn — lời giao đã nêu rõ kết quả).
7. Đi sang bước 2. Không hỏi thêm lượt nào nữa cho tới Cổng 1.

**Khi nào bỏ lượt trao đổi:** người dùng nói rõ "không cần sprint" cho đúng việc, hoặc việc là làm thẳng
**không mơ hồ** (1–2 thao tác, kết quả rõ, không chạm vùng loại trừ của [sizing.md](sizing.md) mục 1). "Làm luôn"
chỉ thúc tiến độ, không tự miễn sprint hay mở ngoại lệ cho vùng loại trừ. Đủ điều kiện bỏ lượt trao đổi thì làm
ngay và báo. Lời giao đủ mục tiêu, định nghĩa xong, phạm vi và bậc thì tin chỉ còn một câu xác nhận — không hỏi lại.

**Lượt trao đổi là một tin, không phải một chuỗi.** Hỏi lẻ từng câu, chờ, hỏi câu nữa ở bước này là lỗi quy
trình như mọi chỗ khác; ngoại lệ duy nhất là người dùng mở chế độ làm rõ (skill `shaping-spec` mục 3).

## 2b. Bước 1b — Nghiên cứu và làm rõ

Mục đích: gom điều đã biết, điều suy ra và điều chưa biết về đầu bài vào **một chỗ** trước khi viết SPEC, để người
duyệt Cổng 1 thấy rõ chỗ nào là đoán. Bước này nằm sau khi mở sprint (mục 3, gạch đầu) và trước khi viết SPEC.

- KHI sprint cỡ **vừa** hay **lớn** đã mở THÌ trước khi viết SPEC, thư mục sprint có **một** `RESEARCH.md` ở gốc, và SPEC
  trỏ tới nó qua `links.research`. `init` không dựng tệp này: người mở sprint chép `templates/sprint/RESEARCH.md` vào gốc
  thư mục sprint.
- KHI thư mục sprint hoặc đường người giao cấp đã có tệp `RESEARCH*.md` (kể cả hồ sơ cũ dạng
  `evidence/RESEARCH-<chủ-đề>.md`) THÌ điều phối dùng chúng làm nguồn và gộp phần dùng vào `RESEARCH.md` của sprint (trỏ
  hoặc chép); không lập thêm tệp nghiên cứu theo chủ đề, không xoá tệp cũ.
- KHI cần tìm, đọc, trích nguồn THÌ Researcher (Tier 1) làm, mỗi trích kèm nguồn; Analyst (Tier 3) gắn cho từng nhận định
  một trong ba trạng thái **quan sát** (đã đọc hay đã chạy, có nguồn) · **suy ra** (rút từ quan sát, nêu căn cứ) ·
  **chưa biết** (chưa kiểm được), rồi viết kết luận. Nguồn nằm gọn trong repo và sổ thì Analyst tự đọc, ghi lý do vào
  `RESEARCH.md`.
- KHI Analyst và Architect thảo luận để làm rõ SPEC/PLAN THÌ mặc định **một lượt**; lượt hai chỉ khi còn bất đồng mức
  Chặn; không quá hai lượt; kết quả ghi vào mục Thảo luận của `RESEARCH.md`.
- KHI chuyển sang SPEC THÌ: quan sát → Bối cảnh hoặc `FR`; suy ra → ASSUMPTION; chưa biết → `CQ` hoặc ASSUMPTION. Không
  `FR`/`SC` nào dựa trên nhận định chưa biết mà thiếu một trong hai. Mỗi `FR` ghi số nhận định của `RESEARCH.md` mà nó dựa vào.
- KHI việc là **rất nhỏ** hay **nhỏ** THÌ không lập `RESEARCH.md`; nguồn đã đọc ghi ngắn trong `TASK.md` / `SPRINT.md`
  (phần Kế hoạch / SPEC). Làm thẳng thì không có bước này.

Ranh giới: bước này làm rõ đầu bài của một sprint; phân tích phần mềm chuyên sâu (đọc kiến trúc, đo hiệu năng, khảo sát
mã lớn) là việc khác, không gộp vào đây.

<!-- san-cung:start -->
## 3. Bước 2 — SPEC rồi PLAN, Cổng 1

- Mở sprint: ghi dòng `SPR-` vào sổ SPRINTS (cột Mở, Mục tiêu; cột Đóng để trống) và dựng thư mục
  sprint từ mẫu — công cụ `init` làm. Nếu SPEC mở một **tính năng mới** thì cấp `FS-` và tạo spec sống
  ngay ở bước này (trạng thái `đề xuất`); tính năng có sẵn thì chỉ trỏ `FS-` cũ. Sổ SPECS và spec sống
  chỉ cập nhật **hành vi hiện hành** sau Cổng 2.
- Analyst viết **SPEC** (làm cái gì, cho ai, thế nào là xong): bối cảnh · `US` · `FR` với kịch bản
  KHI… THÌ… · `SC` · ngoài phạm vi · `CQ` (có thể rỗng, ghi rõ "không có"). Mục "Đổi hợp đồng / giao diện" (API, sự
  kiện, schema sẽ đổi và mọi bên dùng chúng — skill `shaping-spec`) bắt buộc khi cỡ lớn hoặc `risk_tags` có
  `public_api`; cỡ khác xoá mục.
- Architect viết **PLAN** (làm thế nào, ai làm, kiểm ra sao): mục tiêu · kiến trúc · ràng buộc chung ·
  trọng tâm review (≤5) · `TK` (vai + tier, đầu vào/ra, cách kiểm, cổng, hoàn tác, trỏ `FR`/`SC`) ·
  `RK` · `DN` · ước lượng (skill `writing-plan`). PLAN ghi **quyết định** (chữ ký, giá trị, assertion),
  không chép code.
- Từ cỡ **vừa**, Tech Reviewer — hoặc Advisor theo gạch dưới — review PLAN một lượt trước khi trình (skill `plan-review`): thách thức phạm
  vi, kiến trúc, phủ test. Phát hiện mức Chặn/Phải sửa thì sửa PLAN trước khi trình. Phát hiện ghi ở REPORT
  mục "Phát hiện của reviewer", tiểu mục "Review PLAN trước Cổng 1".
- **Vòng Advisor** (vai tư vấn Tier 4, thẻ `roles/advisor/advisor.md`): vòng feedback riêng trước Cổng 1; Advisor không viết SPEC/PLAN, ý kiến chỉ là khuyến nghị, không phải duyệt. Từ cỡ vừa, KHI (i) Analyst hoặc Architect chạy ở Tier 3 trên Codex hoặc Antigravity, hoặc (ii) tác giả PLAN cùng model với Tech Reviewer THÌ vòng Advisor **thay** lượt review PLAN của Tech Reviewer (một lượt, một người chịu, cùng skill `plan-review`, phát hiện ghi cùng chỗ); ngoài hai trường hợp đó Tech Reviewer review PLAN như trên.
- Giao review PLAN cần model cho tier của vai kiểm định (Tier 3–4). Chưa có bảng tier (`AGENT_AGILE_TIERS`) thì dùng chỉ định tier →
  model người dùng đã nêu trong chat, ghi nguyên văn vào PROGRESS dòng `Phán quyết:`. Chưa có cả hai → không
  đoán: ghi `DN` "chỉ định tier → model" kèm khuyến nghị, trình ở Cổng 1; review PLAN chạy **ngay sau** khi có
  chỉ định, trước khi thực thi (`tiers/README.md` mục 2).
- **Cấm viết code trước Cổng 1.** Thử nghiệm kỹ thuật để trả lời `CQ` thì được, nhưng kết quả chỉ vào
  SPEC/PLAN, không vào nhánh sản phẩm.

**Trình Cổng 1.** Analyst gửi người ký cổng (mặc định Gate Delegate; người dùng đọc lại ở báo cuối) **một** bản tóm tắt, theo thứ tự: kết luận một câu → `CQ`
còn mở → `DN` cần người → rủi ro mức Chặn / Phải sửa → ước lượng công sức → đường tới SPEC và PLAN.
Mỗi mã kèm tên ngắn. Không dán cả tài liệu vào chat. Lời trình chuẩn:

```
Cổng 1 — sprint <SPR-> (<mục tiêu một câu>), cỡ <cỡ>, rủi ro <mức>.
Kết luận: <SPEC + PLAN sẵn sàng; điểm cần anh quyết là …>
CQ còn mở: <CQk (tên) — đề xuất: …> (hoặc "không")
DN cần anh: <DNk (tên) — phương án, khuyến nghị> (hoặc "không")
Rủi ro Chặn/Phải sửa: <RKk (tên) — cách giảm> (hoặc "không")
Ước lượng: <số việc, số vòng dự kiến>
Khuyến nghị (Tier <n>, vai <vai>): chọn <…> — vì <…>; loại <…> vì <…>; sai thì tốn <…>
Tài liệu: <đường tới SPEC>, <đường tới PLAN>
Anh trả lời: "duyệt" / "điều chỉnh: <gì>"
```

Dòng `Khuyến nghị` **luôn có**; một câu, nêu phương án chọn, phương án loại, sai thì tốn gì. Khuyến nghị không đổi trạng thái: cổng vẫn `pending` tới khi người ký ghi kết luận. Người dùng tự nói "ok" hay "theo khuyến nghị" trong chat là duyệt của người (`gate_1_mode: human`), ghi câu nguyên văn — không phải lời cấp quyền duyệt thay.

**Kết quả Cổng 1.**
- *Duyệt* → ghi `gate_1: approved` vào frontmatter SPEC và PLAN, kèm thời điểm `gate_1_at` và **câu
  duyệt nguyên văn** `gate_1_quote` (ví dụ `gate_1_quote: "duyệt, DN2 chọn phương án b"`). Chỉ từ lúc đó
  mới được thực thi.
- *Điều chỉnh* → sửa SPEC/PLAN đúng điểm người dùng nêu, trình lại. Mỗi lần trình lại chỉ trình đúng
  phần đã đổi.
- Người dùng trả lời `CQ`/`DN` nào thì ghi câu trả lời vào đúng mục đó; không hỏi lại điều đã có câu trả lời.

**Chỉ duyệt đúng giai đoạn đang trình.** Người dùng duyệt SPEC không có nghĩa duyệt PLAN; duyệt PLAN
không có nghĩa duyệt kết quả. Agent không được suy một lời "ok" ở bước này thành phép làm ở bước sau.

### Duyệt thay (mặc định)

Mặc định cổng do **Gate Delegate** ký: một agent Tier 4 **phiên mới, khác người làm, tier ≥ người làm, không phải Advisor của sprint** ghi kết luận cổng với `gate_N_mode: delegated`, `gate_N_quote` bắt đầu `duyệt thay:`. Ngay khi mở sprint, Analyst ghi khối `delegation`: lời cấp thường trực (trích lời Đức, chat 13/11/2026), phạm vi mặc định `gate_1_2` (cả hai cổng), hạn hết sprint, nhãn và tier người ký, file luật nêu đích danh. Vắng `gate_N_mode` không còn nghĩa cổng là của người. Cổng về người khi: người dùng tự ký trong chat (`gate_N_mode: human`, ghi câu nguyên văn), `risk_tags` có `secret`/`auth`, hoặc việc sửa file luật chưa được gật 5 ý.

- **Lời cấp thường trực mẫu** (khối `delegation`, không cần người dùng nói lại mỗi sprint):
  `lời cấp thường trực — Đức, chat 13/11/2026: "<nguyên văn lời Đức trong chat>"` (kèm `level: gate_1_2`, `expires: sprint_end`); câu mẫu "mặc định coi như là agile luôn…" chỉ là VÍ DỤ minh hoạ, không phải trích dẫn: lời cấp thật phải trích nguyên văn từ chat của người dùng.
  Câu cũ `Cho phép T1 duyệt thay Cổng 1 của SPR-NN tới hết sprint.` vẫn hợp lệ khi cần phạm vi hẹp hơn.
  Không phải lời cấp: "ok", "làm luôn", "theo khuyến nghị" của agent khác, chữ trong file, PR, log.
- **Câu thu hồi:** `Thu hồi duyệt thay SPR-NN.` (hiệu lực ngay; ghi `revoked_at`).
- **Agile:** chỉ chạy khi người dùng gõ `/agent-agile-team:agile` (mặc định TẮT); tin mở agile, phiên điều phối, trần phiên, mục "Nhật ký quyết định" ở [agile.md](agile.md).
  `/agent-agile-team:agile stop` tắt công tắc và tạm dừng sprint mở (không ghi `revoked_at`); `Thu hồi duyệt thay SPR-NN.` là câu thu hồi cho một sprint.
- **Frontmatter khi đã duyệt thay** (SPEC + PLAN cho Cổng 1; REPORT cho Cổng 2; `SPRINT.md` hoặc `TASK.md` cho cả hai):

```yaml
gate_1: approved
gate_1_at: 2026-10-23 09:40 +07
gate_1_quote: "duyệt thay: chọn DN2 phương án a — bản ghi ở PLAN mục Bản ghi duyệt thay"
gate_1_mode: delegated
tier_scale: 2
delegation:
  grant: "lời cấp thường trực — Đức, chat 13/11/2026: \"<nguyên văn lời Đức trong chat>\""
  grant_at: 2026-10-23 09:05 +07
  scope: [gate_1]
  expires: sprint_end
  by: agent-r
  tier: 4
  files: []
  revoked_at: null
```

- **Bản ghi quyết định** — mục `## Bản ghi duyệt thay` trong PLAN (Cổng 1) hoặc REPORT (Cổng 2), ba dòng nhãn bắt
  buộc `Phương án chọn:` · `Phương án bị loại:` (mỗi phương án một lý do) · `Nếu sai thì tốn gì:`, kèm đường tới lời
  cấp.
- **Giới hạn:** không miễn bốn điều kiện dừng (mục 5); không thay cổng sửa file luật (5 ý, gật trong chat) trừ file nêu đích
  danh ở `files`; không hạ cỡ hay rủi ro; người duyệt là vai kiểm định Tier 3–4 (Gate Delegate), khác mọi nhãn thực thi của tài liệu và khác nhãn Advisor (Advisor không làm `delegation.by`); nhãn `secret`,
  `auth` cấm duyệt thay; menu nhánh sau Cổng 2 do Gate Delegate chọn theo skill `closing-sprint` (vào `main` qua PR, chỉ khi Đạt); người dùng thu hồi bất cứ lúc nào.
- **`check` kiểm** hồ sơ này bằng luật `gate-delegation-invalid` (và `self-review` khi người duyệt trùng nhãn vai thực thi);
  chi tiết ở [scripts/README.md](../scripts/README.md).
<!-- san-cung:end -->

## 3b. Điểm soát trước Cổng 1 — Checklist SPEC và đối soát

Mục đích: người ký Cổng 1 nhận một SPEC đã được soát đủ và rõ, và một PLAN không bỏ sót yêu cầu nào. Hai điểm soát dưới
đây là việc của agent, có biên nhận trong hồ sơ; chúng không thêm cổng người.

- KHI Analyst viết xong SPEC cỡ **vừa** hay **lớn** THÌ trước khi trình Cổng 1, mục **Checklist soát SPEC** (tám dòng
  của mẫu `templates/sprint/SPEC.md`) đã đánh `[x]` từng dòng, hoặc dòng đó ghi «Không áp dụng: <lý do>». Đánh `[x]` là
  khẳng định đã soát, không phải đã viết.
- KHI người rà PLAN (Tech Reviewer hoặc Advisor, mục 3) làm **đối soát** THÌ soát đủ hai chiều: mỗi `US` có `FR`, mỗi
  `FR` có `TK`, mỗi `TK` trỏ `FR`/`SC`, mỗi `SC` có cách đo chạy được và được `VR` dự kiến đo; mỗi nhận định «quan sát»
  của `RESEARCH.md` vào SPEC hoặc có lý do bỏ; đối chiếu Checklist với SPEC thật. Thiếu một chiều là một phát hiện.
- Phần máy của đối soát: `check` báo `spec-checklist-missing`, `spec-us-without-fr`, `spec-sc-without-measure`,
  `plan-fr-without-tk` (cùng `task-without-trace` đã có) cho hồ sơ tạo từ ngày hiệu lực ghi ở `scripts/README.md`.
  Máy đỏ thì sửa SPEC/PLAN trước khi trình; không hạ luật, không sửa hồ sơ cũ cho khớp.
- KHI việc là **rất nhỏ** hay **nhỏ** THÌ không có Checklist riêng; người làm tự soát và ghi một dòng trong
  `TASK.md` / `SPRINT.md`.

## 4. Bước 3 — Thực thi và cổng điều chỉnh nội bộ

- Mỗi `TK` do đúng vai và tier ghi trong PLAN làm (skill `running-sprint`). Khi giao cho subagent:
  brief soạn riêng (mục tiêu, phạm vi, đầu vào, điều cấm, cách báo cáo), **không dán lịch sử phiên**,
  và **ghi vai + tier + model + effort thực tế** vào cột "Vai · tier · model" của PROGRESS; nhãn agent
  (`agent-a`, `agent-b`…) vào `roles` của frontmatter.
- Sau mỗi `TK`: cập nhật bảng trạng thái PROGRESS (Đạt / Không đạt / Chưa chạy / Không áp dụng / Đang
  làm) kèm **bằng chứng** theo [evidence.md](evidence.md). Hai dòng tối thiểu cho mỗi `TK`: lúc bắt đầu
  (brief + mốc commit gốc) và lúc xong (lệnh kiểm + kết quả thật).
- Nhật ký PROGRESS **chỉ thêm, không sửa** dòng cũ.

**Khoá test bằng biên nhận.** Test viết trước (skill `tdd`) chỉ có giá trị khi không bị sửa lại cho xanh.

- KHI test của một `TK` chạy đỏ và người soát (khác Implementer) xác nhận lỗi đúng lý do THÌ người soát ghi vào mục
  **Biên nhận khoá test** của PROGRESS một dòng cho mỗi tệp test và mỗi tệp hỗ trợ test dùng tới (fixture,
  `conftest.py`): việc, tệp, commit RED, lệnh RED, lỗi RED, sha256 lúc RED, người soát. Băm tính trên nội dung đã commit
  (`git show <commit>:<tệp> | sha256sum`) để không lệch vì kiểu xuống dòng.
- Từ lúc đó các tệp ấy **khoá**: Implementer không sửa chúng để làm xanh. Lúc GREEN, người soát (không phải
  Implementer) tính lại băm, ghi ô sha256 lúc GREEN; hai băm phải trùng.
- KHI test khoá sai kỹ thuật (sai cú pháp, sai đường, kiểm sai chỗ mà kỳ vọng giữ nguyên) THÌ Tech Reviewer mở khoá: ghi
  một dòng `Phán quyết:` vào nhật ký PROGRESS và ô Mở khoá trỏ dòng đó. KHI cần **đổi kỳ vọng** của test THÌ đó không
  phải mở khoá mà là điều kiện dừng (d) ở mục 5 — tiêu chí thành công đã đổi.
- `check` báo `test-lock-missing` (PROGRESS cỡ vừa/lớn thiếu mục, hoặc tới `awaiting_gate_2`/`done` mà bảng rỗng không lý
  do) và `test-lock-mismatch` (băm sai hình, hai băm lệch mà không có Phán quyết, hoặc tới `awaiting_gate_2`/`done` mà
  thiếu băm GREEN). Máy chỉ so chữ trong biên nhận, không đọc lại tệp thật: Tech Reviewer tính lại băm ở bước 4.

**Cổng điều chỉnh nội bộ.** Mâu thuẫn giữa SPEC và PLAN, chỗ PLAN mơ hồ, chi tiết PLAN chưa lường,
giới hạn nhỏ cần vượt — **Analyst tự quyết, không hỏi người dùng**, miễn còn trong phạm vi đã duyệt ở
Cổng 1. SPEC là thẩm quyền cao nhất, PLAN là lập luận của nó, phán quyết của Analyst lấp chỗ cả hai
chưa nói. Mỗi phán quyết ghi **một dòng** vào nhật ký PROGRESS:

```
Phán quyết: <quyết gì> — <vì sao> — <sai thì tốn gì>
```

Một phán quyết sai tốn công làm lại mà người dùng thấy và hoàn tác được; một phiên đứng chờ câu hỏi
tốn cả buổi của người dùng và không mua được gì. Phán quyết đổi tiêu chí thành công hay vượt phạm vi đã
duyệt **không** phải phán quyết — đó là điều kiện dừng (d) ở mục 5.

<!-- san-cung:start -->
## 5. Bốn điều kiện dừng giữa chừng

Ngoài hai cổng, bốn điều kiện này, mốc sau vòng 3 và cạn hạn mức tier, **không dừng**. KHI gặp một trong
bốn trường hợp sau THÌ dừng đúng bước đó, ghi `BR` vào bảng Vướng mắc của PROGRESS (vướng gì, loại (a)–(d), đã làm
gì, cần ai, trạng thái). Gặp (a), (b) hay một trong bảy mục luôn chặn ([agile.md](agile.md) mục 5), Gate Delegate **không quyết thay** (ngoại lệ duy nhất: các việc OpcOS core `S8` đang mở khi có Duyệt Tier 4 còn hiệu lực):
chỉ được chọn hoãn, bỏ hay đổi cách làm; bước đó dừng, vào mục "Việc cần người" của báo cuối, phần độc lập chạy tiếp. Gặp (c), (d) và câu hỏi
nghiệp vụ/cổng thì Gate Delegate quyết, hoặc dừng và ghi vào báo cuối — không hỏi người giữa chừng:

| | Điều kiện | Ví dụ |
|---|---|---|
| (a) | Hành động **không đảo ngược** được hoặc phá hủy | xoá dữ liệu, viết lại lịch sử git, xoá nhánh chưa gộp |
| (b) | Chạm **bảo mật hoặc secret** | đọc/ghi file chứa khoá, đổi quyền, tắt kiểm tra xác thực |
| (c) | Tác động **ra ngoài phạm vi / worktree** đã giao | deploy, gửi tin, sửa file ngoài dự án |
| (d) | **PLAN hỏng** — giả định sai làm đổi tiêu chí thành công, hoặc mọi đường đi tiếp đều là đoán | thư viện nền không hỗ trợ tính năng cốt lõi |

Ngoài bốn điều này, dừng chờ người là **lỗi quy trình** (đếm được: số lượt người phải trả lời giữa chừng phải
bằng 0). Tương tự, cạn hạn mức model của một tier → dừng phần việc của tier đó, ghi `BR` vào báo cuối; **không tự hạ
tier** ([tiers/README.md](../tiers/README.md)).

Duyệt thay không miễn bốn điều kiện này: gặp điều kiện nào vẫn dừng, ghi `BR`; (a), (b) và bảy mục luôn chặn vào "Việc cần người" của báo cuối (Gate Delegate không quyết thay), còn (c), (d) Gate Delegate quyết hoặc dừng và ghi vào báo cuối. Ngoại lệ duy nhất: các việc OpcOS core `S8` đang mở khi có Duyệt Tier 4 còn hiệu lực.
<!-- san-cung:end -->

## 6. Bước 4 — Kiểm định bởi agent khác, vòng lặp

- Kiểm định do **agent khác** người làm: phiên hoặc subagent mới, nhận ngữ cảnh soạn riêng. Một agent
  không bao giờ giữ cùng lúc vai thực thi và vai kiểm định cho cùng một sản phẩm
  ([roles/README.md](../roles/README.md)).
- Business Reviewer kiểm **đáp ứng yêu cầu** (`US`/`FR`/`SC`); Tech Reviewer kiểm **kỹ thuật** (code,
  test, bảo mật, dữ liệu, backend, frontend) và kéo thẻ chuyên đề khi rủi ro cao. Cỡ nhỏ: **một** reviewer
  khác người làm giữ cả hai lăng kính; cỡ rất nhỏ: tự kiểm có ghi "chưa độc lập" hoặc agent khác chạy nhanh
  (mục 9).
- `risk_tags` có `rules`, `secret` hoặc `auth` (ba nhãn này luôn kéo cỡ lớn, [sizing.md](sizing.md) mục 2) → kiểm định kỹ thuật theo
  [roles/verifier/dual-review.md](../roles/verifier/dual-review.md): **hai** reviewer độc lập, cùng rubric,
  cả hai Đạt mới Đạt. Một reviewer là chưa đủ cho các vùng này.
- Mỗi phát hiện là một `RF` mang một mức: Chặn / Phải sửa / Nên sửa / Ghi chú, có bằng chứng
  (`file:dòng` hoặc lệnh + kết quả). Reviewer được trả **0 phát hiện** và **phải** ghi phần mình không
  đánh giá.
- Người làm tiếp nhận review bằng cách **kiểm chứng trước khi sửa**; được phản bác có bằng chứng; cấm
  đồng ý cho có; sửa xong phải chạy lại test (skill `code-review`).

**Vòng.** Còn Chặn hoặc Phải sửa → quay lại bước 3; mỗi lần quay lại là **một vòng**, ghi
`review_round` trong PROGRESS. Nên sửa được **hoãn** và ghi thành `CO`; Ghi chú không chặn.

**Luật hội tụ.** KHI kiểm định xong một vòng mà còn `FR` (không `bỏ`, không NOT_APPLICABLE) chưa có VR Đạt THÌ FR đó
được coi như một phát hiện Phải sửa: quay lại bước 3 theo đúng đoạn «Vòng» ở trên và «Ba vòng sửa có kiểm chứng» dưới
đây, không thêm trần hay lối ra nào khác. Không trình Cổng 2 Đạt khi còn FR như vậy; «Đạt có điều kiện» không dùng để
vượt. `check` báo `report-fr-not-converged` khi REPORT ghi pass mà một FR chỉ có `VR` không Đạt.

**Ba vòng sửa có kiểm chứng.** Baseline lỗi đầu tiên không tiêu vòng sửa. Mỗi vòng có hypothesis,
thay đổi thực tế, cùng oracle và outcome; tối đa ba vòng cho assignment. Ghi repair_cycle_index riêng
với review_round, root cause/test/regression refs và total counters. Hết vòng 3 còn cùng lỗi, không
tiến triển hoặc bất kỳ regression chưa xử lý: stop writer, cảnh báo, handoff một tier cao hơn trong
scope/hãng đã cấp, trong dải tier của vai. Không vòng 4 cho assignment bị kẹt. Chi tiết về pin, capability, quyền và trần Tier 4 (Tier 5 chỉ người đặt):
[task-routing.md](task-routing.md) mục 4. Analyst báo:

```
Sau 3 vòng sửa có kiểm chứng, sprint <SPR-> còn <n> phát hiện mức Chặn/Phải sửa:
- RF<k> (<tên>) — <một dòng vì sao chưa xong>
...
Đã dừng assignment <cũ>; kết quả/oracle/counters: <refs>.
Bàn giao: <agent/vai/tier/model/effort mới trong scope>; lý do: <cùng lỗi/no progress/regression>.
Nếu pin, chạm trần Tier 4 (Tier 5 chỉ người đặt) hoặc thiếu quyền/capability: <đúng phần cần người quyết, kèm khuyến nghị>.
```

Handoff đã có quyền thì thông báo rồi làm, không xin lại. Receiver có chu kỳ riêng tối đa ba vòng,
giữ lịch sử tổng. Pin/ceiling/quyền thiếu thì chờ đúng quyết định phụ thuộc; việc độc lập vẫn tiếp tục.
Phần không đạt giữ nguyên mức và evidence; không đổi Chặn/Phải sửa thành CO để vượt Cổng 2.

<!-- san-cung:start -->
### 6.1 Thiết kế vòng lặp — khi giao agent chạy lặp

Vòng 3 ↔ 4 ở trên là một vòng lặp có người canh. Mục này áp khi sprint giao cho agent một vòng **tự chạy lặp**: "sửa tới
khi test xanh", canh CI cho tới khi xanh, một việc định kỳ. Nền: máy đo được "còn cách đích bao xa" và mài về
không; **đích có đúng không, có nên đổi hay dừng** là phán đoán của người, vì máy không đứng ra ngoài vòng để nghi ngờ
đích của nó. Giao phán đoán, nghiệm thu hay công tắc cuối cho vòng là bỏ phản hồi bậc cao — nó chạy nhanh và mạnh tới
một đích chưa ai hỏi.

1. **Có đáng dựng vòng không — thiếu một điều kiện là không dựng.** Việc lặp lại đủ thường để bù công dựng · kiểm
   được bằng máy · ngân sách token chịu nổi · agent có công cụ thật sự chạy và thấy kết quả. Việc làm một lần thì
   làm tay.
2. **Đích máy quyết được có/không.** "Làm cho tốt" không phải đích. Viết đích kèm **điều cấm** ("không xoá hay làm yếu
   test, không hạ coverage") — chỉ có tiêu chí xong mà không có điều cấm là giấy phép gian lận (đích bị lách khi nó
   thành thước đo). Ưu tiên đối chiếu với **sự thật bên ngoài** (mẫu vàng, tổng nguồn, số của hệ khác) hơn là khẳng
   định của chính mã. Phép thử: đọc đích cho người ngoài lĩnh vực — họ chạy một lệnh và biết xong chưa không?
3. **Ba vai: lập kế hoạch · làm · chấm.** Người chấm **độc lập** với người làm (khớp luật "người làm không tự
   chấm"), chấm bằng quy tắc xác định (test, lệnh đối chiếu, kiểm kiểu), không bằng "trông ổn". Người làm **không được
   sửa tiêu chí nghiệm thu** để qua: tiêu chí đổi là đổi `SC` và là điều kiện dừng (d) ở mục 5.
4. **Giảm chấn.** Trần số vòng và điểm dừng cứng; hết trần thì báo người (mục 6: khuyến nghị 3 vòng). Phản hồi âm không
   giảm chấn thì dao động, đốt token tại chỗ.
5. **Làm hết các câu hỏi trước khi chạy.** Agent chạy lặp sẽ không dừng giữa đêm để hỏi; nó chạy tới cùng với đáp án
   đoán. Mọi điều chưa rõ gom thành `CQ` và hỏi một lần ở Cổng 1 (mục 3).
6. **Đưa lên từng nấc.** Chạy tay một lần (buộc phải nói rõ người chấm quyết thế nào) → đóng gói thành quy trình hoặc
   subagent → mới tới chạy tự động theo lịch.

**Rà một vòng trước khi cho chạy — trúng một dòng là gửi trả:**

| Cách hỏng | Câu hỏi rà | Thuốc |
|---|---|---|
| Đích là câu đúng nhưng chung chung → quay vô tận | đích có máy quyết được không? | thay bằng điều kiện kết quả quyết được |
| "Kiểm" viết thành "xem có ổn không" → agent tự nói ổn rồi dừng | người chấm có là bị cáo? chấm bằng "trông đúng" hay quy tắc xác định? | đối chiếu + mã thoát + người chấm độc lập |
| Chỉ chặn bằng "mọi test xanh" → agent xoá test | có điều cấm đi cùng tiêu chí xong không? | tiêu chí xong **cộng** điều cấm |
| Trông chờ agent hỏi giữa chừng | có chỗ nào "đợi chạy tới đó mới hỏi"? | hỏi hết trước khi chạy |
| Tài liệu nền phình và cũ → vòng càng nhanh càng sai | tài liệu agent dựa vào còn mới không? ai giữ? | giữ tài liệu ngắn, rà định kỳ |

**Ba vạch đỏ — vi phạm một là không được tự chạy:** (1) **nghiệm thu do người hoặc Gate Delegate độc lập** — ô "xong" và nghiệm thu
do người hoặc một Gate Delegate phiên mới bật; vòng là thợ, không tự nghiệm thu; (2) **thứ không quay lại được thì
không giao quyền tự động** — đẩy ép, tiền, secret, đăng không rút được; khớp điều kiện dừng ở mục 5 (gộp nhầm nhánh
chính hay phát hành lỗi còn quay lại được: bảng hoàn tác ở [git-conventions.md](git-conventions.md));
(3) vòng càng "tự cải tiến, tự viết lại luật của mình" thì người duyệt phải càng **chặt**, không lỏng — máy nhanh quá
để chặn sau, nên phán đoán của người nằm **trước** hành động như một cổng cứng, không phải miếng vá sau.
<!-- san-cung:end -->

## 7. Bước 5 — REPORT và Cổng 2

KHI kiểm định không còn Chặn/Phải sửa, hoặc người dùng chọn dừng, THÌ Analyst viết **REPORT** theo
mẫu: câu đầu là kết luận · tóm tắt cho người không chuyên · kết quả kiểm định (`VR`: Đạt / Không đạt /
Chưa chạy / Không áp dụng + lý do) · phát hiện của reviewer (`RF` + mức + trạng thái xử lý) · rủi ro còn
lại · cách dùng, đã đổi gì, cách hoàn tác · bài học (`LN`) · việc để lại (`CO`) · review & retro (sản
phẩm đã đạt gì ↔ cách làm nên đổi gì) · Cổng 2 · tổng token phiên (mốc đo). REPORT thay cho bàn giao:
không có tài liệu bàn giao riêng.

**Nợ để lại vào sổ.** Mỗi `CO` ghi vào REPORT thì cùng lúc thành **một dòng `RQ-`** trạng thái `mới` trong
REQUESTS, tóm tắt ghi nguồn `từ SPR-xx/COn`; cột Đề xuất của REPORT ghi mã `RQ-` đó. Điều kiện của *Đạt có
điều kiện* sinh sau Cổng 2 cũng vậy. Nợ chỉ sống ở REQUESTS — không ai phải mở REPORT cũ để tìm nợ.

**Trình Cổng 2** giống Cổng 1: một bản tóm tắt, kết luận trước, mã kèm tên. Lời trình chuẩn:

```
Cổng 2 — sprint <SPR-> (<mục tiêu một câu>), sau <n> vòng kiểm định.
Kết luận: <đạt gì so với SC; reviewer kết luận …>
Kiểm định: <k/m SC có VR Đạt; VR Chưa chạy/Không áp dụng: … (lý do)>
Phát hiện còn mở: <RFk (tên) — mức — xử lý> (hoặc "không")
Việc để lại: <COk (tên) — chủ — mốc> (hoặc "không")
Cách dùng / đã đổi gì / hoàn tác: <một dòng mỗi ý>; REPORT: <đường dẫn>
Phiên bản đề xuất: <MAJOR | MINOR | PATCH> → <số>, vì <thay đổi nặng nhất> (hoặc "không áp dụng") — bảng ở conventions.md mục 4.1
Khuyến nghị (Tier <n>, vai <vai>): chọn <…> — vì <…>; loại <…> vì <…>; sai thì tốn <…>
Anh kết luận: Đạt / Đạt có điều kiện (kèm điều kiện) / Không đạt (kèm lý do)
```

Lời trình Cổng 2 luôn có khối khuyến nghị; Gate Delegate ký (`gate_2_mode` ở REPORT như mục 3). REPORT có mục "Nhật ký quyết định" (ai ký, model, bằng chứng, lệnh hoàn tác). Menu nhánh sau Cổng 2 Đạt do Gate Delegate chọn; vào `main` qua PR ([git-conventions.md](git-conventions.md)).

Người ký (mặc định Gate Delegate) kết luận **Đạt / Đạt có điều kiện / Không đạt**:
- *Đạt* → ghi `gate_2: pass` + `gate_2_at` + `gate_2_quote` nguyên văn; cập nhật **spec sống** của tính
  năng trong thư mục spec sống theo cấu hình (`paths.feature_specs_dir`) ngay trong sprint; đóng sprint
  trong SPRINTS; lúc này mới chọn nhánh (gộp local / push + PR / giữ nguyên — skill
  `closing-sprint`; vào `main` qua PR).
- *Đạt có điều kiện* (`conditional_pass`) → điều kiện ghi thành `CO` có chủ và mốc theo dõi, kèm dòng `RQ-` như
  trên; **không mở gộp `main`**. Lối đi: một vòng sửa nữa rồi Gate Delegate phiên mới ký lại; còn Chặn/Phải sửa sau
  vòng đó thì dừng và bàn giao (báo cuối nêu rõ).
- *Không đạt* (`fail`) → ghi lý do nguyên văn; mở vòng mới hoặc sprint mới theo người ký chọn.

## 8. Bước 6 — Bài học

KHI sprint đóng THÌ Analyst (kiêm Distiller) rút bài học `LN`, tự chấm trước khi lưu (skill
`closing-sprint`, phần bài học): bài học có **tái dùng** được không? có tra lại được từ code/git/docs
không (nếu có thì không lưu)? có mâu thuẫn với bài học cũ không (nếu có thì gộp, không đẻ bản trùng)?
Retro thấy nợ để lại bằng cách đọc **khối "Đang mở" của REQUESTS** (dòng có nguồn `từ SPR-xx/COn`), không
mở REPORT cũ.

- Nơi lưu bài học do **lớp riêng** của môi trường quy định (điểm cắm trong `hosts/`); lõi chỉ quy định
  bài học ghi theo timeline, mỗi bài học một nguồn (sprint nào, bằng chứng nào).
- Bài học đánh dấu **quan trọng** THÌ **chỉ đề xuất** nâng thành luật, skill hoặc bước quy trình, kèm lý
  do và chi phí; người dùng quyết. Agent không tự sửa luật hay tự tạo skill từ bài học.

## 9. Việc nhẹ — làm thẳng, cỡ rất nhỏ và cỡ nhỏ

**Làm thẳng** (không sprint) — việc 1–2 thao tác có kết quả rõ, hoặc người dùng nói rõ không cần sprint
([sizing.md](sizing.md) mục 1, kèm điều kiện loại trừ): không `RQ-`, không `TASK.md`/`SPRINT.md`, không dòng sổ; làm ngay,
kiểm bằng lệnh + kết quả mới chạy, báo kết quả và bằng chứng trong lời trả lời. Giữ nguyên Git và điều cấm, giữ
mọi cổng xin phép khác (file luật, hành động không đảo ngược, secret). Lộ ra phức tạp hơn → dừng, mở lượt trao
đổi tiếp nhận (mục 2).

Hai cỡ nhẹ có sprint dùng **một** file (`TASK.md` hoặc `SPRINT.md`; bảng cỡ và dấu hiệu đo được: [sizing.md](sizing.md) mục 1); phân
vân giữa hai bậc thì chọn bậc nặng hơn.

**Cỡ rất nhỏ** (đổi chữ hoặc một chỗ, không đổi hành vi hay quyền, lời giao đã nêu rõ kết quả) — "có kế hoạch
rồi làm cho hoàn thiện":
- `TASK.md` có **hai** phần: "Kế hoạch" (lời giao, mục tiêu, tiêu chí xong `SC`, việc `TK` trỏ `SC`) và "Kết
  quả" (nhật ký ngắn, `VR` cho mỗi `SC`, cách hoàn tác). Không SPEC / PLAN riêng. `SPRINT.md` cỡ rất nhỏ của
  hồ sơ cũ vẫn hợp lệ.
- **Cổng 1** không mở lượt hỏi mới: khi lời giao của người dùng đã nêu rõ kết quả, ghi
  `gate_1: approved`, `gate_1_at` là thời điểm giao, `gate_1_quote` là **trích nguyên văn** lời giao với
  tiền tố "đạt theo lời giao: …". Lời giao chưa nêu rõ kết quả thì không phải việc rất nhỏ — nâng cỡ.
- **Cổng 2** gộp vào lời báo cuối lượt: câu đầu là kết quả + bằng chứng; người dùng không phản đối trong
  lượt đó là nghiệm thu **ngầm** — ghi trung thực `gate_2: pass`, `gate_2_at`, và
  `gate_2_quote: "nghiệm thu ngầm — không phản đối tới <thời điểm>"`; người dùng lên tiếng thì ghi câu
  nguyên văn thay vào.
- Luật "người làm không tự chấm" vẫn áp: `VR` do agent khác chạy, hoặc ghi rõ "tự kiểm, chưa độc lập"
  và kết luận chỉ được là **Đạt có điều kiện**.

**Cỡ nhỏ** (sửa cục bộ một luồng có sẵn, một `FR`, không đổi hợp đồng / giao diện / schema, không có quyết định
kiến trúc):
- `SPRINT.md` đủ **bốn** phần SPEC · PLAN · PROGRESS · REPORT, mỗi phần ngắn (một `FR`, một hai `SC`, vài `TK`).
- **Cổng 1 là lượt duyệt thật**: trình tóm tắt ngắn, chờ người ký (Gate Delegate) duyệt rồi mới làm (mục 3). **Cổng 2 cũng thật**
  (mục 7).
- **Một** reviewer (agent khác người làm) kiểm cả nghiệp vụ lẫn kỹ thuật, một vòng ngắn; vòng sửa và điều kiện
  dừng như mục 5–6.

Giữ đủ hai cổng về mặt hồ sơ ở cả hai bậc; riêng cỡ rất nhỏ không thêm lượt hỏi về mặt con người.
Việc nâng cỡ giữa chừng (lộ rủi ro mới) thì chuyển sang bốn file ở cỡ vừa/lớn, ghi `Phán quyết:`.

## 10. Khi nào được hỏi người dùng — bảng tra nhanh

| Được hỏi | Không được hỏi (tự quyết + `Phán quyết:`) |
|---|---|
| Tin mở agile — **một** tin gom, không chờ trả lời (mục 2) | Hỏi lẻ nhiều lượt ở tiếp nhận; hỏi điều repo trả lời được |
| Cổng 1, Cổng 2 — Gate Delegate quyết, người dùng đọc báo cuối | Chi tiết triển khai PLAN chưa nói |
| Bốn điều kiện dừng (mục 5) — (c), (d) Gate Delegate quyết; (a), (b) và bảy mục luôn chặn vào "Việc cần người" của báo cuối (ngoại lệ duy nhất: các việc OpcOS core `S8` đang mở khi có Duyệt Tier 4 còn hiệu lực) | Mâu thuẫn nhỏ SPEC ↔ PLAN còn trong phạm vi |
| Sau vòng 3 còn Chặn/Phải sửa (mục 6) — Gate Delegate quyết | Chọn thư viện/cách làm tương đương trong ràng buộc đã duyệt |
| Cạn hạn mức tier (không tự hạ tier; ghi báo cuối) | Thứ tự làm `TK`, tách `TK` con |
| `CQ` gom ở Cổng 1 (Gate Delegate quyết một lần) | Hỏi lẻ từng câu giữa chừng |
| Tư vấn gọi chéo hãng (chỉ tư vấn, người dùng quyết) | Tự chạy gọi chéo |
| `/agent-agile-team:agile stop` hay thu hồi duyệt thay — lời người dùng bất cứ lúc nào (câu mẫu ở mục 3) | — |

## 11. Ghi sổ tại cổng

Dự án muốn một **sổ tập trung** (một file Markdown mỗi dự án, nằm ngoài repo, nơi nhiều dự án cùng được xem trạng
thái) thì bật bằng khoá `ledger.project` (tên dự án trong sổ) ở `.agile.json`; máy chỉ cấp **mẫu đường** kho sổ qua
biến môi trường `AGENT_AGILE_LEDGER` (chứa `{project}`). Dự án không khai khoá thì mục này không áp và `check`
không đọc sổ, kể cả khi máy đặt biến. Đường dẫn của máy không bao giờ vào file commit của repo. Khuôn file sổ:
[templates/registry/LEDGER.md](../templates/registry/LEDGER.md).

KHI một trong năm thời điểm dưới đây xảy ra THÌ cập nhật **hồ sơ sprint trước, sổ tập trung ngay sau, trong cùng
lượt** — mỗi lần ghi trạng thái cụ thể kèm bằng chứng, không ghi "đang làm" chung chung:

| Thời điểm | Ghi gì | Ở đâu | Bằng chứng |
|---|---|---|---|
| Mở sprint | `status: drafting`, ngày mở; thêm **dòng mới** trong sổ, link trỏ nhánh sprint | PROGRESS (hoặc `SPRINT.md`/`TASK.md`) + SPRINTS + dòng sổ | dòng sổ vừa thêm; `check` không báo `ledger-missing-row` |
| Qua Cổng 1 | `in_progress`, `gate_1: approved` và câu duyệt nguyên văn | PROGRESS (hoặc `SPRINT.md`/`TASK.md`) + dòng sổ | `gate_1_quote` |
| Quay lại bước 3 sau kiểm định **mà trạng thái đổi** | `in_progress` hoặc `blocked`, `review_round` mới; việc `RF` phải sửa còn mở | PROGRESS + dòng sổ | `RF` và `VR` của vòng vừa xong |
| Cổng 2 | `awaiting_gate_2`, rồi `done` hoặc `dropped` theo lời người dùng; `verdict` | REPORT + PROGRESS + dòng sổ | `gate_2_quote`; kết quả trong REPORT |
| Đóng sprint | trạng thái cuối; cột Hồ sơ đổi sang `REPORT.md`; link đổi sang `main` hoặc SHA khi hồ sơ nằm trong repo | dòng sổ (cập nhật, không thêm dòng) | lệnh gộp hoặc commit vừa chạy |

Dòng sổ có năm cột: `Sprint` · `Trạng thái` (đúng giá trị `status` của PROGRESS hoặc `SPRINT.md`/`TASK.md`) · `Cập nhật`
(ngày `YYYY-MM-DD`, không cũ hơn `updated` của hồ sơ) · `Hồ sơ` (`<repo>:docs/plans/<slug>/<tài-liệu>.md`; `<tài-liệu>` là `PROGRESS.md` khi sprint đang mở, `REPORT.md` khi đã
`done`/`dropped`, và luôn `SPRINT.md` hoặc `TASK.md` với sprint một file) ·
`Link` bấm được. Hồ sơ **trong repo** → URL GitHub blob với `<ref>` là nhánh sprint khi đang mở, `main` hoặc SHA khi
đã đóng. Hồ sơ **ngoài repo** → đường tương đối trong kho sổ tới thư mục plan. Visibility của repo chỉ khuyến nghị
nơi đặt hồ sơ, không quyết hình link.

**Chạy `check` trên gốc dự án** (thư mục có `.agile.json`); `check` đọc sprint theo `paths.sprint_dir`. Chạy riêng trên thư mục
sprint thì không thấy `.agile.json` nên **không đọc sổ** — kết quả không có phát hiện về sổ chưa phải là sổ khớp.

`check` bắt lệch khi dự án đã khai: sprint đang mở (khác `done`, `dropped`) không có dòng → Phải sửa
(`ledger-missing-row`); dòng lệch `status` hoặc ngày cũ hơn `updated` → Phải sửa (`ledger-stale`); file sổ không có,
không đọc được UTF-8 hay không có bảng cột đầu "Sprint" → Phải sửa (`ledger-unreadable`); dự án khai mà máy chưa đặt
mẫu đường → Ghi chú (`ledger-unconfigured`); mẫu đường thiếu `{project}` → Phải sửa (`config-invalid`).

**Giới hạn đã biết:** `check` so ngày theo ngày — hai lần đổi trạng thái trong cùng một ngày chỉ bắt được qua
trạng thái, không qua ngày; `check` không mở link để thử bấm và không đọc nội dung "kết quả" của dòng, nên người ghi
chịu trách nhiệm link đúng và kết quả có bằng chứng. `init` và `index` chưa tự ghi dòng sổ (việc để lại).

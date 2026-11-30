# Dùng agent-agile-team với Claude Code

> **Kết luận:** cài plugin để có 42 skill và 17 agent (chỉ đọc, riêng `build-fixer` được sửa — T2); thêm một dòng `@import` tới `AGENTS.md` vào
> file luật cấp người dùng để luật lõi có mặt ở **mọi** phiên. Áp cho Claude Code ở terminal, IDE và tab
> **Code** của ứng dụng Claude.

## 1. Luật lõi

- Phiên mở **trong thư mục repo**: repo cố ý không có `CLAUDE.md` (`claude plugin validate --strict` đỏ nếu có). Luật
  lõi vào qua dòng import cấp người dùng ở dưới — đã có dòng đó thì không cần làm gì thêm. Chưa có thì Claude Code
  ≥ 2.1.277 tự đọc `AGENTS.md`, nhưng chỉ khi thư mục làm việc và mọi thư mục cha không có `CLAUDE.md`,
  `.claude/CLAUDE.md` hay `CLAUDE.local.md` (`~/.claude/CLAUDE.md` không tính), và mục *Project instructions*
  trong `/config` chưa tắt. Không thoả hai điều đó thì tạo `.claude/CLAUDE.md` cục bộ chứa đúng một dòng
  `@../AGENTS.md` (đường `@` tính từ file chứa nó); `.gitignore` đã bỏ qua file này để nó không vào repo. Gõ
  `/memory` trong phiên để xem luật đã nạp từ đâu.
- Phiên ở **dự án khác** (cách dùng thường ngày): thêm một dòng vào file luật cấp người dùng
  `~/.claude/CLAUDE.md`, trỏ tới bản clone của repo, ví dụ:

  ```text
  @~/agent-agile-team/AGENTS.md
  ```

  Đây là file luật của người dùng — agent nói rõ sẽ thêm dòng nào, ở đâu, rồi **chờ người dùng đồng ý**.
  Luật lõi có ngân sách ≤120 dòng, ≤10 KB (`check.py --self` đo) vì nó là thuế token của mọi phiên.

## 2. Skill và agent — cài plugin

```bash
claude plugin marketplace add ~/agent-agile-team          # bản clone cục bộ — macOS, bash
claude plugin install agent-agile-team@agent-agile-team
```

```powershell
claude plugin marketplace add "$HOME\agent-agile-team"    # Windows PowerShell — 5.1 không mở `~`
claude plugin install agent-agile-team@agent-agile-team
```

Đã có quyền đọc repo trên GitHub thì thay dòng đầu bằng `claude plugin marketplace add https://github.com/OPC-VN/agent-agile-team.git`.
Skill hiện với tên có tiền tố `agent-agile-team:` (ví dụ `agent-agile-team:intake`), nên không đè skill cùng tên của plugin khác.
Claude Code có skill dựng sẵn tên trần `code-review` và `security-review`; gọi tên trần sẽ ra bản dựng sẵn. Skill và
luật của repo trỏ nhau bằng tên trần (không phụ thuộc harness — `writing-skills` mục 6), nên trên Claude, khi một skill
nói "skill `code-review`" hay "skill `security-review`", gọi `agent-agile-team:code-review` /
`agent-agile-team:security-review`.

Thử khi đang sửa repo, không cài lại plugin:

```bash
claude --plugin-dir ~/agent-agile-team                    # macOS, bash
```

```powershell
claude --plugin-dir "$HOME\agent-agile-team"              # Windows PowerShell
```

**Công tắc agile.** Agile **tắt mặc định**. Người dùng gõ `/agent-agile-team:agile` (hoặc `/agile`) để bật cho phiên này; `always` nhớ cho repo,
`manual` để người ký hai cổng, `stop` tắt (sprint đang mở nhận một vướng mắc `paused by /agile stop`, hồ sơ giữ nguyên), `status` chỉ xem.
Hook `UserPromptExpansion` (`scripts/agile_hook.py`) đọc lệnh người gõ và ghi trạng thái vào thư mục state của nền tảng qua
`scripts/agile_state.py` (không còn file dấu `.tmp/autopilot.json`); hook `SessionStart` đưa dòng trạng thái vào ngữ cảnh. Đường ghi BẬT được phép duy nhất là hook trên lệnh do người dùng gõ; model không được tự bật (skill `agile` không ghi ON), nhưng chương trình nào gọi được Bash vẫn chạy được `scripts/agile_state.py`, và `source` do bên ghi tự khai: bản ghi như vậy `status` đánh dấu `non-hook ON`.

**Hook của plugin.** `hooks/hooks.json` đăng ký bảy hook trên sáu sự kiện (thêm `PreToolUse` `Agent|Task`, `UserPromptSubmit` và `SubagentStop` chạy `scripts/tier_hook.py`, mô tả ở cuối đoạn này; `PreCompact` chạy `scripts/card_hook.py` — lời dặn cho bản tóm tắt nén khi phiên đã gắn sprint, SPR-41), mỗi hook dạng `command` + `args` (`python` chạy thẳng, không qua `sh` hay Git Bash): `SessionStart` và `UserPromptExpansion` chạy `scripts/agile_hook.py`; `PreToolUse` (`Bash|PowerShell` và `Write|Edit|MultiEdit|NotebookEdit`, không `onFailure`: thiếu `python` thì hook lỗi mở, đã đo) chạy `scripts/agile_guard.py` — guard chặn khi secure BẬT theo phiên (7 mục) hoặc trạng thái hỏng (13 mục); agile BẬT hoặc always không tự bật rào. Đã đo ở sprint này (Windows, claude 2.1.325): dạng `args` chạy khi PATH không có `sh`, tiến trình cha là `claude.exe`, mốc khởi động 143 ms; máy Windows không có Git là **Chưa chạy**. Cần lệnh tên `python` trên PATH: trên macOS/Linux chỉ có `python3` thì **Chưa chạy** (chưa đo), hook sẽ không khởi động được; lối dự phòng dạng chuỗi là launcher `scripts/agile-hook.sh` (`sh "${CLAUDE_PLUGIN_ROOT}/scripts/agile-hook.sh" --format claude`, thử `python3`/`python`/`py -3`; trên Windows cần Git Bash, chậm hơn khoảng 40 ms) — Đức chọn dùng thay thế hay không, file vẫn nằm trong repo nhưng không được gọi. Chi tiết luật: [method/agile.md](../../method/agile.md), [hooks/hooks.json](../../hooks/hooks.json), [scripts/README.md](../../scripts/README.md).
**Hook ép model theo vai (`tier_hook.py`).** `PreToolUse` `Agent|Task` chỉ làm việc khi agile **bật**; agile tắt thì thoát 0, không ghi gì. Khi bật, subagent chung (`general-purpose`, `Explore`, `Plan`) phải mở đầu brief bằng thẻ `[AAT role=<vai>]` (hoặc `[AAT role=direct]` cho việc làm thẳng); hook đọc thẻ, tra tier của vai trong bảng tier rồi ép model và ghi một dòng biên nhận vào `tier-receipts.jsonl` (thư mục của sprint mà thẻ khai `sprint=SPR-NN` và sprint đó đang mở; không khai thì `.tmp/` đã bị git bỏ qua, `sprint` để trống — không gắn vào sprint mở mới nhất). Khi subagent xong, hook `SubagentStop` (cùng script) đọc model thật từ bản ghi hội thoại của subagent (`message.model`) và ghi thêm một dòng cạnh dòng giao việc, nối bằng `tool_use_id`: `verified` khi khớp model đã ép, `mismatch` khi lệch, `unknown` khi không đọc được. Biên nhận không chứa prompt. Không có biến môi trường nào thì chạy **chế độ riêng**: cần bảng tier của máy; chưa có thì lượt vai lõi bị chặn `tiers_file_missing` kèm lệnh sửa: chạy `python scripts/tier_setup.py` một lần (tạo bảng từ `tiers/tiers.defaults.json`, không ghi đè bảng đã có). Có `AGENT_AGILE_TIER_SNAPSHOT` thì chạy chế độ OpcOS. Lối thoát luôn có: thêm thẻ, `role=direct`, hoặc `/agent-agile-team:agile stop`. Chỉ Claude Code được ép; Codex và Antigravity vẫn "luật + kiểm sau". Cần lệnh tên `python` trên PATH (macOS/Linux chỉ có `python3`: **Chưa chạy**, hook sẽ không khởi động). **Model tier 4 mặc định (Claude) là `claude-fable-5-2`, gửi cho công cụ Agent bằng alias `fable`: alias này chỉ đã đo ngày 22/11/2026 ở Claude Code 2.1.325, trên gói có Fable.** Bản Claude Code khác hoặc gói không có Fable mà công cụ Agent từ chối alias thì sửa ô tier 4 của Claude trong bảng tier (`tiers.json` của máy, tạo bởi `tier_setup.py`) thành `claude-opus-5-5`, hoặc khai alias qua `AGENT_AGILE_MODEL_ALIASES`; hook không tự hạ model. Lời chặn `model_unmappable` ghi kèm nguồn bảng tier (đường bản chụp, `revision`, giờ sinh, file tiers đầu vào; hoặc đường bảng riêng) để thấy ngay bảng nào sinh ra model lạ. **Lời người dùng nêu model đè tier (SPR-40).** Khi chính bạn gõ trong chat vai nào dùng model gì («Sonnet làm, Opus giám sát, Fable chốt cổng», hoặc dạng chắc chắn `tech-reviewer=opus`), hook `UserPromptSubmit` ghi các model bạn nêu (tên họ như «Fable» quy ra bản mới nhất trong bảng alias, hôm nay `claude-fable-5-2`; bản không có trong bảng thì báo `model_unmappable`) và nhắc agent nhắc lại toàn bộ vai → model → số bản để bạn xác nhận. Agent khai `[AAT role=<vai> model=<alias>]` (chạy sprint thêm `sprint=SPR-NN`; phiên con thêm `scope=<mã phạm vi> sprint=SPR-NN` — phiên con chỉ đọc được phạm vi đã gắn sprint, đúng sprint đó); tên model chỉ được tính khi là **lời giao việc** (dạng `vai=model`, hoặc có động từ giao «dùng/cho/giao/để … Opus» hay việc đi kèm «Opus giám sát», «Sonnet làm»; câu than «hôm qua opus làm sai», câu phủ định «đừng dùng Opus», câu hỏi «sao lại về tier?» và tin có thẻ chuyển tiếp như `<task-notification>` không tính); hook chỉ nhận model nằm trong số bạn đã gõ và chỉ khi agent khai bằng thẻ (`model` điền sẵn trong lời gọi không khoá được vai), khoá vai đó, lần sau tự điền; khai lệch thì chặn `user_model_mismatch`, chưa khai thì chặn `user_model_unassigned` để agent hỏi lại bạn; bạn không phản hồi thì agent khai `model=tier reason=no_reply` (chỉ cho vai chưa khoá, bạn được báo). Không nêu model thì mọi thứ theo tier như cũ; agent tự điền model khi bạn không nêu vẫn bị đưa về tier. Phạm vi kết thúc khi sprint đã gắn đóng, khi bạn giao yêu cầu mới có model (việc không gắn sprint), khi bạn gõ «về tier»/«bỏ đè model», hoặc 7 ngày không dùng. Giới hạn: agile TẮT thì chỉ ghi và nhắc, không ép; vai chạy ngay trong phiên chính hoặc qua Codex/Antigravity không ép được; máy không sandbox nên agent cố tình vẫn giả được tệp phạm vi (biên nhận ghi `model_source` và câu trích ≤ 60 ký tự để soát); phiên con app desktop nhận biết qua biến `CLAUDE_CODE_CHILD_SESSION` chưa có tài liệu chính thức.

Codex và Antigravity chưa có hook này: xem [method/agile.md](../../method/agile.md).

**Lệnh mục tiêu.** `/agent-agile-team:agile-goal` (kèm `SPR-NN` nếu cần) in sẵn khối `/goal` để chạy tiếp sprint đang mở; lệnh chỉ in, người dùng phải gửi khối đó trong chat. Dừng agile dùng `/agile stop` (thay cho câu dừng và lệnh dừng riêng của bản 0.11.0).

## 3. Kiểm, cập nhật, gỡ

- **Kiểm:** mở phiên **mới**, hỏi agent "luật lõi agent-agile-team nói gì về hai cổng?" — trả lời đúng là luật
  đã nạp; gõ `/agent-agile-team:` để thấy danh sách skill. Trong thư mục repo:
  `python scripts/check.py --self` (macOS: `python3`) phải ra `Đạt`.
- **Cập nhật:** `git pull --ff-only` trong bản clone, rồi
  `claude plugin marketplace update agent-agile-team` và
  `claude plugin update agent-agile-team@agent-agile-team`.
- **Gỡ:** `claude plugin uninstall agent-agile-team@agent-agile-team`, rồi bỏ dòng `@import` ở mục 1 (hỏi người
  dùng trước). Gỡ không xoá sổ gốc hay tài liệu sprint của dự án đã áp dụng.

## 4. Điểm cắm

Bảng tier, danh sách từ cấm, nơi lưu bài học, cầu gọi chéo: [`hosts/README.md`](../README.md) mục 2.

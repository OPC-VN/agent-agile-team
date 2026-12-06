# scripts/

Ba công cụ cho dự án áp dụng, chỉ dùng thư viện chuẩn Python (3.9+), chạy được trên Windows và macOS. Hợp
đồng đầy đủ (tập con YAML, khoá, tiêu đề, sổ gốc, cấu hình) ở [`templates/README.md`](../templates/README.md).

| Script | Việc |
|---|---|
| `init.py` | Dựng `.agile.json`, ba sổ gốc và khung sprint từ `templates/`; mặc định chạy thử, không ghi đè. `--locale vi\|en` (SPR-33): language of the machine-read labels of the files created, rendered from the Vietnamese templates by the shared `_labels.translate`; default is the repo `.agile.json` `locale`, then the user config, then `vi`. `locale: <value>` goes into every sprint document created when the locale is not `vi` or the flag is given (a plain Vietnamese run is byte-identical to before). A new `.agile.json` made together with `--locale` records it. On an existing sprint folder a conflicting `--locale` is refused (exit 2, nothing written) |
| `check.py` | Kiểm chuẩn tài liệu; `--self` kiểm lõi sạch và ngân sách `AGENTS.md` của chính repo |
| `index.py` | Sinh lại khối "Đang mở" ở đầu ba sổ gốc. SPR-33: reads the column names and open-status words of every shipped locale and writes the block in the locale of the registry itself (detected from its own headings and labels, not from the config; English columns, status words, empty sentence and notice for an English registry, unchanged output for a Vietnamese one) |
| `tier_hook.py` | Hook `PreToolUse` (công cụ `Agent` hoặc `Task`) của Claude (RQ-435 L2a): khi agile BẬT, đọc thẻ `[AAT role=<vai>]` hoặc tên agent, tra tier của vai và ép `model` của subagent; ghi biên nhận `tier-receipts.jsonl` (vào thư mục sprint chỉ khi thẻ khai `sprint=SPR-NN`, không thì `.tmp/`); ở `SubagentStop` ghi thêm model thật đọc từ bản ghi hội thoại subagent (`verified`/`mismatch`/`unknown`); agile TẮT thì thoát 0 không làm gì; đăng ký ở `hooks/hooks.json`. Cùng script chạy ở `UserPromptSubmit` (SPR-40): ghi model người dùng gõ (xem `user_model.py`); khi có phạm vi model của người dùng, vai theo đúng model người giao (khoá vai → model), chưa rõ thì chặn để agent hỏi lại |
| `user_model.py` | Phạm vi model của người dùng (SPR-40, RQ-156): nhận tên model trong lời người gõ (tên họ «Fable» → bản mới nhất trong bảng alias), lọc chữ không phải của người, không ghi ở phiên con/phiên qua cầu; tệp `user-model-<phiên>.json` trong thư mục trạng thái agile; khoá vai → model chỉ trong số model người đã gõ; hết hạn khi sprint đã gắn đóng, khi lời giao mới (phạm vi chưa gắn sprint), lời huỷ («về tier», «bỏ đè model»), `python scripts/user_model.py done --session-id <id>`, hoặc 7 ngày không dùng |
| `tier_resolve.py` | Bộ phân giải tier (Python, hai chế độ: OpcOS đọc snapshot, riêng đọc bảng của máy) dùng chung ca vàng `tests/fixtures/tier-golden/` với bộ Node; không chạy một mình |
| `tier_setup.py` | Tạo bảng tier của máy một lần ở chế độ riêng (`python scripts/tier_setup.py [--dry-run] [--json]`); không ghi đè bảng đã có, không chạy khi có `AGENT_AGILE_TIER_SNAPSHOT` |
| `agile_guard.py` | Hook `PreToolUse` của agile: từ chối lệnh shell thuộc danh sách loại khi secure BẬT hoặc trạng thái hỏng (trạng thái ngoài dự án; không còn file dấu); đã đăng ký cho Claude qua `hooks/hooks.json`, Codex và Antigravity chưa (mục "Rào máy agile") |
| `_agile_rules.py` | Rào agile gom một chỗ (SPR-16): hằng `AGILE_*`/`DELEGATION_*`, `FENCE_FILES`, `FLOOR_ZONES`/`FLOOR_FILES`, `zone_spans`, hàm `agile_problem(block)` mà `check.py` gọi; guard và `check` nhập từ đây, guard không nhập `check`; không chạy trực tiếp |
| `floor_check.py` | `python -X utf8 scripts/floor_check.py --base <ref> [--head <ref>] [--mode strict\|report] [--json] [--root <repo>]`: so vùng giữa mốc `san-cung`, vị trí mốc và nội dung `FLOOR_FILES` của head với base; thoát 0 đạt / `bootstrap` / `report`, 1 vi phạm ở `strict`, 2 lỗi dùng. Bước CI `Floor vs base` giải `git archive <base> scripts` ra thư mục tạm rồi chạy **bản của base** (khe hở workflow-từ-head: xem `.github/workflows/verify.yml`; tới SPR-17 đây là rào hành vi có kiểm) |
| `locale_cli.py` | Locale status and settings (SPR-33): `status [--root DIR] [--locale L] [--sprint-file FILE] [--non-interactive] [--json]` resolves the locale (explicit flag, sprint front matter, repo `.agile.json`, user config, default `vi`) and reports `ask_needed`; `set --scope user\|repo --locale L` stores it. The user config is `user-config.json` in the agile state directory (`AGENT_AGILE_STATE_DIR` applies). Writes are atomic; for `status` and `set --scope user` a non-interactive run (`--non-interactive`, `CI` or `AGENT_AGILE_NONINTERACTIVE` set) never asks and writes nothing (`set --scope repo` is a deliberate choice and writes in any session). `status` walks up from `--root` to the nearest `.agile.json` without stopping at `.git` (read-only; it only affects the resolved locale), while `set --scope repo` stops at the first folder with `.git` (a file counts too, as in a worktree) and refuses outside the repository Exit 0 ok / 1 I/O failure / 2 bad usage |
| `_card.py` | Bộ đọc thẻ trạng thái cho `check.py`: khối giữa hai mốc `agile:card`, năm mục qua nhãn locale, độ tươi so mã + chữ cái phương án của ô `DN` (không so thời gian), trần 3.396 ký tự; không chạy trực tiếp |
| `measure_tokens.py` | Đo effective token có trọng số cache của một phiên (SPR-41, chỉ đọc): `python scripts/measure_tokens.py --harness claude --session <transcript.jsonl> [--prices <json có ngày>] [--injected-log <log>] [--json]`; gom usage theo message id, bỏ `<synthetic>`, cộng subagent, cửa sổ từ lần nén thứ nhất; khối bơm là cột riêng, không trừ; chỉ in số, không in nội dung tin; thoát 2 khi đầu vào hỏng. `--injected-log` chỉ để tái hiện số đo SPR-41 (log do hook nạp thẻ ghi, hook đó đã gỡ) |
| `_labels.py` | Label tables loader (`labels/vi.json`, `labels/en.json`), matchers, `translate()` and `resolve_locale()` (SPR-33); not run directly |
| `_common.py` | Thư viện chung: đọc frontmatter tập con YAML, che mã trong Markdown, đọc `.agile.json`; không chạy trực tiếp |

## Locale and label tables (SPR-33)

Documents keep one language per sprint. `labels/<code>.json` (shipped: `vi`, `en`) maps an immutable English key
(for example `heading.plain_summary`) to the text a document shows in that locale; `_labels.py` loads the tables,
and `check.py`, `index.py` and `init.py` match and write labels through it, so a label of any shipped locale is
recognised (a mixed-language document is noted by `locale-label-mixed`, not rejected).

**Locale layers, first hit wins:** `--locale` at sprint open, then the sprint front matter `locale` (frozen at
open), then the repo `.agile.json` key `locale`, then the user config key `locale`, then `vi`. A document with no
`locale` key resolves to `vi`. Inspect it with `locale_cli.py status`; store it with `locale_cli.py set --scope user|repo`.

**Ask once:** `status` reports `ask_needed: true` only when the resolution falls to the default, that is when no layer 1 to 4 holds a valid locale (a layer with an invalid value counts as holding none), `locale_asked` is
not recorded and the session is interactive; answering (or proceeding without an answer) runs `set --scope user`,
which writes `locale_asked: true` (no answer stores `vi`), so the question is never asked a second time. A
non-interactive run (`CI` or `AGENT_AGILE_NONINTERACTIVE` set) returns the resolved locale with `ask_needed: false`
and records nothing. The script side is done; the skill text that makes an agent ask (step 6 of `skills/agile/SKILL.md`) was applied after the owner's approval on 16/11 (commit `7949864`) and pressure-tested (GREEN 17/18 strict, 18/18 only on a lenient reading of one case, n = 2).

**Adding a third locale:** add `labels/<code>.json` with exactly the same keys as `vi.json` (list-valued keys keep
the same number of alternates, in the same positions) (the shipped list is the set of files in `labels/`), then run
`tests/test_labels.py` and `tests/test_locale_parity.py` (the parity suite builds a twin per shipped locale from the
Vietnamese originals and compares findings). Hand-written golden fixtures for the new locale go in `tests/fixtures/<code>/`.

## Cách chạy

```text
python scripts/init.py <gốc-dự-án>                     # chạy thử: in "+ tạo / ~ sửa / = giữ", không ghi
python scripts/init.py <gốc-dự-án> --apply             # ghi .agile.json + REQUESTS, SPRINTS, SPECS
python scripts/init.py <gốc-dự-án> --apply --sprint <slug> (--title "<mục tiêu>" | --title-file <file>) [--tiny]
       [--size tiny|small|medium|large] [--risk normal|high] [--risk-tags a,b] [--request RQ-NNN] [--feature FS-NNN]
       [--date YYYY-MM-DD] [--locale vi|en]
python scripts/check.py <file.md|.agile.json|thư-mục> [...] [--include-evidence] [--by-dir]   # thư mục: quét đệ quy *.md và mọi .agile.json
python scripts/check.py <thư-mục-pilot> --routing-manifest <manifest.json>
python scripts/check.py --self [--root <repo>]
python scripts/index.py <gốc-dự-án> [--check]          # --check: không ghi, thoát 1 nếu sổ chưa cập nhật
```

**Tiêu đề có dấu tiếng Việt.** Các script đọc và ghi file bằng UTF-8, in ra console bằng UTF-8, và nhận tham số
dạng Unicode của Windows — dấu không mất trong script. Nếu shell gọi (một số cầu Git Bash / `cmd` với code page
cũ) đã làm mất dấu trước khi tới Python thì script không khôi phục được: dùng `--title-file <file UTF-8>`, hoặc
chạy `python -X utf8 scripts/init.py …` từ PowerShell. `init` cảnh báo ra stderr khi tiêu đề có ký tự thay thế
U+FFFD hoặc `?` kẹp giữa hai chữ (`c?ch`); câu hỏi hợp lệ như "Có nên cache?" không bị cảnh báo.

Dòng sprint đầu tiên `init` ghi vào SPRINTS thay luôn comment dòng ví dụ của mẫu (mẫu dặn xoá khi ghi dòng thật).

**Quét thư mục không tính `evidence/`.** Khi `check.py` quét một **thư mục**, nó bỏ qua thư mục con tên `evidence`
**nằm cạnh tài liệu sprint** — tức thư mục cha trực tiếp của `evidence/` có file `SPEC.md`, `PLAN.md`, `PROGRESS.md`,
`REPORT.md` hoặc `SPRINT.md` (so đúng hoa/thường trên mọi hệ điều hành). Hồ sơ kèm (log, dossier, ghi chú) ở đó không phải tài liệu sprint, nên số phát hiện
của một thư mục sprint bằng tổng số phát hiện của các file `.md` ngoài `evidence/`. Quy tắc áp cho cả `*.md` và `.agile.json` dưới `evidence/`.
Thư mục `evidence` ở chỗ khác (cha không có tài liệu sprint) là tài liệu thật của dự án và vẫn được quét. Cờ
`--include-evidence` quét lại cả `evidence/` cạnh tài liệu sprint (hành vi cũ). Đường file truyền đích danh, hoặc
chính thư mục `evidence/` truyền làm gốc quét, luôn được kiểm, có cờ hay không. `--self` không đổi và không nhận cờ này.
`--by-dir` in thêm, sau dòng tổng, số phát hiện theo từng thư mục chứa file (chỉ thư mục có phát hiện); không đổi mức luật hay mã thoát. Dùng để tách nguồn khi quét hồ sơ cũ.

## Rào máy agile

`python scripts/agile_guard.py --format {claude,codex,antigravity}` đọc sự kiện `PreToolUse` ở stdin. Thiết kế: [`method/agile.md`](../method/agile.md) mục 5; test: `tests/test_agile_guard.py`. **Đã đăng ký cho Claude** qua `hooks/hooks.json`. **Codex và Antigravity chưa đăng ký**: đăng ký là sửa cấu hình harness (hỏi người dùng đủ 5 ý trước); Codex còn cần **người dùng** trust hook qua `/hooks`.

- **Kích hoạt theo secure:** `secure` BẬT theo `session_id` sự kiện chặn 7 mục; trạng thái hỏng hoặc không nạp được lớp trạng thái chặn 13 mục. `guard_must_stay_active` đúng khi secure BẬT hoặc trạng thái hỏng. Agile và `always` không tự bật rào; secure TẮT và trạng thái lành thì rào ngủ, kể cả chống sửa công tắc. Phiên con thiếu file phiên cũng ngủ; xem giới hạn ở `method/agile.md` mục 5.1.
- **Bật và lệnh shell khớp mẫu** của mục đang bật → chặn trước khi chạy: Claude/Codex thoát 2, stderr `agile: '<mục loại>' cần người dùng nói trong chat — lệnh không chạy`; Antigravity thoát 0, stdout JSON `{"decision": "deny", "reason": …}`. Trạng thái lành chặn bảy mục `OPEN_ALWAYS_BLOCKED`.
- **Mẫu có sẵn:** chỉ `irreversible_delete`: xoá đệ quy ngoài `.tmp/`, mọi lệnh xoá có đích thuộc `.git`, `find -delete`/`-exec rm`, `Get-ChildItem -Recurse | Remove-Item`, `[IO.Directory]::Delete(…,$true)`, `robocopy … /MIR`, `busybox rm`, chuỗi `mv`/`robocopy`/`cp -r` vào `.tmp/` rồi xoá, `git worktree remove --force`, và các lệnh git phá hoàn tác (`reflog expire`, `gc --prune=now`, `update-ref -d`, `push` xoá hay ép, `branch -D`). Lệnh git khác (đẩy thường, tag, gộp, `commit`, `reset`, `stash`, `clean`) không bị hook chặn; sáu mục luôn chặn còn lại (`secret`, `auth`, `rules_unlisted`, `user_soul`, `license`, `network_fetch`) là rào hành vi (không có mẫu). Tên mục lấy từ `_agile_rules.AGILE_EXCLUSIONS` (một nguồn; `tests/test_agile_guard.py` ghim đúng 13 mục bằng danh sách viết tay). Công cụ shell: Claude `Bash`/`PowerShell`, Codex `shell`/`Bash`/`exec_command`, Antigravity `run_command`; khoá lệnh `tool_input.command`/`cmd`, `toolCall.args.CommandLine`.
- **Chống phá công tắc** (khi rào đang bật; lý do `agile: công tắc agile là rào — chỉ người dùng gõ /agile stop mới tắt được (hoặc người dùng gõ /agent-agile-team:agile secure off); lệnh không chạy`): chặn lệnh shell hay công cụ ghi file (`Write`, `Edit`, `MultiEdit`, `NotebookEdit` của Claude; `apply_patch` của Codex; `write_to_file`, `replace_file_content`, `multi_replace_file_content` của Antigravity) mà (a) đích là thư mục trạng thái (mặc định của nền tảng hay `AGENT_AGILE_STATE_DIR`; đường tương đối, `..`, dạng biến môi trường `$X`/`${X}`/`$env:X`/`%X%`/`~`, liên kết hay junction) hay `repo-*.json`/`session-*.json` trong đó; (b) chạy `agile_state.py` với `on|off|stop|always|manual|secure|secure_on|secure_off` hay chạy `agile_hook.py`; (c) `import agile_state`/`agile_hook` trong `python -c`/heredoc/văn bản lệnh; (d) đặt hay export `AGENT_AGILE_STATE_DIR`/`CLAUDE_PROJECT_DIR`. Lệnh chỉ-đọc (`cat`, `ls`, `grep`…) và `agile_state.py status|get` qua. **Nói thẳng: đây là so khớp chuỗi, lách được bằng gián tiếp (`python -c` ghép tên, viết script rồi chạy sau); là sàn chống tai nạn, không phải bằng chứng an ninh.** Người dùng tắt rào bằng `/agile secure off` hoặc `/agile stop` do người dùng gõ (hook `UserPromptExpansion` ghi trạng thái, không phải tác tử); lối `--clear` cũ đã bỏ (`--format` bắt buộc).
- **Giới hạn đã biết:** mẫu là danh sách đóng, tách lệnh thô theo `&&`, `||`, `;`, `|`, `&`, xuống dòng (chặn nhầm `git commit -m "a && git push"`). Thư mục lệnh = `tool_input.workdir`/`cwd`, `toolCall.args.Cwd`, rồi `cwd` phiên. Đã có thao tác đổi thư mục (`cd`, `chdir`, `pushd`, `popd`, `Set-Location`, `sl`, `Push-Location`, `Pop-Location`, `env -C`/`--chdir` và `sudo -D`/`--chdir` mọi dạng kể cả viết dính) trong lệnh ghép thì đường tương đối không còn được giải, ngoại lệ dọn `.tmp/` tắt (đóng an toàn; đường trạng thái so theo tên file); hook không tính đường đi. Ngoại lệ dọn `.tmp/` chỉ áp với `.tmp/` của repo chứa thư mục lệnh hay thư mục phiên. Tiền tố `timeout`, `env`, `sudo`, `nice`, `xargs`… được bỏ cùng đối số. Hook chỉ mở lớp `bash -c`/`pwsh -Command`/`cmd /c` trực tiếp, tối đa 3 lớp (sâu hơn thì chặn); Codex `write_stdin` không được xét; đối thủ cố ý lách được (biến môi trường như `export GIT_DIR=…; git merge`, script, alias git, `python -c`, `env -S'…'` viết dính, tiền tố chưa liệt kê như `doas`, `ionice`, `flock`, `watch`, lệnh ghép tạo liên kết rồi xoá). Ngoại lệ dọn `.tmp/` và phần không chặn được: `method/agile.md` mục 5.1. Lưới an toàn, không phải ranh giới bảo mật.
- **Đóng khi lỗi:** rào đang bật (hay không xác định được) mà JSON hỏng hay hook gặp ngoại lệ → chặn (JSON hỏng vẫn vớt `session_id`/`agent_id`/`cwd` bằng biểu thức chính quy để xác định công tắc); secure tắt và trạng thái lành thì ngoại lệ không chặn việc của người dùng.
- **Cụm cờ, nối dòng, eval, ống vào shell:** cụm cờ ngắn kết thúc bằng cờ nhận giá trị (`sudo -Hu deploy`, `env -iu HOME`, `xargs -tI {}`) bỏ cả giá trị; `git \` (hay dấu huyền) + xuống dòng được nối trước khi tách lệnh; `eval …`, `iex`, `Invoke-Expression`, `bash <<< "…"` và `… | bash|sh|pwsh|iex` xét chuỗi như lệnh lồng. Thân heredoc đưa vào trình không phải shell (`python -`, `node -`, `cat >`) là dữ liệu, không phân tích (trừ luật (c) ở trên); đưa vào `bash`/`sh`/`pwsh`/`eval` thì vẫn xét như lệnh lồng. Chỉ nhận `<<`/`<<-` nằm ngoài nháy và ngoài comment `#`; dòng kết thúc phải khớp đúng nhãn. Nhãn không nháy (`<<X`) thì `$(…)` và dấu huyền trong thân được trích ra phân tích; nhãn có nháy thì bỏ hẳn thân. Không phân tích chuỗi chương trình tuỳ ý (`awk 'BEGIN{system(…)}'`, `perl -e`, `ruby -e`, `node -e`, `python -c`): giới hạn đã biết. Không bắt được thư mục tổ tiên của cây (xoá cả thư mục cha của repo).
- **Launcher `scripts/agile-hook.sh`** (POSIX sh, không cần Python; SPR-32: `hooks/hooks.json` KHÔNG còn gọi nó, file giữ lại làm lối dự phòng dạng chuỗi lệnh cho máy chỉ có `python3`): đọc sự kiện ở stdin một lần, rồi gọi thẳng `agile_guard.py "$@"` bằng `python3`, `python`, `py -3` theo thứ tự (bỏ qua stub của Microsoft Store). Guard trả 0 hoặc 2 thì trả nguyên mã. **Giới hạn đã ghi:** guard vắng, Python không có, hoặc mọi ứng viên trả mã khác (lỗi cú pháp, import hỏng, traceback) thì launcher KHÔNG tự phán đoán công tắc (trạng thái nằm trong JSON ngoài dự án mà `sh` thuần không đọc được): in cảnh báo rõ ở stderr rằng rào máy agile KHÔNG hoạt động lần này rồi thoát 0. Không có Python dùng được thì không có rào máy; luật chữ vẫn áp. Guard luôn là `agile_guard.py` cạnh chính launcher; không có biến môi trường nào đổi đường tới guard.
- Gỡ lỗi: `AGILE_GUARD_DEBUG=1` in traceback ra stderr.

## Mã thoát

| Script | 0 | 1 | 2 |
|---|---|---|---|
| `init.py` | xong (hoặc chạy thử xong) | — | lỗi đầu vào: tham số sai (gồm ký tự điều khiển trong `--title`, `--title` cùng `--title-file`, `--title-file` không đọc được dạng UTF-8), `.agile.json` hỏng hoặc sai hình, đích ghi nằm ngoài gốc dự án và `artifact_root`, sổ thiếu `next_id` |
| `check.py` | Đạt: không có Chặn / Phải sửa (Nên sửa, Ghi chú vẫn in) | Không đạt: có Chặn hoặc Phải sửa | lỗi đầu vào: đường dẫn không có, file không đọc được, frontmatter ngoài tập con, `.agile.json` không phải JSON |
| `index.py` | đã cập nhật hoặc không đổi | `--check` thấy sổ chưa cập nhật | lỗi đầu vào: thiếu hoặc sai hình `.agile.json`, sổ ngoài gốc dự án, thiếu sổ, dấu mốc sai, frontmatter spec sống hỏng, sổ hoặc spec sống không phải UTF-8 |

Mỗi phát hiện của `check` in một dòng `đường-dẫn:dòng: <mức> [<mã luật>] <mô tả>`; dòng cuối là tóm tắt số
file, số phát hiện theo mức và kết luận. `init` và `index` khi ghi lại một file có sẵn giữ nguyên BOM và kiểu
xuống dòng (LF/CRLF) của file đó; file mới ghi UTF-8 không BOM, LF.

## Biến môi trường

| Biến | Dùng bởi | Ý nghĩa |
|---|---|---|
| `AGENT_AGILE_TIERS` | `init.py` | Đường tới bảng tier → model ngoài repo ([`tiers/README.md`](../tiers/README.md) mục 2). Chưa đặt hoặc trỏ file không có → `init --sprint` in cảnh báo ra stderr (mã thoát không đổi), để Analyst xin chỉ định tier trong chat trước khi cần review PLAN |
| `AGENT_AGILE_DENYLIST` | `check.py --self` | Đường tới danh sách từ cấm **ngoài repo** (hợp đồng ở [`tests/README.md`](../tests/README.md)). Thiếu, không đọc được hoặc rỗng → in `WARNING NOT_CONFIGURED` ra stderr, luật `leak-denylist` **Chưa chạy** (không tính là Đạt); mã thoát không vì thế mà đổi |
| `AGENT_AGILE_LEDGER` | `check.py` | Mẫu đường file sổ tập trung của máy, chứa `{project}` (ví dụ `<kho-sổ>/{project}.md`; `~` đầu đường được mở rộng). **Chỉ dự án khai `ledger.project` trong `.agile.json` mới dùng**; không khai thì biến bị bỏ qua. Khai mà chưa đặt → Ghi chú `ledger-unconfigured`; thiếu `{project}` → `config-invalid` |

## Luật của `check`

Mức theo thang chung `method/severity.md`. Luật tài liệu chỉ áp cho file có khoá `doc` hợp lệ; ba luật chung
về mã (`id-bare-single-letter`, `id-unknown-prefix`, `old-scale-label`) áp cho mọi file `.md` được quét. Mã
trong code span, khối code, comment HTML và đích của liên kết không bị xét. Truyền thẳng `.agile.json` thì chỉ
chạy các luật `config-*` cho file đó.

**Routing pilot:** hồ sơ có marker HTML `routing-evidence:v1` phải đặt ngay trước một khối JSON fenced. Mỗi
khối là một record schema 1 theo `evals/task-routing/run.schema.json`; checker kiểm shape, unknown có lý do,
nguồn actual, override độc lập, notice trước dispatch và ba vòng sửa. `--routing-manifest` đối chiếu các
record đã quét với danh sách task/document/classification/assignment/attempt do QA khóa riêng; cùng assignment
phải khớp work item, cấu hình, notice và pin đã duyệt còn hiệu lực. Tổng vòng sửa phải giữ qua handoff khi
root cause, lịch sử assignment và thứ tự thời gian đủ bằng chứng; thiếu những nguồn đó là chưa kiểm được.
Trong cùng assignment, chênh lệch local cycle và tổng phải bằng nhau; `repair_rounds` khi hai đầu đã biết
cũng phải có cùng chênh lệch. Vòng ba thất bại, còn regression hoặc đã handoff giữ trạng thái dừng qua
các observation sau: muốn sửa tiếp phải có assignment receiver mới với lịch sử và tổng được giữ.
Observation/review/lỗi quyền không tiêu thêm vòng có thể giữ nguyên bộ đếm khác 0; không reset lịch sử.
Checker đối chiếu số tự khai, không chứng minh hypothesis, thay đổi và cùng oracle đã thực sự chạy.
Manifest thiếu hoặc source coverage chưa reconcile làm pilot Không đạt. Không có manifest và marker thì hồ sơ cũ giữ cách kiểm
trước đây. Checker chỉ đọc file Markdown được chỉ định và manifest, không mở ref nằm trong record hay ledger.
`effort_source` mô tả quyết định chọn effort, không chứng minh `effort_actual` đã được runtime quan sát. Khi
chưa có telemetry nguồn độc lập, record phải giữ `effort_actual: null` cùng `unknown_reasons` tương ứng;
QA/oracle đối chiếu nguồn này trước khi báo actual effort. Checker hiện chỉ kiểm hình dạng của field đó.

**Code span:** được ngắt qua nhiều dòng trong cùng một đoạn văn, nhưng `check` chỉ nối khi dòng mở và dòng đóng
đều lẻ số dấu huyền (dòng tự cân thì coi dấu huyền lẻ ở dòng trên là chữ thường). Code span **không lồng**: một
lệnh chứa dấu huyền (`git commit -m "…"` nhắc mã, JSON inline, dấu thoát PowerShell) phải bọc ngoài bằng **hai**
dấu huyền. Mã bị bắt có dấu huyền sát bên thì phát hiện kèm gợi ý "code span lồng nhau hoặc ngắt dòng?".

| Mã luật | Mức | Bắt gì |
|---|---|---|
| `frontmatter-syntax` | Chặn | Frontmatter ngoài tập con YAML, kèm dòng — lỗi đầu vào, thoát 2 |
| `frontmatter-missing` | Phải sửa | File tên chuẩn (`SPEC.md`, `PLAN.md`, `PROGRESS.md`, `REPORT.md`, `SPRINT.md`, ba sổ) không có frontmatter |
| `frontmatter-key-missing` | Phải sửa | Thiếu khoá bắt buộc theo loại tài liệu (`templates/README.md` mục 3); file tên chuẩn có frontmatter mà thiếu `doc` |
| `frontmatter-key-unknown` | Ghi chú | Khoá ngoài bảng khoá của hợp đồng |
| `locale-invalid` | Phải sửa | Khoá `locale` khai giá trị không thuộc các ngôn ngữ đã phát hành (`vi`, `en`); chỉ xét tài liệu có khoá `locale` |
| `locale-differs` | Nên sửa | Tài liệu cùng một thư mục sprint khai `locale` khác nhau (tài liệu đầu theo tên file là chuẩn); chỉ xét tài liệu có khoá `locale` |
| `locale-label-mixed` | Ghi chú | Tài liệu khai `locale` có nhãn máy đọc (tiêu đề, đầu cột, nhãn in đậm) chỉ thuộc ngôn ngữ kia; nhãn giống nhau ở hai ngôn ngữ không tính; chỉ xét tài liệu có khoá `locale` |
| `frontmatter-value` | Phải sửa | Giá trị sai miền (`status`, `size`, `risk`, ngày, mã `RQ-`/`FS-`/`SPR-` kể cả độ rộng theo `id_width` của `.agile.json` gần nhất, `id`, `next_id`, `links`, `review_round`) hoặc mâu thuẫn (`risk: high` mà không `large`, `risk_tags` khác rỗng mà không `high`) |
| `doc-unknown` | Ghi chú | Có khoá `doc` nhưng không thuộc loại đã biết — chỉ áp luật chung |
| `heading-missing` | Phải sửa | Thiếu tiêu đề cấp 2 bắt buộc theo loại tài liệu (SPEC cỡ vừa trở lên thiếu "Truy vết" cũng báo); `SPRINT.md` cỡ rất nhỏ (hoặc chưa rõ cỡ) nhận hai phần "Kế hoạch" · "Kết quả" hoặc bốn phần cũ — bốn phần chỉ được suy ra khi có tiêu đề **bắt đầu** bằng SPEC, PLAN hay PROGRESS (sau số thứ tự); cỡ nhỏ trở lên luôn cần bốn phần |
| `sprint-size-mismatch` | Phải sửa | Tài liệu không khớp bậc việc: `SPRINT.md` ở cỡ vừa/lớn (dùng bốn file); hoặc cỡ rất nhỏ mà dựng bốn file SPEC · PLAN · PROGRESS · REPORT (báo một lần cho mỗi thư mục). Thiếu khoá `size` thì do `frontmatter-key-missing` báo, không báo đúp ([`method/sizing.md`](../method/sizing.md)) |
| `conclusion-missing` | Phải sửa | Tài liệu sprint hoặc spec sống thiếu dòng `> **Kết luận:**` trước tiêu đề cấp 2 đầu tiên |
| `id-bare-single-letter` | Phải sửa | Mã một chữ cái + số (`P1`, `D3`) ngoài dấu code; trừ tier `T1`/`T2`/`T3` |
| `id-unknown-prefix` | Phải sửa | Mục được định nghĩa bằng tiền tố hai chữ cái ngoài bảng mã (`YC2`); không áp cho `skills/*/tests/` |
| `id-wrong-doc` | Phải sửa | Mục định nghĩa bằng tiền tố của tài liệu khác (`BR1` trong PLAN) |
| `id-list-lead` | Ghi chú | Bảng có cột đầu "Mã" mà dòng không trống ngay trên (bỏ qua comment) không có chữ in đậm — thiếu câu dẫn "tài liệu + nghĩa của mã" (`templates/README.md` mục 5); khối "Đang mở" do `index` sinh được miễn |
| `xref-missing` | Phải sửa | Một mã được viết ra (ngoài code span, khối code, comment, đích liên kết) nhưng tài liệu **giữ** tiền tố của nó chưa định nghĩa mã ấy. Nơi giữ mã: `US` `FR` `SC` `CQ` ở SPEC; `TK` `RK` `DN` ở PLAN; `BR` ở PROGRESS; `VR` `RF` `LN` `CO` ở REPORT; `SPRINT.md` giữ mọi mã của mình, spec sống giữ mã SPEC, tài liệu khác tìm nơi giữ qua `links`. "Đã định nghĩa" = tiêu đề, mục danh sách in đậm, hoặc hàng bảng (cột đầu "Mã") mở đầu bằng chính mã đó; khoảng `SC1–SC3` được khai triển. Sổ gốc không chịu luật này |
| `xref-unresolved` | Ghi chú | Không tìm được tài liệu sở hữu qua `links` để đối chiếu |
| `task-without-trace` | Phải sửa | Mỗi việc `TK` (định nghĩa bằng tiêu đề hoặc mục danh sách in đậm, không phải hàng bảng) phải có chính dòng định nghĩa nhắc `FR` hoặc `SC`, không thì báo; áp cho PLAN và `SPRINT.md`. Việc con (`TK2.3`) không nhắc được kế thừa nếu có việc cha hoặc tổ tiên gần nhất đã định nghĩa; việc cha đó tự phải qua luật này, việc cấp đỉnh không nhắc thì báo |
| `task-order` | Phải sửa | `Đầu vào:` của `TK` trỏ `TK` số ≥ chính nó — số `TK` phải là thứ tự làm. Đọc mục `**Đầu vào:**` dưới tiêu đề `### TKn` (PLAN, `SPRINT.md`) tới `**Đầu ra:**` hoặc hết mục, bỏ phần từ cụm "chạy cùng được với"; dải `TKa–TKb` tính cả hai đầu; việc con (`TK3.1`) được trỏ việc cha (`TK3`) |
| `task-gap` | Ghi chú | Số `TK` cấp một của các tiêu đề `### TKn` không liền 1…N theo thứ tự xuất hiện (hụt số, đảo thứ tự, số đầu khác 1) |
| `plan-goal-block` | Ghi chú | Mục `## Mục tiêu` của PLAN thiếu một trong ba dòng nhãn của mẫu: `Mục tiêu sprint:` · `Kết quả mong muốn / xong khi:` · `Rủi ro cần chú ý:` |
| `plain-summary` | Nên sửa | SPEC/PLAN có `created` từ `PLAIN_SUMMARY_EFFECTIVE` (hằng ở `check.py`) mà thiếu mục `## Tóm tắt cho người không chuyên`, hoặc mục rỗng / còn nguyên chú thích mẫu. `created` thiếu hay không đọc được thì không báo; hồ sơ cũ không đổi; không áp cho `SPRINT.md` |
| `report-sc-without-vr` | Phải sửa | `SC` cấp đỉnh (không có dấu chấm) của SPEC không nằm trên dòng định nghĩa của `VR` nào; `VR` là hàng bảng cột đầu "Mã" mở bằng `VR`, mã trong khoảng `SC1–SC3` tính đủ. SPEC của REPORT tìm qua `links.spec`, `SPRINT.md` tự là SPEC. Không có miễn trừ (`bỏ`, `NOT_APPLICABLE` đều không cứu) và luật chỉ thấy có hàng `VR`, không xét kết quả Đạt |
| `report-fr-without-vr` | Phải sửa | Chỉ chạy cho REPORT, không chạy cho `SPRINT.md`. Mỗi `FR` của SPEC, gộp theo cấp đỉnh (`FR3.2` tính vào `FR3`), phải xuất hiện — hoặc có kịch bản con `FRn.m` xuất hiện — trên dòng định nghĩa của ít nhất một `VR`; vắng ở mọi `VR` thì báo, một lần cho mỗi `FR`. Miễn khi dòng định nghĩa ở SPEC mang trạng thái `bỏ` (dạng "(bỏ)" hoặc "— bỏ" cuối dòng), hoặc có `NOT_APPLICABLE` kèm lý do ở dòng đó hay ở một dòng REPORT nhắc tới `FR` ấy. Máy không xét từng kịch bản con |
| `self-review` | Chặn | Một nhãn agent vừa giữ vai thực thi vừa giữ vai kiểm định trong `roles` (`gate-delegate` là vai kiểm định, so với mọi vai thực thi; `advisor` không phải vai kiểm định, chỉ so với `analyst`/`architect`/`gate-delegate`; trùng `business-reviewer`/`tech-reviewer` là hợp lệ); hoặc `delegation.by` (người duyệt thay) trùng nhãn một vai thực thi trong `roles` cùng file, hoặc nhãn `delegation.by` giữ `advisor` |
| `qa-not-independent` | Phải sửa | Có `VR` mà `qa` trùng nhãn `implementer`/`architect` không ghi "tự kiểm, chưa độc lập"; hoặc có ghi mà `verdict: pass` |
| `vr-result-not-pass` | Nên sửa | Chỉ cho tài liệu có `created` trước `VR_RESULT_EFFECTIVE` hoặc không đọc được `created`. Chỉ khi `verdict` hoặc `gate_2` đúng chuỗi `pass`: dòng `VR` của bảng đã đăng ký (cột đầu `Mã`/`Code`) có ô ở cột Kết quả mở đầu bằng 'Chưa chạy'/'Not run', hoặc 'Không áp dụng'/'Not applicable'/`NOT_APPLICABLE` trơ trọi (sau chữ không còn chữ/số, và ô cuối dòng rỗng hoặc chính là ô Kết quả). Giới hạn: chỉ xét chữ đầu ô (chữ đến sau không bị bắt), chỉ bảng `VR` đã đăng ký, cột Kết quả là cột đầu tiên có tiêu đề khớp; không đổi mã thoát (Nên sửa) |
| `vr-result-not-pass-strict` | Phải sửa | Cùng điều kiện về kết quả như `vr-result-not-pass`, áp dụng cho tài liệu có `created` từ `VR_RESULT_EFFECTIVE` (2026-12-06). Phát hiện này làm mã thoát khác 0. Chạy thật rồi ghi kết quả, ghi lý do ở cột Bằng chứng khi Không áp dụng, hoặc hạ `verdict`/`gate_2` về `conditional_pass`. |
| `roles-invalid` | Phải sửa | `roles` sai hình: vai lạ (khoá vai thực thi gồm `researcher`; vai chuyên đề ngoài bốn chuyên đề `security-specialist`, `data-specialist`, `backend-specialist`, `frontend-specialist` = vai lạ), tier ngoài `T1`–`T3`, thiếu nhãn agent; `gate-delegate` và `advisor` tier khác `T1` |
| `gate-invalid` | Phải sửa | Cổng đã kết luận mà thiếu `*_at`/`*_quote`; `status: approved` khi `gate_1` chưa approved; REPORT `accepted` hoặc SPRINT `done` khi `gate_2` còn pending |
| `gate-delegation-invalid` | Phải sửa | Cổng `gate_N_mode: delegated` đã kết luận mà hồ sơ duyệt thay thiếu hoặc sai: khối `delegation` (tám khoá `grant`, `grant_at`, `scope`, `expires`, `by`, `tier`, `files`, `revoked_at` cùng năm khoá agile tuỳ chọn `level`, `program`, `channel`, `orchestrator`, `sessions_cap` — khoá ngoài mười ba khoá đó (kể cả `exclusions`, `mode` của bản cũ) cũng báo; luật agile **kích** khi `grant` bắt đầu `Bật autopilot` (không phân biệt hoa thường) hoặc khối có bất kỳ khoá agile (lời cấp thường trực mặc định mang `level: gate_1_2`), khi đã kích thì `level` (`gate_1`/`gate_1_2`/`program`) và `expires` bắt buộc và báo lời cấp thiếu mức/hạn, `program` thiếu tên hoặc `expires` không phải ngày, `scope` khác đúng tập cổng của `level` (`gate_1` → `[gate_1]`; `gate_1_2` → cả hai; `program` → cả hai khi `grant` có `cổng 1+2`, ngược lại `[gate_1]`), `channel` ngoài `chat`/`host_comment`, `sessions_cap` không phải số nguyên ≥1 hoặc `null`, `orchestrator` trùng `by`; hai lỗi cùng lúc chỉ báo lỗi đứng trước theo thứ tự đó, rồi mới tới các kiểm bên dưới; hồ sơ chỉ tám khoá cũ không đổi kết quả; khoá lạ cũng báo, kể cả khi cổng còn mở (`SPRINT.md` có khối chung cho hai cổng: một khoá lạ báo một lần, cổng thứ hai không báo lại khoá lạ đã báo); `grant`; `grant_at` không sau thời điểm cổng; `scope` chứa cổng; `expires` là `sprint_end` hoặc ngày chưa qua ngày cổng; `tier` = `T1`; `by` khác rỗng và khác `pending`; ở PLAN, REPORT, `SPRINT.md` (tài liệu có bản ghi duyệt thay) `by` phải giữ vai kiểm định (`business-reviewer`, `tech-reviewer`, `gate-delegate`, hoặc một chuyên đề trong danh sách đã liệt kê: `security-specialist`, `data-specialist`, `backend-specialist`, `frontend-specialist`) tier T1 trong `roles` của chính tài liệu — `roles` vắng, nhãn không có trong `roles`, hoặc vai kiểm định chỉ tier khác T1 đều báo; giữ nhiều vai kiểm định khác tier thì đủ một vai T1; SPEC không đòi (Cổng 1 duyệt thay ghi ở cả SPEC lẫn PLAN); `by` trùng nhãn vai thực thi thì chỉ báo `self-review`; `revoked_at` rỗng hoặc sau cổng (chỉ ghi ngày: trùng hoặc trước ngày cổng thì báo)); `gate_N_quote` không bắt đầu `duyệt thay:`; PLAN, REPORT, `SPRINT.md` thiếu mục `## Bản ghi duyệt thay` hoặc thiếu một trong ba nhãn; `risk_tags` vắng hoặc không phải danh sách chuỗi (dùng `[]` khi không có nhãn); `risk_tags` có `secret`/`auth`; `rules` mà `delegation.files` rỗng; thời điểm không đọc được. Báo lỗi đầu tiên của mỗi cổng. `gate_N_mode` ngoài `human`/`delegated` → `frontmatter-value`. Vắng `gate_N_mode` hoặc `human` → không kiểm hồ sơ, trừ khi `gate_N_quote` bắt đầu `duyệt thay:` hoặc có khối `delegation` mà cổng đã kết luận (lời trình/khối duyệt thay mà `gate_N_mode` không phải `delegated` cũng báo) |
| `old-scale-label` | Phải sửa | Bốn chỗ. (1) Giá trị trong bảng có cột tiêu đề là "Mức…", "Severity" hoặc "Level" mà lại là nhãn của thang cũ (`Critical`, `High`, `BLOCK`, `Minor`…). Nhãn tiếng Việt của thang cũ (`Nhẹ`, `Thấp`, `Cao`, `Trung bình`, `Quan trọng`, `Nghiêm trọng`) chỉ bị xét khi tiêu đề cột đúng là "Độ nghiêm trọng", "Mức", "Mức độ" hoặc "Mức nghiêm trọng"; cột "Mức chắc chắn" hay "Mức rủi ro" đo thứ khác nên được bỏ qua. (2) Chữ sau "Mức:"/"Severity:" trong dòng, gồm nhãn tiếng Việt kiểu cũ. (3) Nhãn kiểu nguồn trong câu: chữ HOA nguyên từ `CRITICAL`/`HIGH`/`MEDIUM`/`LOW`, nhãn trong ngoặc vuông ở đầu dòng (`[HIGH]`, `[WARN]`…; kể cả sau gạch đầu dòng hay dấu `>`). (4) Ngưỡng điểm của nguồn dạng `confidence ≥ 80` (cũng `>=`, `>` kèm số; "confidence: 8/10" hay "= 0.9" là báo cáo điểm, không phải ngưỡng nên không bị báo). Chữ thường ngoài hai chỗ đầu (`high-level`, `low-code`, "mức cao hơn") không bị báo; nhãn trong code span hay khối code cũng không. Miễn: `method/severity.md`; riêng ba chỗ (3)–(4) còn miễn ở file thử của skill (`skills/*/tests/`), nơi chép nguyên văn đầu ra của chủ thể thử |
| `config-syntax` | Chặn | `.agile.json` không phải JSON — lỗi đầu vào, thoát 2 |
| `config-invalid` | Phải sửa | `.agile.json` sai hình (gồm `paths.*` tuyệt đối hoặc chứa `..`, `sprint_dir` dùng placeholder ngoài `{date}`/`{slug}`, `id_width` không phải số nguyên ≥ 1), hoặc ngưỡng coverage khác 80 mà `coverage.reason` rỗng; `init`/`index` dùng chung bộ kiểm này (`_common.config_problems`). Khi `check` báo mã này, các luật `ledger-*` không chạy (cấu hình sai hình nên không đối chiếu sổ tập trung) |
| `config-public-root` | Chặn | `visibility: public` mà `artifact_root` (đường tuyệt đối) nằm trong gốc dự án |
| `ledger-missing-row` | Phải sửa | Chỉ khi dự án khai `ledger.project`: sprint (thư mục khớp `paths.sprint_dir`, hồ sơ `PROGRESS.md` hoặc `SPRINT.md`) có `status` khác `done`/`dropped` mà file sổ tập trung không có dòng mang mã sprint đó. Báo ở dòng `status` của hồ sơ sprint |
| `ledger-stale` | Phải sửa | Dòng sổ lệch hồ sơ: trạng thái khác `status`, ngày không phải `YYYY-MM-DD` hoặc cũ hơn `updated`. So ngày theo ngày — hai lần đổi trong cùng một ngày chỉ bắt được qua trạng thái ([`method/process.md`](../method/process.md) mục 11) |
| `ledger-unreadable` | Phải sửa | Chỉ khi dự án khai: file sổ (theo `AGENT_AGILE_LEDGER` với `{project}` đã thay) không tồn tại, không phải UTF-8, hoặc không có bảng cột đầu "Sprint"; chỉ đọc bảng ấy, nội dung khác của file sổ bị bỏ qua |
| `ledger-unconfigured` | Ghi chú | Dự án khai `ledger.project` mà máy chưa đặt `AGENT_AGILE_LEDGER` — chưa đối chiếu được; không làm đỏ. Dự án không khai khoá thì không có phát hiện nào về sổ, kể cả khi máy đặt biến. Mẫu đường thiếu `{project}` báo `config-invalid` |
| `leak-denylist` | Chặn | `--self`: file của repo (kể cả tên file) chứa từ cấm — mục chữ khớp nguyên từ, mục có ký tự đường dẫn khớp chuỗi con ([`tests/README.md`](../tests/README.md)); báo số thứ tự từ, không in lại từ |
| `root-junk` | Phải sửa | `--self`: file hoặc thư mục ở gốc repo không được theo dõi và không bị ignore (đo bằng `git status --porcelain --ignored=no`; cache đã ignore không tính; không phải repo Git thì bỏ qua) |
| `agents-md-budget` | Phải sửa | `--self`: `AGENTS.md` quá 120 dòng hoặc quá 10 240 byte |
| `delegation-floor-file` | Phải sửa | Khối `delegation` mà `delegation.files` nêu một file thuộc sàn cứng (`FLOOR_FILES`: `FENCE_FILES`, `floor_check.py`, các test ghim, `verify.yml`…): không duyệt thay được. File chỉ chứa **vùng** sàn (`AGENTS.md`, `method/{process,sizing}.md`) không bị luật này báo; `method/agile.md` nằm trong `FENCE_FILES` nên vẫn bị báo — `floor_check` so vùng đó với base |
| `gate-signer-independence` | Phải sửa | Khối `delegation` mới (`grant_at` từ 2026-11-13) mà `delegation.by` trùng nhãn vai thực thi ở tài liệu khác cùng sprint (trùng trong cùng file do `self-review` báo), hoặc `delegation.tier` thấp hơn tier của một vai thực thi trong sprint, hoặc cổng `delegated` đã kết luận mà `evidence/gate-<N>-verdict.md` (cạnh tài liệu) vắng hay có dòng đầu khác `gate_<N>_quote`. Một phát hiện chỉ báo một lần dù `SPRINT.md` có hai cổng. Hồ sơ cũ không bị áp. |
| `gate-route-floor` | Phải sửa | Cổng `gate_N_mode: delegated` (kể cả còn `pending`, không đợi kết luận) mà bảng `## File luật và file sàn cứng sẽ chạm` của PLAN khai file thuộc `FLOOR_FILES` hoặc có vùng sàn (`FLOOR_ZONES`), hoặc `risk_tags` có `rules` mà `delegation.files` rỗng: cổng đi người, trình lời khuyến nghị. Báo một lần mỗi lý do cho mỗi tài liệu |
| `decision-log-missing` | Phải sửa | REPORT hay `SPRINT.md` có Cổng 2 `delegated` đã kết luận, khối `delegation` có `grant_at` từ 2026-11-13, mà không có mục `## Nhật ký quyết định` (hay gạch đầu dòng `- **Nhật ký quyết định:**` kèm bảng) chứa ít nhất một dòng bảng đủ cột `Ai ký` (bốn phần nhãn · vai · tier · model cách nhau bằng `·`), `Bằng chứng` và `Lệnh hoàn tác` khác rỗng và khác `—` (`method/agile.md` mục 8). Khi `AGENT_AGILE_TIERS` trỏ bảng tier đọc được, phần `model` của `Ai ký` phải có trong bảng (chỉ model có tier ở khoá `models`, không phải mọi model hãng có; so khoá chữ-số sau khi bỏ chú thích ngoặc và hậu tố effort: `Fable 5.2` khớp `claude-fable-5-2`, còn `Claude`, `Fable`, `Fable 5` thì không); thiếu bảng thì không kiểm tên model. Nhãn người ký không bị kiểm. Hồ sơ cũ không bị áp |
| `session-cap-missing` | Phải sửa | PLAN (mục `## Ước lượng`) hay `SPRINT.md` có Cổng 1 `delegated` đã kết luận, khối `delegation` có `grant_at` từ 2026-11-13, mà thiếu dòng `Trần phiên: <số nguyên >= 1>`, hoặc `delegation.sessions_cap` null/vắng/khác số đó. Hồ sơ cũ không bị áp. Số vượt công thức không còn chặn ở đây: xem `session-cap-over` |
| `session-cap-over` | Ghi chú | Chỉ báo (SPR-32, không làm đỏ): `Trần phiên` vượt công thức theo `size`/`risk` (`_agile_rules.session_cap_formula`, bảng `method/agile.md` mục 2.1) mà Nhật ký quyết định (của file hay tài liệu cùng sprint) không có dòng "nâng trần". Công thức giữ nguyên; trần phiên chỉ được báo, không bị cưỡng chế |
| `frontmatter-duplicate-key` | Phải sửa | Khoá `delegation` lặp ở frontmatter: chỉ phiên điều phối ghi một khối. Thay `frontmatter-syntax` cho đúng trường hợp này; khoá lặp khác vẫn là `frontmatter-syntax` |
| `decision-owner-missing` | Nên sửa | Bảng `CQ`/`DN` (cột đầu `Mã`) của SPEC/PLAN/SPRINT có `created` từ `MODE_OPEN_EFFECTIVE_DATE` mà thiếu cột hoặc ô `Người quyết` (người · cổng · Analyst). Hồ sơ cũ hơn ngày đó không bị báo |
| `card-missing` | Phải sửa | PROGRESS hoặc SPRINT có `created` từ `_card.CARD_EFFECTIVE` mà thiếu thẻ trạng thái (`<!-- agile:card:start updated=YYYY-MM-DD HH:MM -->` … `<!-- agile:card:end -->`), thiếu thời điểm cập nhật, hoặc thiếu một trong năm mục (nêu tên mục). Hồ sơ cũ hơn ngày đó không bị báo (SPR-41 FR3.1, FR3.4) |
| `card-over-budget` | Phải sửa | Thân thẻ dài hơn `_card.CARD_BUDGET` ký tự (3.396 ≈ 2.000 token × 1,698 ký tự/token đo ở TK3); nêu độ dài đo được và trần (SPR-41 FR3.2) |
| `card-stale-decision` | Phải sửa | Thẻ cũ so với ô `DN` của PLAN bên cạnh và của chính file: `DN` `chốt (x)` thiếu ở mục quyết định đang hiệu lực hoặc lệch chữ cái phương án; `DN` `thay bởi DNn` còn ở mục đó hoặc thiếu ở nhật ký đổi quyết định; Ô `DN` đọc nới (CO1): dạng chuẩn `người · mở` / `người · chốt (x) <ngày> «câu»` / `người · thay bởi DNn`, cộng lịch sử trong cùng ô (`chốt (a) …; đổi sang (b) …`, `(trước đó chốt (a))`), ngày dạng bất kỳ, ghi chú sau câu duyệt; phương án đang hiệu lực là chữ cái của `đổi sang` cuối, không có thì của `chốt` cuối; ô chốt không ghi chữ cái (`chốt 21/11 …`, `Phán quyết: …`) chỉ cần mã có ở thẻ; lời báo kèm ví dụ đúng khuôn — ô không đọc được báo riêng ở `card-decision-format`. So mã + chữ cái, không so thời gian sửa file (SPR-41 FR1.4, FR3.3) |
| `card-decision-format` | Nên sửa | Ô 'Người quyết' của một `DN` vẫn không đọc được sau khi đọc nới (CO1); mã đó bị bỏ khỏi phép so độ tươi. Lời báo kèm ví dụ `người · chốt (b) 2026-12-05 «câu duyệt nguyên văn»` và cách ghi khi đổi giữa chừng `người · đổi sang (b) <ngày> «câu»` (SPR-41 CO5) |
| `report-missing-ask-count` | Nên sửa | REPORT có `created` từ `MODE_OPEN_EFFECTIVE_DATE` mà không có dòng `Số lượt Đức phải trả lời: <số>` (chữ trong chú thích HTML không tính; dòng phải có chữ số). Đếm lượt người phải trả lời, không tính hộp xác nhận của rào máy ([`method/agile.md`](../method/agile.md) mục 8). Hồ sơ cũ hơn ngày đó và `SPRINT.md` không bị báo |
| `conditional-pass-merged-main` | Phải sửa | `gate_2: conditional_pass` mà REPORT/SPRINT có dòng khai đã gộp `main` (`đã gộp … main` hoặc `nhánh chính`, hay dòng `Commit gộp` kèm mã băm): Đạt có điều kiện thì nhánh vào hàng chờ người, không gộp. Không xét ngày hồ sơ; bắt lỗi sau khi chạy |
| `hard-floor-marker` | Chặn | `--self` (chỉ khi repo có `scripts/floor_check.py`): cặp mốc `<!-- san-cung:start -->`/`end` ở `AGENTS.md`, `method/{process,sizing,agile}.md` lệch (mở không đóng, lồng, nằm trong khối mã), mất hoặc thừa so với `FLOOR_ZONES` |
| `routing-invalid` | Phải sửa | Marker routing thiếu khối JSON kế tiếp, JSON sai, record sai schema 1 hoặc thiếu chứng cứ/nguồn độc lập |
| `routing-unknown` | Ghi chú | Record có field ngoài schema routing 1; checker không diễn giải field lạ |
| `routing-manifest-invalid` | Phải sửa | `--routing-manifest` thiếu file, JSON sai, hoặc manifest không có task/ref hợp lệ |
| `routing-missing` | Phải sửa | Manifest pilot có document/classification/assignment/attempt chưa xuất hiện hoặc source coverage chưa đối chiếu |
| `routing-duplicate` | Phải sửa | Record, assignment hoặc attempt trùng trong pilot |

**Phạm vi `--self`:** mọi file Git đang theo dõi **và** file chưa add, trừ file bị `.gitignore` (`git ls-files -c -o
--exclude-standard`); không phải repo Git thì quét cây thư mục. `--self` không nhận đường dẫn (thoát 2); chọn repo
bằng `--root`. Luật tài liệu bỏ
qua `tests/fixtures/` (ca hỏng cố ý). Chống rò quét cả `tests/fixtures/`. Miễn trừ chống rò là **danh sách
tường minh** `LEAK_EXEMPTIONS` trong `check.py` — mỗi mục một đường, một kiểu, một lý do; thêm mục mới phải thêm
dòng vào bảng dưới (`tests/test_check_self.py` kiểm), và miễn trừ chỉ che đúng phần được nêu, phần còn lại của
dòng vẫn bị quét:

| Đường | Kiểu | Che gì | Lý do |
|---|---|---|---|
| `NOTICE` | `file` | cả file | giấy phép buộc giữ nguyên thông báo bản quyền |
| `docs/MIGRATION.md` | `old-skill-id` | code span là mã skill cũ `bộ:tên` / `bộ:*` | hồ sơ lịch sử cố ý nêu tên cũ để tra |
| `docs/MIGRATION.vi.md` | `old-skill-id` | code span là mã skill cũ `bộ:tên` / `bộ:*` | bản tiếng Việt của hồ sơ lịch sử trên |
| `skills/*/tests/pressure.md` | `model-line` | dòng có chữ `model` | hồ sơ thử ghi model đã chạy |
| `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `.codex-plugin/plugin.json` | `author-field` | dòng của trường `author` / `owner` (cả khối `{…}`) và `repository` / `homepage`; trường khác (`description`, `keywords`…) vẫn bị quét | `author-attribution` |
| `README.md`, `README.vi.md` | `author-section` | mục `## Author` (README.md) / `## Tác giả` (README.vi.md), từ tiêu đề tới tiêu đề kế tiếp | `author-attribution` |
| `LICENSE` | `credit-line` | dòng có `Copyright` hoặc `©` | `author-attribution` |
| `**` (mọi file) | `author-url` | đúng hai URL của tác giả — `AUTHOR_REPO_URL` (repo GitHub) và `AUTHOR_SITE` (trang cá nhân) trong `check.py`; `owner/repo` viết tắt, repo khác cùng tài khoản, tên miền khác cùng tiền tố, email vẫn bị quét | `author-attribution` |

`author-attribution` là ngoại lệ có chủ đích do chủ sản phẩm quyết (02/10/2026): repo ghi công tác giả — tên, trang,
địa chỉ repo — ở đúng các chỗ trên. Tên tác giả ở văn xuôi skill, luật, mẫu, tài liệu khác vẫn là **Chặn**
(`tests/test_check_self.py`: `test_author_attribution_is_narrow`, `test_author_url_mask_is_narrow`). Một file khớp
nhiều dòng của bảng thì áp mọi kiểu khớp.

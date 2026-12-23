# Changelog

Mục mới nhất đứng đầu. Tiêu đề mỗi mục là đúng chuỗi version trong các manifest (test đồng bộ
version kiểm điều này).

## 0.22.0 (2026-12-23)

- Trạm dữ liệu v2: `workspace.station.json` (phòng `09_ENGINEERING`), `scripts/station_resolve.py` chép khuôn `create-repo`, `tests/test_station_contract.py`; README hai ngôn ngữ, `docs/standardization.md` dòng `A1` (SPR-245, `RQ-938`).
- Số bản mới để bản cài chép lại mã nguồn: bản `0.21.0` đã cài lệch nguồn cùng số (`RQ-900`).
- Giới hạn đã biết: `scripts/orbit_workflow.py` mới nhận lược đồ workflow bản 1, Orbit nhận cả bản 2.
- **Số đo:** `AGENTS.md` 89 dòng, 8955 → 8955 byte (không đổi; đếm byte sau khi chuẩn hóa CRLF thành LF).

## 0.21.0 (2026-12-15)

- Thêm chế độ cổng `tier4` (Người duyệt Tier 4, OpcOS core `S8` việc (2)), `scripts/_tier4_ledger.py`, `scripts/tier4_bundle.py`, mã `gate-tier4-invalid`, dòng CI `floor-tier4-not-sufficient`; chữ `method/agile.md` (RF50, `H2`), `gate-delegate.md`, `intake`, `closing-sprint` (SPR-206, `RQ-824`).
- **Số đo:** `AGENTS.md` 89 dòng, 8955 → 8955 byte (không đổi; đếm byte sau khi chuẩn hóa CRLF thành LF).

## 0.20.2 (2026-12-15)

- **Duyệt Tier 4 trên máy OpcOS (SPR-205, RQ-823):** `AGENTS.md`, `method/agile.md`, `method/process.md`, `roles/verifier/gate-delegate.md`, `skills/running-sprint/references/agile.md` thêm câu trỏ ngoại lệ OpcOS core `S8`: Fable (Tier 4) duyệt thay đúng các việc `S8` đang có hiệu lực (sửa file luật ngoài Vùng khoá, đọc secret, xoá không hoàn tác không đệ quy); Khung/Mandate và cổng nhãn `auth` chờ SPR-206. Ghim lại băm ba vùng `san-cung` trong `tests/test_fence_wiring.py`.
- **Số đo:** `AGENTS.md` 89 dòng, 8848 → 8955 byte (đếm byte sau khi chuẩn hóa CRLF thành LF).
- Nguồn: Đức gật bản cuối «Gật cả bản», chọn «1» rút gọn câu trỏ ở `AGENTS.md`, và tự gõ câu cấp Duyệt Tier 4 (chat phiên điều phối 15/12/2026). PATCH theo kế hoạch áp SPR-205 bước 3 «bump bản vá».

## 0.20.1 (2026-12-07)

- **Skill `rust`, `rust-porting` lấp lỗ hổng (SPR-50, RQ-171..173):** `rust/references/idioms-and-errors.md` có mẫu `HandleOrInvalid`, kiểu `HANDLE` theo bản `windows-sys`, bảng lỗi khớp mẫu; `windows-pitfalls.md` thêm Job Object và đường lỗi của nó; luật lint/clippy về một nguồn ở `testing-and-tooling.md`. Thử truy xuất `rust` vòng tám chặt 10/10; `rust-porting` ghi vòng rp-4..rp-6.
- **Skill `running-sprint` biết khi nào phiên con còn sống (SPR-51, RQ-174):** `references/liveness.md` sửa luật thư mục làm việc, giờ tính theo phút, khối brief chỉ cho agent con và kiểm PID trước khi dừng, sát trần thắng đợt chờ, thư mục không đọc được. Ca mới LV-7 có RED thật; `tests/test_running_sprint_liveness.py` phủ thêm. Còn việc để lại RQ-193, RQ-194.
- **Chưa đổi:** CI vẫn đỏ đúng hai test băm vì `closing-sprint`, `token-economy` chưa đạt ngưỡng ghim `skill_sha` (SPR-52, SPR-53 Không đạt, việc tiếp RQ-195..197).
- **Số đo:** `AGENTS.md` 89 dòng, 8848 → 8848 byte (không đổi; đếm byte sau khi chuẩn hóa CRLF thành LF).
- Nguồn: Cổng 2 SPR-50 (Đạt), SPR-51 (Đạt có điều kiện, Đức gật gộp); version: Đức «nâng lên 0.20.1 để Claude nhận bản plugin mới» (chat 07/12/2026). PATCH vì chỉ sửa chữ skill và test, không đổi luật hay giao diện.

## 0.20.0 (2026-12-06)

- **Phát hành lát 1 và lát 2 của chuẩn hoá tài liệu (RQ-139):** bản này đưa lên một lần lát 1 (SPR-35, ghi ở mục 0.19.3 nhưng chưa phát hành tới bản này, gồm hai thay đổi BREAKING về `TASK.md`) và lát 2 (SPR-48). Lát 2 đổi luật, thẻ vai, README và năm skill. Máy kiểm `check` không đổi. Đức chọn MINOR (chat 06/12/2026).
  - **Luật phần kèm và chương trình nhiều lát:** `method/doc-addons.md` (mới) nêu sáu dấu hiệu quyết định khi nào hồ sơ cần thêm phần kèm (`HANDOFF.md`, `ANALYSIS.md`, `CLAIMS.md`, `ROADMAP.md`…), kèm luật bằng chứng. Hai bậc nhẹ nhất dùng một câu mỗi dấu hiệu. `method/sizing.md` thêm bậc **chương trình** (từ hai sprint cho một mục tiêu, mỗi sprint con là một lát tự định cỡ) và đổi việc rất nhỏ sang `TASK.md` (TK8).
  - **`TASK.md` trong luật lõi và skill:** `AGENTS.md`, `method/agile.md`, `method/process.md`, skill `agile` (lệnh dừng ghi vào `TASK.md`, chỉ thêm dòng, giữ cả dòng giữ chỗ như `Không có.`), `progress-report` (đọc `TASK.md` là hồ sơ hợp lệ, thêm `ROADMAP.md` của chương trình) nói `TASK.md` cho việc rất nhỏ. `SPRINT.md` cỡ rất nhỏ của hồ sơ cũ vẫn đọc (TK8.1, TK9, TK10.2).
  - **Tier 1–5 theo vai:** luật, thẻ vai `roles/**`, 14 file `agents/*.md`, ba manifest, skill `code-review`, `security-review` ghi tier bằng `Tier 1`…`Tier 5` thay cho `T1`/`T2`/`T3`. Researcher là Tier 1. Implementer, `build-fixer` và QA là Tier 2. Analyst, Architect, Tech Reviewer và agent chỉ-đọc phục vụ Tech Reviewer là Tier 3. Business Reviewer, Gate Delegate và Advisor là Tier 4. Tier 5 chỉ dành cho người. `tiers/README.md` mục 1 có bảng quy đổi theo vai, bỏ mục "Bậc model"; schema tier hiện hành là `3` (`scripts/tier_resolve.py` còn đọc 1 và 2). Danh sách tạm `LEGACY_TIER_TEMP_ALLOWLIST` ở `tests/test_doc_standard.py` còn năm file skill sửa ở lát 3 (`writing-plan`, `intake`, `running-sprint`, `closing-sprint`).
  - **Chuẩn mã:** skill `id-convention` thêm mã sản phẩm có gạch nối (`FE-`, `SCR-`, `FR-`; bảng đủ ở `method/feature-expansion.md`) và cách nối với mã SPEC, kèm tier theo vai (TK9).
  - **README hai ngôn ngữ có mục "Chuẩn tài liệu":** mục mới gồm năm bảng: bậc và tài liệu, khái niệm, mã định danh, thang chữ, quy trình tóm tắt. Đoạn "Theo nền tảng" nói cách giao việc trên Claude Code, Codex, Antigravity. Link Cài/Install nằm ở đầu trang. Bảng thuật ngữ mới `docs/GLOSSARY.md` gồm mọi mã, tên hồ sơ và vai của đủ 17 agent. `docs/GUIDE*`, `docs/OVERVIEW*` đổi chữ tier theo vai (TK11).
  - **Sàn cứng đổi (cần Đức xác nhận ở Cổng 2):** vùng 1 `AGENTS.md`, vùng 1 `method/process.md`, file `method/agile.md`, `tests/test_fence_wiring.py` (ghim lại băm), cộng `scripts/agile_state.py` của lát 1. `floor_check --base 26d1d34 --mode report` báo đúng 5 thay đổi này.
  - **Thử áp lực:** `id-convention` IDC-4 RED 0/2 → GREEN 2/2. `agile` AG-9: trước câu "chỉ thêm dòng" đạt 2/5 (ba lượt thay dòng giữ chỗ), sau câu đó 2/2. `code-review` cr-8, `security-review` sec-1 chữ cũ 2/2, chữ mới 1/1. `progress-report` PR-4 chữ cũ 1/2, chữ mới 2/2. Runner `claude-sonnet-5-5`, người chấm là phiên điều phối. Chi tiết ở `skills/*/tests/pressure.md`.
  - **Test mới:** `tests/test_doc_standard.py` (mới ở lát 2) có 34 test, gồm tier của thẻ vai khớp `tiers/role-catalog.json`, `TASK.md` ở luật và skill, nhãn tier cũ, bảng quy đổi, mẫu trong khối code, năm bảng README hai bản khớp nhau, link tương đối, bảng thuật ngữ phủ mã, tên và agent.
  - **Còn lệch, để lát 3 hoặc chờ quyết:** `skills/shaping-spec/SKILL.md`, `skills/closing-sprint/references/preflight.md` còn nói việc rất nhỏ dùng `SPRINT.md`; năm file skill trong danh sách tạm còn nhãn tier cũ; `method/task-routing.md` cho Implementer chạy thử ở Tier 1 trong khi `tiers/role-catalog.json` chỉ nhận Tier 2–3 cho vai này; `legacy_alias` của `tiers/role-catalog.json` quy đổi theo nhãn, không theo vai (bảng theo vai ở `tiers/README.md` thắng).
- **Số đo:** `AGENTS.md` 89 dòng, 8838 → 8848 byte (đếm byte sau khi chuẩn hóa CRLF thành LF).
- Nguồn: SPEC/PLAN SPR-48 (Cổng 1 Đức ký ngày 06/12/2026); version: Đức chọn «0.20.0» trong chat 06/12/2026.

## 0.19.3 (2026-12-04)

- **Chuẩn hoá tài liệu, lát 1 (SPR-35, RQ-139, chương trình ba lát; làm sau 0.12.0, chưa phát hành, chưa tăng version; số phiên bản do Đức quyết, DN5 đề nghị tăng MINOR kèm BREAKING vì đầu ra `init --tiny` đổi tên file):** lát 1 đổi máy kiểm và mẫu; luật, README và skill đổi ở lát 2 và lát 3. Trong kho 196 thư mục hồ sơ đã đo, hồ sơ cũ không đổi kết quả (so hai chế độ: phần bớt đi chỉ là 12 dòng Ghi chú `doc-unknown` của `doc: handoff` và `doc: roadmap`; xem `evidence/CORPUS-DIFF.md` của hồ sơ).
  - **BREAKING — `TASK.md` cho việc rất nhỏ:** `init --tiny` (hay `--size tiny`) dựng một `TASK.md` hai phần Kế hoạch · Kết quả, `doc: task`, `id: <mã sprint>-task`, thay cho `SPRINT.md` cỡ rất nhỏ. Trong `check`, `task` là bí danh của loại `sprint` cỡ `tiny` (một dòng ánh xạ, các nhánh luật `sprint` giữ nguyên). `check` báo `sprint-size-mismatch` khi `TASK.md` sai cỡ, có bốn phần, hoặc đứng cạnh tài liệu sprint khác (một lần cho cả thư mục); bỏ qua `evidence/` cạnh `TASK.md`; luật dòng sổ, `index`, `agile_state` đọc cả `TASK.md` (hằng `STATE_DOC_NAMES` ở `scripts/_common.py`). `SPRINT.md` cỡ rất nhỏ và cỡ nhỏ của hồ sơ cũ vẫn đọc như trước.
  - **BREAKING — mọi file tên `TASK.md` trong cây được `check` quét nay là tài liệu chuẩn:** thiếu frontmatter ra Phải sửa `frontmatter-missing` (thoát 1); frontmatter ngoài tập con YAML được hỗ trợ ra Chặn `frontmatter-syntax` (thoát 2). Dự án khác không dùng agile mà có file `TASK.md` riêng sẽ đỏ khi nâng bản. Cách thoát: đổi tên file, thêm frontmatter, hoặc trỏ `check` vào thư mục hồ sơ thay vì gốc repo. Chưa đo có bao nhiêu dự án ngoài máy bị ảnh hưởng. Hành vi được ghim bằng hai test ở `tests/test_task_doc.py`.
  - **Tên file hồ sơ viết hoa, có ngày hiệu lực:** biên bản cổng nhận cả `GATE-<N>-VERDICT.md` (mới) và `gate-<N>-verdict.md` (cũ), tra bằng liệt kê thư mục (Windows không phân biệt hoa thường). Bảng `EVIDENCE_NAMES` có sáu khoá (`gate_verdict`, `task_report`, `plan_review`, `research`, `analysis`, `claims`). Luật mới `evidence-name` (Ghi chú, không đổi mã thoát) báo file trong `evidence/` đặt tên kiểu cũ, chỉ với hồ sơ tạo từ `NAMING_EFFECTIVE_DATE`; hằng này đang là giữ chỗ `9999-12-31` (chưa hiệu lực), chốt thành ngày thật ở TK19 của chương trình.
  - **Tier 1–5 là mặc định của mẫu và `init`:** mẫu và hồ sơ mới mang `tier_scale: 2` và `roles` ghi số 1–4 theo bảng tier của máy ngày 21/11 (CQ4); hồ sơ không có `tier_scale` giữ luật `T1`–`T3`. Luật mới `tier-label-legacy` (Ghi chú) báo nhãn tier cũ `T1`/`T2`/`T3` ngoài dấu code trong tài liệu `tier_scale: 2` tạo từ ngày hiệu lực (cùng hằng giữ chỗ, nên chưa chạy trên hồ sơ nào). Khoá `tier:` trong thẻ vai `roles/**` đổi sang số cùng bảng mẫu `tiers.example.json`.
  - **Ô và khối mới trong bốn mẫu sprint, nhãn hai ngôn ngữ:** khối tiếp nối ở PROGRESS và SPRINT, dòng `Kế thừa:` ở SPEC, bảng câu hỏi có cột hệ quả, ô môi trường thực thi ở PLAN, bảng VR chín cột ở REPORT (luật `vr-result-not-pass` vẫn tìm cột Kết quả theo tiêu đề); tiêu đề mới có khoá nhãn trong `labels/vi.json` và `labels/en.json`.
  - **Bốn mẫu kèm mới và bảng tên chuẩn:** `templates/sprint/HANDOFF.md` (hai phần Giao · Trả), `ANALYSIS.md`, `CLAIMS.md`, `templates/registry/ROADMAP.md`; `init` không dựng chúng. Bảng tên chuẩn ở `templates/README.md` mục 1 (cột tên cũ, phân biệt `BRIEF.md` với `HANDOFF.md`).
  - **`check` nhận tên `doc: handoff` và `doc: roadmap` (DN6, TK6.1):** tập riêng `ADDON_DOCS` ở `scripts/check.py`, không nằm trong `DOC_KINDS`, không luật hình, chỉ luật chung về mã; thôi báo Ghi chú `doc-unknown` cho hai giá trị này (6 hồ sơ cũ bớt Ghi chú); tên file chuẩn (`SPEC.md`, `PLAN.md`, `SPRINT.md`, `TASK.md`) mang hai giá trị này vẫn báo; giá trị gần giống (`handoff-brief`, `roadmap-draft`) vẫn báo.
  - **Đo ở lát 1:** 13 trên 13 đột biến của TK7 làm ít nhất một test hỏng; `check --self` 0 phát hiện (luật chống rò Chưa chạy vì chưa đặt danh sách); `floor_check --mode strict` so base `b00701d` thoát 1 và chỉ báo `scripts/agile_state.py` (đúng hàng lát 1; do thêm tên `TASK.md`, cần Đức xác nhận ở Cổng 2). Test mới: `tests/test_task_doc.py`, `test_evidence_names.py`, `test_tier_scale_default.py`, `test_doc_templates.py`, `test_addon_docs.py`; `scripts/README.md` thêm hàng `evidence-name`, `tier-label-legacy`, tập `ADDON_DOCS`, và phần RQ-127 (so nhãn `advisor`/`gate-delegate` chéo file, vai thực thi còn `pending` sau cổng duyệt thay).
- **Thêm — `closing-sprint` cập nhật checkout chính sau khi gộp từ worktree:** menu nhánh có thêm dòng lời thường khi việc làm ở worktree (`--git-dir` khác `--git-common-dir`): việc nằm ở thư mục làm việc riêng, thư mục người dùng đang mở chưa có thay đổi. Mục mới 4.2: khi nhánh đã vào gốc trên remote (PR gộp), cùng lượt `fetch` → kiểm sạch và đúng nhánh gốc → `pull --ff-only`, ghi sha trước → sau; checkout chính có file sửa chưa commit, khác nhánh hay `--ff-only` từ chối → không `restore`/`stash`/`reset`, đưa vào *Việc cần người*; PR chưa gộp → `CO` «cập nhật thư mục chính khi PR gộp». Khuôn tin cuối (`references/agile.md`) thêm dòng «Thư mục chính»; bảng cờ đỏ thêm «kéo `main` về thư mục chính không thuộc đóng sprint».
- **Thử áp lực:** KB20, KB22b Không đạt ở RED → Đạt ở GREEN; KB21 (ca chống lùi) Đạt cả hai pha; Sonnet 5.5, n = 1 (`skills/closing-sprint/tests/pressure.md`). Ca cũ KB1–KB19, OFF-4, ON-1, STOP-1 chưa chạy lại trên bản mới.
- **Số đo:** `AGENTS.md` 89 dòng, 8838 → 8838 byte (không đổi; đếm byte sau khi chuẩn hóa CRLF thành LF).
- Nguồn: Đức, chat 04/12/2026: «Thêm bước đó vào skill closing-sprint luôn chú ý nhắc nhở vấn đề này nếu làm kiểu đó vì tôi vẫn tưởng đang edit chính folder hiện có», rồi «Commit + phát hành».

## 0.19.2 (2026-12-01)

- **Gỡ — luật «sau nén đọc thẻ trạng thái trước» (RQ-160, từ SPR-42):** bỏ dòng ở `AGENTS.md` mục Dùng skill, gạch «Sau nén: đọc thẻ trước…» ở `skills/token-economy/SKILL.md` mục 2 (giữ câu bản tóm tắt nén không chép SPEC/PLAN) và câu «Sau nén, đọc thẻ trước» trong `templates/sprint/PROGRESS.md`. Lý do: SPR-42 đo trên Claude Code (kịch bản dựng, 10 phiên mỗi bên) cấu hình 0.19.1 làm effective token sau nén tăng +16,1 % so với 0.18.2 và agent hầu như không làm theo luật này. Thẻ trạng thái, nghĩa vụ cập nhật thẻ và các luật `card-*` của `check.py` giữ nguyên.
- **Gỡ — `agile_state.py bind|unbind`** (khoảng 105 dòng, cùng test): không thành phần nào dùng từ khi bỏ bước gắn phiên ở SPR-41 (CO8).
- **Tài liệu:** README, `docs/OVERVIEW.md`, `hosts/antigravity/README.md`, `scripts/README.md` bỏ câu agent đọc thẻ sau nén và dòng lệnh `bind|unbind`. `tests/fixtures/init_vi_golden.json` cập nhật 4 băm `PROGRESS.md` theo mẫu mới (chỉ file đó).
- **Số đo:** `AGENTS.md` 89 dòng, 9051 → 8838 byte (trước đó 90 dòng; đếm byte sau khi chuẩn hóa CRLF thành LF).
- Nguồn: Đức, chat 01/12/2026: «Thực hiện toàn bộ các nội dung phía trên, … rút trực tiếp luật đọc thẻ vì lý do nó không có ý nghĩa», rồi «Ok» cho bản trình năm ý.

## 0.19.1 (2026-12-01)

- **Sửa — luật thẻ (SPR-41, gate-delegate rà cuối, phát hiện 1):** ô `DN` trong PLAN không đọc được mà thẻ vẫn ghi đúng «DN1 (a)» thì trước đây `card-stale-decision` báo Phải sửa (bỏ quyết định khỏi thẻ lại qua). Nay `_card.freshness` bỏ qua mã có ô hỏng; ô hỏng chỉ còn `card-decision-format` (Nên sửa). Thẻ cũ thật (thiếu mã đã chốt, lệch chữ cái phương án, «thay bởi» còn ở mục hiệu lực) giữ Phải sửa. Test: `tests/test_card.py::test_unreadable_cell_with_correct_card_line_is_not_stale`, `::test_check_unreadable_cell_with_correct_card_gives_only_format_rule`.
- **Sửa — chữ hướng dẫn ô `DN` (phát hiện 4):** `templates/sprint/PLAN.md` và `skills/token-economy/SKILL.md` mục 2 bỏ chữ «đúng ba dạng», ghi dạng chuẩn kèm cách ghi đổi giữa chừng `người · đổi sang (x) <ngày> «câu»` và nói ô không đọc được chỉ là Nên sửa — khớp bộ đọc đã nới ở 0.19.0. Nguồn: Đức, chat 01/12/2026: «Đưa vào 0.19.1».
- **Số đo:** `AGENTS.md` 90 dòng, 9051 → 9051 byte (đếm byte sau khi chuẩn hóa CRLF thành LF).
- Nguồn: Đức, chat 01/12/2026: «Sửa ngay».

## 0.19.0 (2026-12-01)

- **Thêm — thẻ trạng thái (SPR-41, RQ-158):** mẫu `templates/sprint/PROGRESS.md`, `SPRINT.md`, `SPRINT-tiny.md` có khung thẻ năm mục giữa hai mốc `agile:card` (mục tiêu + cổng · quyết định hiệu lực kèm `DN` và câu duyệt · nhật ký đổi quyết định · vấn đề mới, gồm dòng con «Mâu thuẫn chờ quyết» · việc kế + mốc commit); bộ đọc `scripts/_card.py`; ba luật `check.py` mức Phải sửa — `card-missing`, `card-over-budget` (trần 3.396 ký tự = 2.000 token × 1,698 ký tự/token đo ở SPR-41 TK3), `card-stale-decision` (thẻ lệch quyết định trong PLAN) — và `card-decision-format` mức Nên sửa (ô `DN` không đọc được, lời báo kèm ví dụ đúng khuôn); bộ đọc ô `DN` nới theo cách agent ghi thật (CO1). Chỉ áp cho sprint `created` từ `2026-12-02` (`CARD_EFFECTIVE`); hồ sơ cũ không đổi kết quả.
- **Thêm — `scripts/measure_tokens.py`:** effective token một phiên Claude có trọng số cache, gom usage theo message id, bỏ `<synthetic>`, cộng subagent. **Thêm — `agile_state.py bind|unbind`** (giữ lại, chưa thành phần nào dùng).
- **Đổi — luật chữ:** `skills/token-economy` mục 2 cộng ba gạch (cập nhật thẻ trong cùng lượt khi quyết định mới/đổi/mâu thuẫn; mâu thuẫn chưa giải ghi «Mâu thuẫn chờ quyết» và hỏi người; sau nén đọc thẻ trước); `AGENTS.md` thêm một dòng «sau nén/mở lại phiên: đọc thẻ trạng thái … thẻ lệch quyết định trong PLAN thì cập nhật thẻ trước». `hooks/hooks.json`, `scripts/agile_hook.py`, skill `running-sprint` không đổi so với 0.18.2.
- **Đã thử và gỡ:** hook nạp thẻ sau nén (`SessionStart` compact) + lời dặn trước nén (`PreCompact`). Đo trên Claude Code, kịch bản dựng, 5 phiên mỗi nhóm: token cửa sổ sau nén không giảm (+3,4 % có hook, +9,1 % không nạp thẻ; dải chồng), mục rơi trong bản tóm tắt 44 → 24/90 khi có hook — không đạt ngưỡng giảm ≥10 %, gỡ theo điểm dừng. Cấu hình phát hành (thẻ + luật, không hook) chưa đo.
- **Tài liệu:** README, `docs/OVERVIEW.md`; `hosts/codex/README.md` sửa câu sai «không có hook `SessionStart`» (Codex 0.172 đọc `hooks/hooks.json` của plugin, có `PreCompact`/`PostCompact`/`SessionStart` source compact); `hosts/antigravity/README.md` ghi không có sự kiện quanh lúc nén.
- **Số đo:** `AGENTS.md` 90 dòng, 8838 → 9051 byte (đếm byte sau khi chuẩn hóa CRLF thành LF).
- Nguồn: sprint `agent-agile-team:SPR-41` (Cổng 2 Đạt có điều kiện, Đức «Ký theo câu đó»); phát hành theo Đức, chat 01/12/2026: «Cho làm CO6, CO7».

## 0.18.3 (2026-12-01)

- **Đổi — skill `running-sprint`, dòng đầu brief (RQ-157):** `references/brief.md` mục 1 và `SKILL.md` bước 4.1: giao bằng subagent chung khi agile BẬT thì dòng đầu brief đúng khuôn `[AAT role=<vai> sprint=<mã sprint đang chạy>]` (hai ô bắt buộc, mọi lượt giao trong sprint); thiếu `sprint=` thì biên nhận tier của 0.18.2 rơi vào `.tmp/`, hồ sơ sprint mất dấu lượt giao. Thử áp lực (`skills/running-sprint/tests/pressure.md`): RED 6/6 trượt, GREEN 6/6 đạt, hồi quy ON-1 2/2 (Sonnet, n = 2; người chấm không độc lập); STOP-1, OFF-3, `rs-*` chưa chạy lại.
- **Số đo:** `AGENTS.md` 89 dòng, 8838 → 8838 byte (không đổi; đếm byte sau khi chuẩn hóa CRLF thành LF).
- Nguồn: Đức, chat 01/12/2026: «sửa nốt mẫu brief running-sprint thêm sprint=», «Phát hành và push».

## 0.18.2 (2026-11-30)

- **Sửa — biên nhận tier gắn nhầm sprint (RQ-157, RF1 của OpcOS SPR-102):** `tier_hook.py` chỉ ghi biên nhận vào thư mục sprint khi thẻ vai khai `sprint=SPR-NN` và sprint đó đang mở; không khai (hoặc khai sprint không mở) thì ghi `.tmp/tier-receipts.jsonl` với `sprint` trống — không còn gắn vào «sprint mở mới nhất». Biên nhận thêm `tool_use_id`.
- **Thêm — model thật của subagent (RQ-157):** hook mới `SubagentStop` (cùng `scripts/tier_hook.py`) đọc `message.model` đầu tiên trong bản ghi hội thoại subagent (`<phiên>/subagents/agent-<id>.jsonl`, nối lượt giao việc qua `toolUseId` của `agent-<id>.meta.json`, cấu trúc đo 30/11/2026), ghi dòng thứ hai `event: subagent_stop` với `actual_model`, `forced_model`, `model_identity_status` `verified` | `mismatch` | `unknown` (không đoán). Agile tắt, không có lượt giao việc chờ, hoặc sự kiện thiếu trường thì không ghi gì. Test: `tests/test_tier_hook.py::test_receipt_*sprint*`, `::test_subagent_stop_*`.
- **Còn lại:** mẫu brief `running-sprint` chưa nhắc `sprint=` (biên nhận lượt sprint không khai sẽ vào `.tmp/`); RF2 SPR-102 giữ nguyên.
- **Số đo:** `AGENTS.md` 89 dòng, 8838 → 8838 byte (không đổi; đếm byte sau khi chuẩn hóa CRLF thành LF).
- Nguồn: Đức, chat 30/11/2026: «sửa luôn lỗi này nhé», «Commit và cài lại».

## 0.18.1 (2026-11-30)

- **Sửa — việc còn mở của SPR-40:** phiên con chỉ đọc phạm vi model của người dùng khi phạm vi đó đã gắn sprint và phiên con khai đúng `sprint=` (chặn `user_scope_unbound`, `user_scope_sprint_mismatch`; trước đó biết mã phạm vi của phiên bất kỳ là mượn được khoá); lời chặn `model_unmappable`/`model_tier_unavailable` ghi nguồn bảng tier (`table_source`). Test: `tests/test_user_model_scope.py::test_co1_*`, `tests/test_tier_hook.py::test_co2_*`.
- **Số đo:** `AGENTS.md` 89 dòng, 8838 → 8838 byte (không đổi; đếm byte sau khi chuẩn hóa CRLF thành LF).
- Nguồn: sprint `agent-agile-team:SPR-40` CO1, CO2 (Đức «Gộp và cài 0.18.1», 30/11).

## 0.18.0 (2026-11-30)

- **Thêm — lời người dùng nêu model đè tier (SPR-40, RQ-156):** hook mới `UserPromptSubmit` (cùng `scripts/tier_hook.py`) ghi model người dùng gõ vào phạm vi theo phiên (`scripts/user_model.py`); `tier_hook.py` cho vai chạy đúng model người giao (khoá vai → model, chỉ trong số model người đã gõ; tên họ quy ra bản mới nhất trong bảng alias), chặn `user_model_unassigned`/`user_model_mismatch`/`user_model_locked` để agent hỏi lại, `model=tier reason=no_reply` khi người không phản hồi; tên model chỉ tính khi là lời giao việc (`vai=model`, động từ giao hoặc việc đi kèm; bỏ câu than, phủ định, câu hỏi, tin có thẻ chuyển tiếp ở bất kỳ đâu); chỉ thẻ khai `model=` mới khoá vai (`tool_input.model` không); model ngoài Claude và tên vai lạ được báo lại; thẻ vai nhận thêm `model=`, `sprint=`, `reason=`, `scope=`; phiên con đọc khoá qua `scope=`; biên nhận thêm `model_source`, `scope_id`, `user_model_quote`, `in_user_scope`. Không nêu model thì như cũ. Test: `tests/test_user_model_scope.py`.
- **Đổi — skill `intake` mục 1.3:** khi bước kế sau tin gom là việc máy chạy tốn quota thay người dùng (ký Khung, mở Mission cho Điều phối viên, thêm Task, soạn bản duyệt lượt worker), câu hỏi phản biện đi qua cửa sổ lựa chọn (`AskUserQuestion`; Codex/Antigravity: bảng đánh số cùng khuôn) và **chờ** trả lời trước bước đó; ghi `RQ-` và hồ sơ sprint vẫn không chờ. Khuôn: ≤ 4 câu một đợt, nhãn ≤ 12 ký tự, 2–4 phương án, khuyến nghị đứng đầu kèm « (Khuyến nghị)» và một dòng lý do, trường dư sang đợt hai, không tự đặt giá trị; lời người dùng chọn trích nguyên văn khi ký. Mục 1 bước 3 thêm ngoại lệ, mục 4 thêm một dòng dấu hiệu sai. Thử áp lực MQ-1/2/3: RED 3/3 trượt, GREEN 3/3 đạt (mỗi ô một lần, Sonnet); hồi quy ON-1, in-16 đạt (`skills/intake/tests/pressure.md`). Chưa bump version, chưa cài lại.
- **Số đo:** `AGENTS.md` 89 dòng, 8838 → 8838 byte (không đổi; đếm byte sau khi chuẩn hóa CRLF thành LF).
- Nguồn: sprint `agent-agile-team:SPR-40` (Cổng 2: Đức ký 30/11 «Ký và cài lại»).

## 0.17.0 (2026-11-28)

- **Đổi — mô tả skill `rust`, `rust-porting` cho danh mục Codex:** Codex cắt mô tả mỗi skill còn khoảng 32 ký tự khi danh mục lớn (đo 28/11 trên phiên qua cầu: 490 skill); câu mở đổi để 32 ký tự đầu có chữ «Rust» («Use when writing Rust code, …», «Use when porting code to Rust, …»), ý còn lại giữ nguyên.
- **Thêm — skill `rust`, reference:** `idioms-and-errors.md` mục huỷ tác vụ async (cờ huỷ, `JoinSet::abort_all`, `tokio::time::timeout`, `Semaphore`, `spawn_blocking` không huỷ được giữa chừng) và bảng lỗi borrow `E0499`, `E0502`, `E0505`, `E0506`, `E0597`, `E0716` → cách sửa; `windows-pitfalls.md` mục quy tắc FFI Win32 (UTF-16 có NUL cuối, kiểm giá trị lỗi rồi đọc lỗi hệ thống ngay sau lời gọi, bọc `HANDLE` có `Drop`, `// SAFETY:` nêu bất biến, gom `unsafe` vào module mỏng). Đoạn mã minh hoạ chưa biên dịch thử.
- **Thử lại:** `skills/rust/tests/retrieval.md` strict 10/10 trên skill_sha mới; `skills/rust-porting/tests/pressure.md` GREEN 3/3 (RED không chạy lại).
- **Số đo:** `AGENTS.md` 89 dòng, 8838 → 8838 byte (không đổi; đếm byte sau khi chuẩn hóa CRLF thành LF).
- Nguồn: sprint OpcOS SPR-103 / `agent-agile-team:SPR-39` (chương trình Rust phần A, đợt trang bị 2).

## 0.16.1 (2026-11-28)

- **Sửa — phát 3 nền tảng (SPR-38 việc 7):** file mẫu `skills/rust/assets/workspace-template/AGENTS.md` đổi tên `AGENTS.template.md` (bộ chép Antigravity coi tên `AGENTS.md` là file luật và loại ra); bảng «Đọc gì khi nào» của `skills/rust/SKILL.md` bỏ liên kết trỏ tới thư mục (bộ chép native không chiếu được), giữ chữ dạng mã. Nội dung kỹ thuật không đổi.
- **Thử lại:** `skills/rust/tests/retrieval.md` chạy lại trên skill_sha mới, strict 10/10.
- **Số đo:** `AGENTS.md` 89 dòng, 8838 → 8838 byte (không đổi; đếm byte sau khi chuẩn hóa CRLF thành LF).
- Lý do lên bản vá: CLI Claude và Codex chỉ chép lại cache khi version đổi; bản 0.16.0 cục bộ đã nằm trong cache trước hai sửa trên.

## 0.16.0 (2026-11-28)

- **Thêm — skill quy trình `rust-porting`** (chuyển mã có sẵn sang Rust): ghi oracle từ bản cũ bằng file golden → port → cổng sáu điều kiện (khớp ca, fmt, clippy `-D warnings`, test, không stub, không dán đáp án) → chạy song song rồi mới tắt bản cũ; khuôn `PORTING.md` (ánh xạ API, ánh xạ test, bug gốc giữ lại, điều kiện tắt). Thử áp lực 3/3 GREEN; RED cũng 3/3 nên kịch bản chưa phân biệt được có/không skill.
- **Thêm — skill `rust`:** ba reference `build-loop.md` (tải một lần rồi `--frozen`, bước tạo `Cargo.lock` lần đầu, thư mục `target` chung theo repo và tách khi chạy đồng thời, giới hạn từng nền tảng), `windows-pitfalls.md` (UTF-16, `\\?\`/UNC, junction, so đường theo thành phần, placeholder đám mây, exe bị khoá, chờ tiến trình con), `project-baseline.md`; `assets/workspace-template/` biên dịch được (bảng lint workspace kế thừa xuống mọi crate, `clippy.toml`, `deny.toml`, CLI chỉ std exit 0/1/2 + `kind`, đối số không phải UTF-8 → `usage`). Quy tắc `.expect()` thống nhất. Thử truy xuất strict 10/10.
- **Thêm — agent `rust-reviewer`** (chỉ đọc, không ghim model) + `method/standards/rust.md`; `code-review` chọn `rust-reviewer` cho diff `.rs`/`Cargo.toml`, ghi đường chạy theo nền tảng (Claude agent gốc; Codex, Antigravity đọc thẻ vai; ngoài Claude không chạy được `cargo` thì «chưa kiểm»); mục `rust-reviewer` trong `tiers/role-catalog.json`. `code-review` thử lại cr-1 và kịch bản mới cr-12.
- **Đổi — `build-fixer`:** cấm «xanh giả» kiểu Rust (`#[allow]` không lý do, `unwrap`/`expect` để qua kiểu, `todo!()`, `.clone()` tắt lỗi mượn, `unsafe`/`transmute`, nới lint).
- **Sửa — số đếm tài liệu và manifest:** 42 skill, 17 agent (README, OVERVIEW, STRUCTURE, `hosts/claude`, manifest Claude/Codex); test đếm agent 16 → 17.
- **Số đo:** `AGENTS.md` 89 dòng, 8838 → 8838 byte (không đổi; đếm byte sau khi chuẩn hóa CRLF thành LF).
- Nguồn: sprint OpcOS SPR-99 / `agent-agile-team:SPR-38` (chương trình Rust phần A, đợt trang bị 1).

## 0.15.0 (2026-11-28)

- **Thêm — luật dễ hiểu và trung thực (`method/communication.md` mục 6):** cách thi hành mục Communication của luật nền máy (`core.md`, mốc 2026-11-28). Giải nghĩa thuật ngữ, mã nội bộ, mã hệ khác và tên tham số ở lần đầu mỗi tin; lỗi tả bằng điều người dùng thấy + việc họ cần làm; khuyến nghị có "vì …"; số kèm lệnh/nguồn đo và nơi chạy; mục **Tự kiểm** (tối đa 5 lệnh chép-chạy, không lệnh ghi/xoá/gửi); việc hoãn ghi chỗ hẹn. Rào **không tô hồng**: không từ tuyệt đối khi chưa đo hết, dòng **Chưa kiểm:**, gọi đúng môi trường (máy cục bộ ≠ production), tự kiểm ≠ nghiệm thu, không tự chấm điểm, vai agent phải xưng là agent. Rào **không quá tay** cho tin 1–3 câu. Học từ cách trình bày của Antigravity (khảo sát 7 tài liệu Antigravity + 5 phiên Claude/Codex), Fable review.
- **Đổi — súc tích ≠ nén mất nghĩa:** `method/communication.md` mục 1 bỏ "để tiết kiệm token"; `skills/response-style` thêm 5 hàng cấm/làm thay (mã hệ khác, lỗi theo nguyên nhân, khuyến nghị không lý do, tô hồng, nhãn môi trường sai), thêm "phần chưa kiểm và nơi đã chạy" vào danh sách không được cắt, cập nhật khối rút gọn cho subagent; vượt trần độ dài không được cắt lời giải nghĩa, "vì …", nguồn số.
- **Thêm — test:** 7 test ở `tests/test_communication_rules.py` khoá mục 6 và khối rút gọn.
- **Sửa — test đỏ do môi trường máy:** `tests/test_tier_hook.py` cô lập 4 biến `AGENT_AGILE_*` của máy; `tests/test_legacy_allowlist.py` và `tests/test_measure_claims.py` không quét thư mục git-ignore (`.worktrees`, `.claude/worktrees`, `.tmp`…). Hook và ngưỡng không đổi.
- **Sửa — danh sách chống rò:** 23 chỗ khớp danh sách từ cấm riêng của máy (chuỗi đường dẫn) trong ghi chú, docstring, dữ liệu test và kịch bản thử của rào `agile_guard`: viết lại ghi chú, ghép chuỗi giữ nguyên giá trị chạy, đổi đường giả trong kịch bản. Hai dòng ghi chú ở file sàn `scripts/agile_guard.py` sửa theo lời cấp của người dùng; hành vi rào không đổi.
- **Thêm — hồ sơ thử** `skills/rust/tests/retrieval.md`, `skills/tauri-desktop/tests/retrieval.md` (strict 7/7 mỗi skill; n = 1, người soạn = người chấm).
- **Số đo:** `AGENTS.md` 89 dòng, 8838 → 8838 byte (không đổi; đếm byte sau khi chuẩn hóa CRLF thành LF).
- **Chưa làm (giữ ý, hoãn sang đợt sau):** ba kịch bản thử mới cho `response-style` — RS-4 báo xong việc (không tô hồng, có Chưa kiểm, mã có nghĩa, việc hoãn có chỗ hẹn, có lệnh tự kiểm), RS-5 chống quá tay (hỏi "xong chưa?" → ≤ 3 câu, không tiêu đề/bảng), RS-6 lỗi theo triệu chứng. Các hàng mới của skill chưa có kịch bản thử riêng.

## 0.14.1 (2026-11-25)

- **Thêm — skill kỹ thuật `rust` và `tauri-desktop`** (commit `577c4aa`), kèm vai executor/verifier trỏ tới. Mục này ghi bù lúc phát hành 0.15.0; theo bảng mục 4.1 thêm skill là mức MINOR, nhưng số 0.14.1 đã dùng nên giữ.

## 0.14.0 (2026-11-25)

- **Thêm — `secure` theo phiên (SPR-37):** người dùng bật bằng `/agent-agile-team:agile secure`, tắt bằng `/agent-agile-team:agile secure off`; `/agent-agile-team:agile stop` tắt cả agile và secure của phiên. Trạng thái hiển thị `agile: … secure ON|OFF session_id=…`.
- **Đổi — rào máy:** khi secure bật, guard chặn theo chính sách; khi secure tắt và trạng thái lành, guard ngủ. Agile BẬT và chế độ `always` của repo đều không tự bật rào. Trạng thái hỏng vẫn chặn 13 mục; agent con không có file phiên thì guard ngủ. Luật dừng bằng chữ vẫn áp dụng. Tài liệu và skill được cập nhật; ghim lại sàn `method/agile.md`.
- **Thêm — kiểm thử đột biến:** thêm `secure-on-ignored`, `flag-includes-agile`, `stop-keeps-secure`, `hook-ignores-secure-off`, `secure-ignores-state-problem`; bỏ `subagent-dormant`.
- **Đổi — phạm vi thay đổi:** `git diff 7c42e2d HEAD --stat` đo 26 file, 600 dòng thêm, 175 dòng xóa trước mục phát hành này.
- **Số đo:** `AGENTS.md` 89 dòng, 8805 → 8838 byte (đếm byte sau khi chuẩn hóa CRLF thành LF).
- **Sửa — test số đo:** giữ nguyên số lịch sử của 0.12.0 và đối chiếu file hiện tại với số đo trong mục phát hành mới nhất.
- **Chưa làm / chưa đo:** thử áp lực lại STOP-1 của skill `running-sprint` trượt 0/2; khoản 4 lệch tiêu chí, sửa khoản 4 ở sprint sau. Mẫu trạng thái cũ còn ở `skills/intake/tests/scenarios.txt` và `skills/closing-sprint/tests/scenarios.txt`; đoạn trích khoảng dòng 162 của `method/agile.md` thiếu `secure off`.

## 0.13.1 (2026-11-22)

- **Sửa — skill `running-sprint` dạy thẻ vai (RQ-435 L2a, điểm 3 của Fable):** `SKILL.md` bước 4.1 và `references/brief.md` mục 1 dặn: khi agile BẬT và giao bằng subagent chung (`general-purpose`, `Explore`, `Plan`), dòng đầu brief là thẻ vai `[AAT role=implementer]` (hoặc `[AAT role=direct]`), không thì hook `tier_hook` chặn `role_tag_required`; giao bằng tên agent có sẵn thì không cần thẻ. Bài kiểm áp lực chạy lại ngày 22/11/2026: OFF-3 2/2, ON-1 2/2, STOP-1 0/2 (trượt tiêu chí 6, ghi đúng, chưa sửa skill; ghi ở `skills/running-sprint/tests/pressure.md`).
- **Sửa — tài liệu alias model (điểm 4 của Fable):** `hosts/claude/README.md` và `docs/INSTALL.md` ghi rõ model tier 4 Claude mặc định `claude-fable-5-2` (alias `fable`) chỉ đo ngày 22/11/2026 ở Claude Code 2.1.325, gói có Fable; máy khác bị từ chối alias thì đổi ô tier 4 của Claude trong `tiers.json` thành `claude-opus-5-5` hoặc khai alias qua `AGENT_AGILE_MODEL_ALIASES`.
- **Sửa — test:** `tests/test_legacy_allowlist.py` bỏ qua `.venv` và `venv` (thư viện bên thứ ba làm test hỏng trên máy có môi trường ảo trong repo).

## 0.13.0 (2026-11-22)

- **Thêm — hook `PreToolUse` `Agent|Task` ép model subagent theo vai (RQ-435 L2a, CO16 đợt 1):** `hooks/hooks.json` thêm hook thứ tư chạy `scripts/tier_hook.py`; chỉ làm việc khi agile BẬT (TẮT thì thoát 0, không ghi gì). Thẻ vai `[AAT role=<vai>]` ở dòng đầu brief, ba agent vai quyết định (`gate-delegate`, `business-reviewer`, `tech-reviewer`), bảng tier hai chế độ (`tiers/role-catalog.json`, `tiers/tiers.defaults.json`, `scripts/tier_resolve.py`, `scripts/tier_setup.py`), biên nhận `tier-receipts.jsonl`. **Máy mới không có OpcOS:** chạy chế độ riêng; lượt vai lõi bị chặn `tiers_file_missing` cho tới khi chạy `python scripts/tier_setup.py` một lần (lý do chặn in đường tuyệt đối tới script); `/agent-agile-team:agile stop` luôn thoát được. Chỉ Claude Code bị ép; cần lệnh `python` trên PATH; alias `fable` đo ngày 22/11/2026 ở một bản Claude Code (đo lại khi đổi bản). Chi tiết: `hosts/claude/README.md`, `scripts/README.md`, `docs/agents.md`.
- **Sửa — `scripts/index.py` giữ nguyên cuối dòng của sổ (kể cả CR-CR-LF):** trước đây đọc rồi chuẩn hoá cuối dòng, nên sổ có cuối dòng CR-CR-LF bị nhân đôi dòng trống khi ghi lại và `--check` báo "chưa cập nhật" dù khối đúng. Nay khối được thay trên văn bản thô: dòng ngoài khối giữ từng byte, dòng trong khối dùng đúng kiểu cuối dòng của dòng dấu mốc; `--check` so nội dung độc lập với cuối dòng. Thêm 4 test ở `tests/test_index.py`. Không đổi phiên bản.
- **Thêm — skill `progress-report` và lệnh `/agent-agile-team:progress-report` (báo cáo tiến độ chuẩn hoá, chỉ đọc; số skill 38 → 39):** đọc theo thứ tự ROADMAP → SPRINTS → REQUESTS → hồ sơ từng sprint → Git, rồi trả một báo cáo bảy phần trong chat (kết luận, tổng quan kèm link sổ gốc, việc đang mở và còn nợ, bảng 5 sprint đã xong, bảng 5 sprint sắp tới, bảng lộ trình tối đa 20 sprint, việc nên làm tiếp). Tên sprint nối đủ mã · phase · số phase · số sprint · tên plan; cột Trạng thái ngay sau Tên sprint kèm trạng thái Git (chỉ có ở máy / đã commit chưa đẩy / đã đẩy chưa gộp main / đã gộp main); mọi hồ sơ có link. Không ghi cứng tier hay model, không lưu file báo cáo, không `git fetch` (dùng `origin` đang có trên máy, ghi rõ khi có thể cũ). Dùng được cả khi agile TẮT. Thử áp lực n = 2 (GREEN 6/6, RED 0/3 vì thiếu khung; dữ liệu giả, chưa thử trên sổ thật ở lần ghi này): `skills/progress-report/tests/pressure.md`. Số phiên bản do người dùng quyết (đề xuất tăng MINOR).
- **Thêm — rule `vr-result-not-pass` (SPR-34, RQ-137, option B):** `check.py` reports (Should fix, exit code unchanged) a VR row of a registered VR table whose Result cell starts with "Not run" (`status.not_run`), or with "Not applicable" (`status.not_applicable`, `NOT_APPLICABLE`) carrying no reason, while `verdict` or `gate_2` is exactly `pass`. Limits: leading word only, registered VR tables only, first Result column only, any locale. Promotion to Must fix is a later sprint. Tests: `tests/test_check_result_cell.py`.
- **Thêm — locale `vi`/`en` cho nhãn máy đọc (SPR-33, 1b):** English entry, additive, no existing Vietnamese behaviour changed.
  - **Label tables:** `labels/vi.json` and `labels/en.json` (same key set) loaded by `scripts/_labels.py` (matchers `key_of`/`exact`/`contains`/`startswith`/`alternation`, `translate()`, `resolve_locale()`); a label of any shipped locale is recognised.
  - **Locale resolution:** `--locale`, sprint front matter, repo `.agile.json`, user config, default `vi` (an old document with no key is `vi`); new `scripts/locale_cli.py` (`status`, `set --scope user|repo`, `--json`) with atomic writes and an ask-once record (`locale_asked`); for `status` and `set --scope user` a non-interactive run never asks and writes nothing (`set --scope repo` writes in any session).
  - **`check.py`:** headings, bold fields, column names, severity keys, conclusion, ask-count, merged-main, cap, ledger and phrase regexes match through `_labels`; English `Blocker` and `Must fix` block like the Vietnamese pair; Vietnamese matching kept as before (cmp.sh: only the hand-written English 1a record differs, intended). New rules `locale-invalid` (Phải sửa), `locale-differs` (Nên sửa), `locale-label-mixed` (Ghi chú); `locale` is a known front matter key.
  - **`init.py`:** `--locale vi|en` renders the Vietnamese templates through `translate()`, writes `locale:` into new sprint documents when not `vi`, records it in a new `.agile.json`, refuses a conflicting `--locale` on an existing sprint folder (exit 2); a plain Vietnamese run is byte-identical. **`index.py`:** writes the open block in the locale of the registry itself, both locales.
  - **Tests:** `tests/test_locale_parity.py` (every valid root and every `broken.json` case run on the Vietnamese original and a twin per shipped locale) and hand-written English golden fixtures in `tests/fixtures/en/` (`tests/test_golden_en.py`), plus tests for labels, `locale_cli`, check, init and index locales.
  - **Known residuals (not in the tables, stay Vietnamese until sprint 4a):** old-scale words (`OLD_VI`, `OLD_CELL`, `OLD_FIELD`, `OLD_SRC_*`), the legacy bulletin alias, grant words of `_agile_rules.py`, Vietnamese HTML-comment hints and example rows in English documents, rule messages and console lines, the pointer sentences of ledger templates.
  - **Skill text applied:** the ask-once step 6 in `skills/agile/SKILL.md` (and one row of its errors table) was applied after the owner's approval on 16/11 (commit `7949864`); pressure test re-run in `skills/agile/tests/pressure.md` (section SPR-33 TK7): GREEN 17/18 on the strict reading over AG-1..AG-8 (new cases AG-6, AG-6b interactive, AG-7 headless, AG-8 status; AG-5 r2 omits the machine-guard clause TK6g failed it for, so 18/18 only on a lenient reading), RED of the new cases 3/8, n = 2, same-family grader.
## 0.12.0 (2026-11-16)

- **BREAKING — autopilot đổi thành agile, mặc định TẮT, bật theo từng phiên (SPR-32, RQ-135; phiên bản 0.12.0):**
  - **Bỏ, không có alias:** lệnh `/agent-agile-team:stop-autopilot` (thay bằng `/agent-agile-team:agile stop`), lệnh `/agent-agile-team:autopilot-goal` (thay bằng `/agent-agile-team:agile-goal`, cùng cách làm), câu dừng `Dừng autopilot.` (nay không còn câu dừng bằng chữ; chỉ `/agile stop` do người dùng gõ). Câu `Thu hồi duyệt thay SPR-NN.` giữ nguyên.
  - **Opt-in:** cài plugin xong, agile TẮT: không tin mở, không `RQ-`, không sổ, không cổng. Bật bằng lệnh người dùng gõ: `/agent-agile-team:agile` (một phiên), `always` (nhớ cho repo), `manual` (người dùng ký cổng), `stop`, `status`. Skill mới `agile` (số skill 37 → 38). `AGENTS.md` rút gọn (97 → 89 dòng, 10238 → 8805 byte); sáu bước và vai/tier chuyển sang `method/agile.md` (đổi tên từ `method/autopilot.md`) và chỉ nạp khi agile BẬT. Hai vùng sàn cứng và luật dừng (năm việc phải dừng và hỏi) vẫn nằm trong `AGENTS.md`.
  - **Trạng thái:** file dấu `.tmp/autopilot.json` bị bỏ (không đọc, chỉ báo một dòng nếu còn). Trạng thái nằm ngoài dự án, trong thư mục trạng thái của hệ điều hành (Windows `%LOCALAPPDATA%\agent-agile-team\state`; nơi khác `$XDG_STATE_HOME/agent-agile-team` hoặc `~/.local/state/agent-agile-team`; ghi đè bằng `AGENT_AGILE_STATE_DIR`), khoá theo phiên (`session_id`) và theo repo. Chỉ hook `UserPromptExpansion` phản ứng lệnh người dùng gõ mới ghi `source: hook`.
  - **Đổi tên biến môi trường và mã:** `AUTOPILOT_GUARD_*` và `AUTOPILOT_LAUNCHER_PATH` thành `AGILE_*` (ai đã đặt biến cũ phải đổi tay); `scripts/autopilot_guard.py`, `_autopilot_rules.py`, `autopilot-hook.sh` thành `agile_guard.py`, `_agile_rules.py`, `agile-hook.sh`; ba `skills/*/references/autopilot.md` thành `agile.md`. Bản ghi cũ (cấp quyền `Bật autopilot`, đầu mục `Bản tin autopilot`, khối `delegation` cũ) vẫn đọc được.
  - **`hooks/hooks.json`:** bốn hook (thêm `SessionStart`, `UserPromptExpansion`), dạng `command: "python"` kèm `args`, chạy thẳng không qua `sh`; hai mục `PreToolUse` không còn `onFailure: "block"` (đã đo: thiếu `python` thì khoá này chặn mọi Bash/PowerShell). Hệ quả: máy không có `python` trong PATH thì rào ngủ và `/agile` không đổi gì (**yêu cầu mới: có lệnh `python` trong PATH**). macOS gốc và Debian/Ubuntu gốc chỉ có `python3`, không có `python`: **dự kiến HỎNG** (hook không khởi động được, rào im, `/agile` không làm gì); chưa đo trên các hệ đó. Windows không cài Git: chưa đo. Rào máy giờ bật theo công tắc agile (BẬT hoặc `always`), không theo file dấu; có thêm luật chống phá công tắc và hạn chờ phân tích 6 giây. Khi agile BẬT, `cd ~`, `cd $HOME` hay `cd` lên tới thư mục nhà (hoặc tổ tiên khác của thư mục trạng thái) bị chặn, và lệnh ghi có đối số `*`/`**` hay `state/…` tương đối sau một `cd` trong cùng lệnh cũng bị chặn (ví dụ `git restore --staged "**/*"`, `tar -czf ../out.tgz *`; `prettier --write "**/*.ts"` thì qua); cách tránh: chạy `cd` thành lệnh riêng, dùng đường tuyệt đối hay `git -C`.
  - **`/agile stop` không thu hồi uỷ quyền:** khác câu `Dừng autopilot.` cũ (thu hồi mọi duyệt thay), `stop` chỉ tắt công tắc và ghi blocker "paused by /agile stop" vào sprint mở; không ghi `revoked_at`. Muốn thu hồi, gõ `Thu hồi duyệt thay SPR-NN.`
  - **Trần phiên chỉ báo:** vượt trần (`session-cap-over`, Ghi chú) không chặn; thiếu dòng `Trần phiên:` hay lệch `sessions_cap` (`session-cap-missing`) vẫn chặn như cũ (chờ Gate Delegate/Đức quyết).
  - **Hồi quy ở Codex và Antigravity:** hai host này không có hook `SessionStart`, nên không bao giờ có dòng `agile: ON|OFF`; ba skill quy trình (`intake`, `running-sprint`, `closing-sprint`) tự loại khi thiếu dòng đó. Kết quả: trong bản này agile **không bật được bằng lệnh chat** ở Codex và Antigravity (bản 0.11.0 chạy quy trình mặc định ở đó). Lối dự phòng, chưa chạy ở hai host: người dùng tự chạy `python scripts/agile_state.py always --project <thư mục dự án>` rồi dán dòng `agile: ON …` mà `status` in ra vào chat (`status` báo `non-hook ON`). Hook cho hai host là việc của sprint sau.
  - **Số đo (kiểm lại ở TK6l):** `AGENTS.md` 97 → 89 dòng; bộ test 3161 test, 0 lỗi, 5 bỏ qua ở bản vá TK6l (mốc sprint 0: 2033 đạt, 14 bỏ qua với pytest 8.4.2 ghim; mốc TK2: 2043 đạt, 4 bỏ qua với pytest 9.0.2); bộ đột biến của sàn 54/54 bị diệt; rào 1888 dòng (rào cũ trên `main`: 1335 dòng); đo bằng Claude Code 2.1.325 (sprint 0 đo bằng 2.1.310); kho 89 lệnh thường với công tắc BẬT: 84 qua, 5 bị chặn nhầm (đều thuộc lớp ký tự đại diện hoặc `state/` tương đối sau một `cd`, đã nêu ở trên). **Rào là lưới phụ chống tai nạn, không phải ranh giới bảo mật** (The guard is a safety net against accidents, not a security boundary): chương trình nào có Bash cùng tài khoản vẫn ghi được file trạng thái.
  - **Rào sau các vòng review (SPR-32, TK6h đến TK6l):** lệnh `claude` được xét theo câu lệnh (token `claude` ở bất kỳ vị trí nào, cờ phiên, prompt bắt đầu bằng `/agile`; prompt đi qua ống `echo`/`tee`/`Tee-Object`/`cat`, heredoc, here-string, nháy `$'…'` của bash); `powershell|pwsh -EncodedCommand` được giải mã rồi xét lại, nhận các tiền tố mà PowerShell 5.1 nhận (`-`, `/`, và ba gạch ngang `–` U+2013, `—` U+2014, `―` U+2015; đã thử các dấu U+2010 đến U+2012, U+2212, U+FE58, U+FE63, U+FF0D: PowerShell không nhận), qua `Start-Process … -ArgumentList` ở cả dạng phẩy (`'-enc','<b64>'`) lẫn MỘT chuỗi (`'-NoProfile -EncodedCommand <b64>'`), và giá trị không giải mã được thì chặn. Còn lọt, đã ghi ở `method/agile.md` mục 5.1 và `HANDOFF.md`: ngôn ngữ khác dựng tiến trình, tên chương trình tính bằng biến, prompt đọc từ file/stdin/biến, nháy `$'\x2f…'` có mã thoát, bộ lọc khác trong ống (`Out-String`, `sort`).
  - **Chưa làm / chưa đo:** file sinh cho Codex và Antigravity chưa tái tạo (bộ sinh nằm ngoài repo); `core.md` vẫn đòi sáu bước khi plugin TẮT; cache cài đặt vẫn là 0.11.0 trong khi `AGENTS.md` được nạp theo checkout.
- **Sửa — `shaping-spec` ô `SC` và `running-sprint/references/brief.md` (hai thẻ learn-skills):** ô `SC` đòi số đếm lấy từ máy ghi đo ở đâu (checkout hay worktree), lệnh, mốc commit và điều kiện làm lệch (EOL, cache), ưu tiên quan hệ bất biến hơn hằng số (thẻ `2026-11-09-shaping-spec-sc-environment`, SPR-64); báo cáo, ảnh, log của `TK` ghi vào thư mục hồ sơ sprint (`paths.sprint_dir`), không vào `.tmp/`, rà secret trước khi ghi (thẻ `2026-11-09-brief-report-in-sprint-dir`). Thử áp lực n = 1, ca cũ chưa chạy lại. Đề xuất tăng PATCH (sửa lời hai skill); số do người dùng quyết.

## 0.11.0 (2026-11-14)

- **Thêm — lệnh `/agent-agile-team:stop-autopilot` và khuôn tin autopilot theo `method/communication.md` (SPR-24):** `commands/stop-autopilot.md` chỉ in câu chuẩn `Dừng autopilot.` hoặc `Thu hồi duyệt thay SPR-NN.` (không ghi hồ sơ, không chạm file dấu, không `--clear`, đối số coi là dữ liệu); `tests/test_commands.py`. `method/autopilot.md` mục 2, 7, 8: tin mở thêm dòng `Chi tiết:` (link), tin dừng và báo cuối mở bằng kết luận, câu hỏi theo bốn phần; dòng "chưa có `commands/`" đổi theo lệnh mới; không đổi nghĩa luật. `skills/intake/references/autopilot.md` điều 6 và `hosts/claude/README.md` đồng bộ; kịch bản áp lực `in-26`/`in-27`. Đóng RQ-106, RQ-122.
- **Đổi — lời dặn cuối của lệnh `/agent-agile-team:autopilot-goal`:** câu "Gửi nguyên khối trên trong chat mới là đặt goal" dễ đọc nhầm là lệnh đã đặt goal; viết lại thành "Dán khối trên vào chat và gửi đi thì mới đặt được goal. Chưa gửi thì chưa có goal nào". Sửa thêm `method/communication.md`: con trỏ tới khuôn tin của `method/autopilot.md` ghi "mục 2, 7 và 8" (tin mở, dừng, báo cuối) thay cho "mục 6 và 7" sai. Không đổi khối `/goal` hay luật.
- **Thêm — lệnh `/agent-agile-team:autopilot-goal` (SPR-27, RQ-131):** `commands/autopilot-goal.md` đọc sprint đang mở rồi **chỉ in** một khối `/goal` (hai điều kiện xong, bốn điều kiện dừng, dòng "Phán quyết", câu cấm push/gộp/tag/sửa file luật trừ khi PLAN có lời cấp, trần lượt từ `Trần phiên:` hoặc bảng `method/autopilot.md` mục 2.1, mặc định 30) để người dùng tự gửi; lệnh không chạy `/goal`, chỉ có công cụ đọc, đối số là dữ liệu. Test mới `tests/test_autopilot_goal_command.py`. Có thể xung đột khi gộp với PR #13 (SPR-24) vì cùng thêm mục ở đầu mục 0.10.0 và cùng tạo `commands/`.

- **Đổi — nợ SPR-21 và SPR-20 (SPR-25):** mẫu `templates/sprint/SPRINT-tiny.md` có mục `Nhật ký quyết định` như mẫu cỡ nhỏ (RQ-109; `check` đã kiểm mục này cho mọi cỡ `SPRINT.md`, test mới `test_tiny_scaffold_has_decision_log_bullet_in_result_part`); `skills/explain/tests/scenarios.txt`: thêm CM-7 (gom nhiều câu hỏi) và CM-8 (việc khó hoàn tác cần diễn giải), bảng chấm CM-1b đòi "đủ hai vế" thay "một câu" (RQ-124, RQ-125); `skills/response-style/tests/scenarios.txt`: bảng chấm bốn ô v1, v2 cho RS-1…RS-3 (phục vụ RQ-121, chưa đổi `SKILL.md`: RQ-121 tách sang sprint riêng, bản ghi vòng thử ở hồ sơ SPR-25). Không đổi mã `check`.
- **Thêm — skill `explain`, mục Tóm tắt cho người không chuyên và luật `plain-summary` (SPR-21).** Luật `plain-summary` (mức Nên sửa) báo SPEC/PLAN tạo từ ngày hiệu lực mà thiếu mục tóm tắt hoặc để rỗng; ngày hiệu lực chốt khi gộp. File chạm chính: `method/communication.md`, `skills/explain/`, `scripts/check.py`, `AGENTS.md` (một dòng trỏ).
- **Thêm — ước lượng tự đưa trong skill `response-style` phải có nhãn (SPR-28, RQ-121):** ước lượng do agent tự đưa (thời gian, chi phí, số lượng) ghi nhãn theo phạm vi; chưa đo thì viết "chưa đo" kèm cách đo, không dùng số suy ra. Có bảng chấm hợp nhất và 4 đề UAT trong `skills/response-style/tests/pressure.md`.
- **Đổi — `intake` và `sizing` (SPR-23, RQ-107, RQ-108):** `intake` bắt trường hợp `.tmp/` chưa nằm trong `.gitignore` trước khi ghi file dấu; ngưỡng nhỏ/vừa dời về `method/sizing.md` mục 3.1, chữ quanh mốc sàn cứng giữ nguyên.
- **Thêm — `check` kiểm model nhật ký quyết định theo bảng tier và cờ `--by-dir` (SPR-22, RQ-111, RQ-115):** `decision-log-missing` kiểm model ghi trong nhật ký quyết định khớp bảng tier; `check --by-dir` tách nguồn phát hiện theo thư mục.

## 0.10.0 (2026-11-13)

- **Sửa — chữ luật quét secret theo quyết định của Đức 13/11 (SPR-20 TK28b):** trước khi đẩy, agent quét secret toàn bộ diff đẩy bằng công cụ sẵn có hoặc tự quét bằng `security-review`/`security-reviewer` kèm dò mẫu khoá và tên file nhạy cảm, ghi kết quả vào báo cáo cuối; nghi ngờ hoặc không quét được thì không đẩy. Không còn đòi công cụ chuyên dụng cài ngoài. `method/autopilot.md` (vùng sàn, ghim băm đổi), `method/conventions.md`.
- **Gỡ, phá tương thích — rào git thường trực và shim (SPR-20 TK21, chưa phát hành; chưa tăng version):** xoá `scripts/git_fence.py`, `scripts/git_shim.py`, `shims/`, `scripts/session-env.sh`, `templates/git-hooks/pre-push`, `templates/protected-repos.example.json`, `method/git-permissions.md` và các test của chúng; `hooks/hooks.json` bỏ khối `SessionStart`; `scripts/autopilot_guard.py` không còn mẫu lệnh git (`push`, `tag`, gộp, `reset --hard`, `branch -D`, `clean -f`, `gh`), không còn lệnh viết lại và quyết định `ask`, chỉ giữ xoá đệ quy ngoài `.tmp/`, `git worktree remove --force`, `git stash -u` và bảo vệ file dấu; `FENCE_FILES` bớt hai file; test đột biến còn tám; ADR 0001 chuyển `superseded`. Vùng sàn (`FLOOR_FILES`, băm vùng), `check.py` và chữ luật dời TK22/TK23.
  - TK21b: mẫu bảo vệ file dấu thu hẹp: `git stash` chỉ bị chặn khi có `-a`/`--all` (`-u` qua); thêm `git clean` có `-f` kèm `-x`/`-X`; xoá `tests/oracle_harness.py` (bộ đối chiếu của rào đã gỡ, không còn ai dùng).
- **Đổi — chữ luật một chế độ autopilot (SPR-20 TK23, chưa phát hành; chưa tăng version):** `method/autopilot.md` viết lại cho một chế độ mặc định bật (tin mở autopilot bắt buộc đầu mỗi sprint và phiên tiếp tục, trần phiên theo công thức cỡ × rủi ro, Gate Delegate ký Cổng 1 và 2, bảy việc luôn chặn, mục "Nhật ký quyết định", `Dừng autopilot.` là lệnh duy nhất); thêm `method/git-conventions.md` (nhánh sprint, tag và commit sao lưu, ba lệnh cấm dạng chữ, bảng hoàn tác 5 ca); `AGENTS.md` và `method/process.md` đổi "cổng của người" thành Gate Delegate (Đạt có điều kiện không mở gộp `main`); skill `intake`, `running-sprint`, `closing-sprint` (và `references/autopilot.md`), `roles/verifier/gate-delegate.md`, mẫu REPORT/SPRINT (mục "Nhật ký quyết định"), `templates/README.md`, `scripts/README.md` đồng bộ chữ; gỡ `AGENT_AGILE_PROTECTED_REPOS` khỏi tài liệu. Vùng sàn đổi chữ: ghim băm và `FLOOR_FILES` đổi ở commit sau của TK23.
- **Đổi — skill `intake`, `running-sprint`, `closing-sprint` theo một chế độ autopilot (SPR-20 TK24, chưa phát hành; chưa tăng version):** `intake/SKILL.md` viết lại phần còn sót của luật cũ (tin gom không chờ trả lời, không hỏi "bật autopilot không", làm thẳng không tin mở, `CQ` do Gate Delegate quyết, phần cần người dồn vào báo cuối); `tests/scenarios.txt` của ba skill thay ca cờ/chế độ/`exclusions`/ruleset/`+nhánh`/`+đẩy-nhánh`/lối tắt (đã bỏ vì hành vi đã bỏ) bằng ca cho luật mới; thử áp lực chạy lại RED (cây `553c1aa`) và GREEN, mỗi ca một chủ thể mới (`claude-sonnet-5-5`): GREEN intake 9/9, running-sprint 4/4, closing-sprint 5/5; `skill_sha` của ba `pressure.md` và bảng `skills/README.md` cập nhật. `n = 1` mỗi ca, cùng họ model.
- **Thêm — luật `check` cho nhật ký quyết định và trần phiên (SPR-20 TK25, chưa phát hành; chưa tăng version):** `decision-log-missing` (REPORT có Cổng 2 duyệt thay mới mà thiếu mục `## Nhật ký quyết định` có dòng đủ ai ký · model · bằng chứng · lệnh hoàn tác) và `session-cap-missing` (PLAN có Cổng 1 duyệt thay mới mà mục `## Ước lượng` thiếu dòng `Trần phiên: <số>`), cả hai Phải sửa, chỉ áp khi `delegation.grant_at` từ 2026-11-13 nên hồ sơ cũ không sinh phát hiện mới.
- **Sửa — vòng sửa gộp sau soát Tech + Security (SPR-20 TK27b, chưa phát hành; chưa tăng version):** `scripts/autopilot_guard.py` chặn thêm `mv`/`robocopy`/`cp -r` vào `.tmp/` rồi xoá, mọi lệnh xoá có đích thuộc `.git`, `Get-ChildItem -Recurse | Remove-Item`, `find -exec rm`, `[IO.Directory]::Delete(…,$true)`, `robocopy /MIR`, `busybox rm` và các lệnh git phá hoàn tác (`reflog expire`, `gc --prune=now`, `update-ref -d`, `push` xoá/ép, `branch -D`); `git stash -u`/`git clean -f` chỉ chặn khi file dấu không bị gitignore (`git check-ignore -q`). `check`: `session-cap-missing` đối chiếu `Trần phiên` với `sessions_cap` và công thức cỡ × rủi ro (`_autopilot_rules.session_cap_formula`; `null` không hợp lệ ở hồ sơ mới), `gate-signer-independence` kiểm `evidence/gate-<N>-verdict.md`, hai luật nhật ký/trần áp cả `SPRINT.md`, khử trùng phát hiện. Chữ luật: Gate Delegate không quyết thay ở (a), (b), bảy mục luôn chặn; đẩy/gộp `main`/tag/phát hành chỉ khi PLAN có lời cấp + Cổng 2 Đạt, kèm kiểm ruleset và quét secret; lời cấp mẫu chỉ là ví dụ. Vùng sàn đổi: `AGENTS.md`, `method/process.md`, `method/autopilot.md`, `tests/test_fence_wiring.py` (băm), `tests/test_mutation_floor.py` (mười đột biến mới) — cần Đức gật 5 ý và nhãn `floor-approved`. Nợ ghi nhận: `core.md` và `~/.claude/CLAUDE.md` còn ghi hai cổng người / push chỉ khi giao rõ — xin 5 ý riêng sau, không sửa trong sprint này.
- **Sửa — vòng sửa sau Cổng 2 Đạt có điều kiện (SPR-20 TK27c, chưa phát hành):** `scripts/autopilot_guard.py` chặn `mv`/`move`/`Move-Item`/`ren`/`Rename-Item`/`robocopy`/`cp -r` có nguồn thuộc `.git` (lỗ hai bước `mv .git .tmp/x/g` rồi `rm -rf .tmp/x` ở lệnh riêng), thêm test ở `tests/test_autopilot_guard_undo.py`; `method/conventions.md` mục 4 thống nhất với luật mới (version do Gate Delegate quyết theo bảng, hiệu lực khi Cổng 2 Đạt; đẩy/PR/gộp chỉ sau Cổng 2 Đạt khi PLAN có lời cấp; `reset --hard` chỉ sau commit sao lưu `backup/<ngày-giờ>`). Version 0.10.0 theo Gate Delegate (tiêu đề này và ba manifest).
- **Sửa — vòng sửa nhỏ sau soát hẹp (SPR-20 TK27d, chưa phát hành):** `scripts/autopilot_guard.py` nhận dạng dính `-Destination:x`/`-Path:x`/`-LiteralPath:x` (lỗ `Move-Item -Path .git -Destination:.tmp/g`), chặn xoá/chuyển sau `cd .git` hay khi thư mục làm việc nằm trong `.git`, glob khớp `.git` (`?git`, `[.]git`), `git -c gc.pruneExpire|reflogExpire*=now` kèm `gc`/`prune`/`reflog`; bỏ `cp` khỏi nhóm nguồn thuộc `.git` (sao chép không phá gì). `method/autopilot.md`: không có công cụ quét secret thì không đẩy (ghi `BR`), thêm phần không chặn được; `method/conventions.md` thêm `branch -D` và nhắc quét secret. Ghim băm vùng `method/autopilot.md` và ba đột biến mới.
- **Sửa — vòng sửa gốc cuối sau soát hẹp lần 2 (SPR-20 TK27e, chưa phát hành):** `scripts/autopilot_guard.py` thay suy đoán theo vị trí token bằng MỘT bộ phân tích tham số PowerShell (`_ps_split`: nhận `-Tên:giá-trị` và `-Tên giá-trị`, tiền tố duy nhất, hoa thường tuỳ ý; tách nguồn/đích/tên mới) dùng chung cho xoá/chuyển/đổi tên/chép (lỗ `Rename-Item .git -NewName:g`); tên mới là `.git` bị chặn; `git -c gc.*expire*=<hạn bất kỳ>` với gc/prune/reflog/maintenance và mọi `--prune=`/`--expire=` bị chặn (không còn liệt kê hạn; `git gc` trần vẫn qua). Thêm test và ba đột biến.

## 0.9.0 (2026-11-12)

- **Đổi, phá tương thích — nguồn distill chỉ ở Workshop (SPR-19):** gỡ `UPSTREAM.md`, `THIRD_PARTY.md`, `docs/updating-from-upstream.md`, mã quét nguồn trong `scripts/check.py` và `tests/test_provenance.py`; gỡ khoá `source`, `source_sha`, `base_sha`, `rewrite_before_public` và `license` dạng danh sách khỏi frontmatter 49 file skill/agent; `NOTICE` còn tên nguồn, dòng bản quyền và văn bản giấy phép. `metadata.roles` là chuỗi ("a, b"). Dự án đọc các file/khoá này phải sửa theo.
- **Đổi — `skill_sha` băm hành vi:** `tree_hash` ở `tests/test_skill_tests.py` bỏ khoá quản trị của frontmatter (`metadata`, khoá nguồn) khỏi băm; vẫn băm `description`, thân và file kèm. Skill chỉ đổi khoá quản trị không phải thử lại.
- **Thêm — test ngược:** `tests/test_no_source_leak.py` (không khoá nguồn ở frontmatter, `roles` là chuỗi, không tên nguồn ngoài `NOTICE`; danh sách tên đọc ngoài repo qua `AGENT_AGILE_SOURCE_NAMES`), `tests/test_root_junk.py`, `tests/test_measure_claims.py` (dời từ `test_provenance.py`).
- **Thêm — cấu trúc repo:** `docs/STRUCTURE.md`, khung `templates/repo-skeleton/` cho repo xưởng; `INSTALL.md` và `GUIDE.md` dời vào `docs/` (con trỏ ngắn ở gốc).
- **Đổi — `closing-sprint` và `running-sprint`:** thư mục tạm của sprint là `.tmp/<SPR-NN>/` và được dọn ở mọi nhánh của menu đóng sprint; nhánh giữ nguyên/bỏ việc ghi `CO` dọn khi PR gộp.
- **Sửa — nội dung skill:** `code-review` mục 5.1 (báo hai lựa chọn sau vòng 3, vòng sau chỉ đọc diff từ mốc trước); `postgres` mục 7–9 (toàn văn `tsvector`, view vật chất hoá, số thứ tự liên tục); `react` mục 8–11 (`useEffectEvent`, form action, `use()`, `React.memo`); `gcp-devops`, `gcp-incident-response` ghi "xem `NOTICE`" thay tên nguồn.

## 0.8.0 (2026-11-12)

- **Đổi — shim git/gh tắt mặc định (SPR-18/TK3, SPR-17/DN2):** `AGENT_AGILE_SHIM` vắng = hook PreToolUse KHÔNG viết lại lệnh Bash/PowerShell ở mọi chế độ quyền; `rewrite` viết lại; `0`/`1` như cũ. Hook `SessionStart` (`scripts/session-env.sh`) chỉ ghi PATH khi `AGENT_AGILE_SHIM=1`; `=0` là công tắc tắt. Test cũ ghim viết lại mặc định ở auto/bypass được đảo.
- **Thêm — rào SPR-16 (chưa nghiệm thu):** gộp nhánh 16c (`claude/spr-16c-session-env`, tức SPR-16/TK12): hook `SessionStart`, shim không gọi vòng khi có hai bản `shims/` trên PATH. Rào autopilot SPR-16 chưa qua Cổng 2; bản này đưa mã vào, chưa khẳng định rào đạt.
- **Sửa — tài liệu:** `README.md`/`README.vi.md` ghi đúng bản 0.8.0 và tình trạng kho; `templates/sprint/PROGRESS.md` mục 6 có hàng tiêu đề sáu cột "Sổ phiên con" (RQ-075).

## 0.7.0 (2026-11-08)

- **Đổi — bỏ `CLAUDE.md` ở gốc:** `claude plugin validate --strict` đỏ khi plugin có `CLAUDE.md` gốc («not loaded as project
  context»). Luật lõi vào Claude Code qua dòng import cấp người dùng như `INSTALL.md` hướng dẫn, hoặc bản ≥ 2.1.277 tự đọc
  `AGENTS.md`; `hosts/claude/README.md` nêu điều kiện và cách `.claude/CLAUDE.md` cục bộ. Test khoá `CLAUDE.md` gốc vắng.
- **Đổi — `agents/README.md` dời sang `docs/agents.md`:** mọi file trong `agents/` thành một agent, nên README cũ hiện
  thành agent rác `agent-agile-team:README` và làm `validate --strict` đỏ. Test khoá: mọi `agents/*.md` phải có
  frontmatter; `.gitignore` bỏ qua `.claude/CLAUDE.md` cục bộ.

Phát hành một lần cho cả ba sprint của RQ-057 (SPR-14, SPR-13, SPR-12) — thêm vai và khoá vai mới, không bỏ gì, nên tăng MINOR
(`method/conventions.md` mục 4.1).

- **Thêm — hai vai T1:** `gate-delegate` (kiểm định: duyệt thay cổng khi được cấp, phiên mới, chỉ đọc hồ sơ) và `advisor`
  (tư vấn: phản biện SPEC/PLAN trước Cổng 1, không viết, không duyệt), có thẻ `roles/verifier/gate-delegate.md`,
  `roles/advisor/advisor.md`, hàng trong `AGENTS.md` và `roles/README.md`, ma trận mẫu chín vai.
- **Thêm — `scripts/check.py`:** khoá vai `gate-delegate` (thuộc `VERIFIERS`, làm `delegation.by` được) và `advisor` (nhóm mới
  `ADVISORS`); cả hai buộc tier T1 (khác → `roles-invalid`). `self-review` khi nhãn `advisor` trùng `analyst`, `architect` hoặc
  `gate-delegate`, hoặc khi nhãn `delegation.by` giữ `advisor`; nhãn `gate-delegate` trùng vai thực thi cũng là `self-review`.
  Hồ sơ không dùng hai khoá này cho kết quả như trước.
- **Thêm — bậc model:** `tiers/README.md` mục 8 tách **bậc model** (1 thấp → 3 cao, chỉ chọn model và effort) khỏi tier
  thẩm quyền T1/T2/T3; vai → bậc; cách tra model id qua bảng tier ngoài repo.
- **Thay đổi — review PLAN:** từ cỡ vừa, Advisor **thay** Tech Reviewer ở lượt review PLAN khi Analyst/Architect chạy ở bậc
  model 2 trên Codex/Antigravity hoặc tác giả PLAN cùng model với Tech Reviewer (`method/process.md` mục 3); `sizing.md`,
  thẻ Tech Reviewer, Architect, skill `plan-review`, `writing-plan` trỏ cùng quy tắc (thử áp lực GREEN chạy lại, `skill_sha` mới).
- **Thay đổi — Researcher:** hợp đồng chỉ tìm kiếm, xem, đọc, tra cứu, trích xuất; mỗi mục kèm trích ngắn và nguồn, không có thì
  "không tìm thấy", không suy diễn; người tổng hợp kiểm lại số dùng để quyết. Mẫu `templates/sprint/BRIEF.md` mục 5.
- **Sửa — test:** `MODEL_NAME` nhận id `gemini-*` có hậu tố effort.
- **Thêm — mở rộng tính năng cho dự án có mã sản phẩm (SPR-13):** `method/feature-expansion.md` — hai không gian mã (sản
  phẩm / dự án), bảng ánh xạ, đối chiếu 13 điểm của một tài liệu BA thật với kết luận giữ / đổi / hỏi, bảng nhân vật → vai
  repo (T3 của dự án ≠ T3 của repo), thứ tự lớp gợi ý cho tính năng full-stack, tên phiên `SPR-NN <tên gọi nhớ>`, chuỗi tìm
  hiểu đọc → tổng hợp → soát → khuyến nghị; mục lục `method/README.md`; nguồn ghi ở `UPSTREAM.md`.
- **Thêm — quy ước mã sản phẩm luôn gạch nối:** `FE-01`, `SCR-033`, `FR-47`; `check` không đọc dạng này, dạng không gạch nối
  (`FE01`) bị báo như mã repo. Không đổi `check.py`, `_common.py`, `.agile.json`; hành vi khoá bằng test
  `test_product_codes_hyphen_ignored`, `test_product_code_without_hyphen_flagged`, ca `id-unknown-prefix-product-code` và fixture
  `tests/fixtures/product-codes/`. Skill `id-convention` mục 2 thêm đoạn trỏ (description giữ nguyên).
- **Thêm — chế độ autopilot duyệt cổng (SPR-12):** `method/autopilot.md` — lệnh chuẩn `Bật autopilot cổng 1|cổng 1+2|chương trình
  … cho SPR-NN …` (hậu tố `+nhánh` cho gộp cục bộ sau Cổng 2 Đạt), `Dừng autopilot.`, `Thu hồi duyệt thay SPR-NN.`; Gate
  Delegate phiên mới là người ký duy nhất, phiên điều phối không ký; danh sách loại đóng 13 mục; sổ phiên con; tạm dừng ≠ kết
  thúc; file dấu `.tmp/autopilot.json`. `AGENTS.md` bước 2/5 gộp câu duyệt thay lặp và trỏ autopilot (108 dòng, 9 901 byte);
  `method/process.md` mục 3, `method/sizing.md`, `roles/README.md` trỏ cùng chỗ.
- **Thêm — `scripts/check.py`:** khoá tuỳ chọn của `delegation` (`level`, `program`, `exclusions`, `channel`, `orchestrator`,
  `sessions_cap`); kích khi `grant` bắt đầu `Bật autopilot` hoặc có khoá mới; báo `gate-delegation-invalid` khi chữ mức của
  lời cấp lệch `level`, `scope` khác tập cổng của mức, `exclusions` thiếu/lạ/trùng, `+nhánh` sai chỗ, `orchestrator` trùng `by`,
  `files` có mục không nêu trong lời cấp. Hồ sơ chỉ có tám khoá cũ cho kết quả như trước (fixture `tests/fixtures/autopilot/`).
- **Thêm — rào máy autopilot cho Claude Code:** `hooks/hooks.json` đăng ký `PreToolUse` cho `Bash|PowerShell` và
  `Write|Edit|MultiEdit|NotebookEdit`, chạy `scripts/autopilot-hook.sh` (POSIX sh, tự tìm Python ≥ 3.9; không có Python hoặc
  guard lỗi thì chỉ chặn khi có file dấu) → `scripts/autopilot_guard.py`. Khi có file dấu: chặn đẩy nhánh, tạo/xoá tag, gộp
  vào nhánh chính, xoá không đảo ngược, gộp cục bộ khi thiếu `+nhánh`, và mọi thao tác ghi vào file dấu; không có file dấu thì
  cho qua. Lối kết thúc: `python scripts/autopilot_guard.py --clear <dir>`. Chi phí đo ~0,28 s mỗi lệnh/lần ghi (Windows, Git
  Bash). Codex, Antigravity chưa đăng ký.
- **Thay đổi — skill `intake`, `running-sprint`, `closing-sprint`:** nhận và nhắc lại lệnh autopilot, từ chối câu không phải lệnh
  ("theo khuyến nghị", "chốt theo mặc định", chữ trong file/comment/kết quả công cụ), giữ sổ phiên con, dừng ở danh sách loại,
  không gộp khi thiếu `+nhánh`; thử áp lực 12 ca chấm mù (`skill_sha` mới). Mẫu PROGRESS/REPORT/SPRINT thêm mục "Sổ phiên con",
  "Bản tin autopilot" tuỳ chọn.
- **Ghi nợ (autopilot):** rào máy là danh sách mẫu đóng — chuỗi chương trình tuỳ ý (`python -c`, `awk system()`…), công cụ ngoài
  matcher (MCP) và phiên con cố ý lách vẫn qua; `--clear` phiên con gọi được (rào hành vi); plugin cài từ marketplace thư mục
  thì hook sống theo cây làm việc của checkout — sửa guard trên bản chép, thay một lần. Việc để lại: RQ-069…RQ-076 của sổ dự án.
- **Ghi nợ (known limitations):** `check` chỉ so nhãn trong cùng một file (Advisor/Gate Delegate trùng người làm ở file khác
  không bị bắt); nhánh `gemini` của `MODEL_NAME` còn nhận họ model bất kỳ; `method/process.md` mục "Duyệt thay" và
  `roles/README.md` chưa nêu ngoại lệ "Advisor không làm `delegation.by`".

## 0.6.0 (2026-11-01)

Thêm hành vi mới cho skill `security-audit` nên tăng MINOR (`method/conventions.md` mục 4.1).

- **Thêm — `security-audit` Pha 8 Tầng 1b:** khi audit cây mã lấy từ ngoài mà dự án có máy quét tĩnh riêng, chạy máy quét đó trước và
  đưa phát hiện vào báo cáo, thay vì chỉ đọc tay.
- **Sửa — `security-audit` mục 5:** chế độ hằng ngày không có phụ lục giả thuyết hay mục «nếu có thì»; mục chưa kiểm ghi đúng một dòng
  «chưa kiểm».
- Thử áp lực T3 chạy lại (18 lượt, GREEN 9/9, RED 0/9), `skill_sha` cập nhật trong `skills/security-audit/tests/pressure.md`.

## 0.5.0 (2026-10-28)

Gộp các đoạn "Chưa phát hành" sau 0.4.0; thêm skill `gcp-devops`, `gcp-incident-response`, `rag-pageindex` nên tăng MINOR (`method/conventions.md` mục 4.1).

- **Sửa — kiểm duyệt thay (`scripts/check.py`):** khi `gate_N_mode: delegated` và cổng đã kết luận, `check.py` đòi `risk_tags` khai
  hợp lệ (danh sách chuỗi; áp cho mọi tài liệu có cổng duyệt thay, kể cả SPEC) và đòi `delegation.by` giữ ít nhất một vai kiểm
  định (`business-reviewer`, `tech-reviewer` hoặc `*-specialist`, vai chuyên đề phải thuộc danh sách chuyên đề đã liệt kê) có tier T1 trong
  `roles` của PLAN, REPORT hoặc SPRINT (SPEC không bị đòi). Cũng khi `gate_N_mode: delegated`, khoá lạ trong khối `delegation` được báo cả khi cổng còn mở (`pending`): chỉ khoá lạ đầu
  tiên, một lần cho mỗi tài liệu. Khối `roles` và luật `self-review` cũng chỉ nhận bốn chuyên đề đã liệt kê (tên khác bị báo vai lạ). Cổng `human` không đổi.
- **Sửa — quét thư mục sprint:** `check.py` không còn tính `evidence/` cạnh tài liệu sprint; thêm cờ `--include-evidence` để
  quét lại như cũ (không dùng cùng `--self`); tên tài liệu sprint được so đúng hoa thường.
- **Thay đổi — mẫu PROGRESS và SPRINT:** cột "Vai · tier · model · effort" thay cho "Vai · tier · model"; effort là số 1–5
  (`method/effort-scale.md`), chưa giao thì ghi `—`.
- **Ghi nợ (known limitations):**
  - các `tests/pressure.md` giữ lệ ghi `model:` hiện có (id model cụ thể trong 33 file), chưa chuẩn hoá thành nhãn trung tính;
  - chưa chạy lại ca đo `in-3` của skill `intake` (lần chấm gần nhất: Đạt một phần, n = 1) và chưa dựng lại rubric riêng của ba
    phép thử routing A/B/C; chỉ còn đề bài và bảng kỳ vọng ở `skills/intake/tests/`;
  - tên cột cũ "Vai · tier · model" còn trong vài tài liệu phụ (`skills/closing-sprint/references/preflight.md`,
    `method/process.md`, `roles/verifier/dual-review.md`, `tiers/README.md`), sẽ đồng bộ ở đợt sửa tài liệu luật.
- **Review nhiều lớp:** skill mới `hooks-guardrails` (hook xác định cho ba harness, không hook gọi model, script
  `protect_paths.py`); `code-review` đọc `REVIEW.md` của repo từ mốc gốc, hội tụ cho review toàn nhánh, nhãn `có từ trước` và năm
  kết cục của phát hiện, bảng bậc rủi ro → người duyệt đọc gì; `verify-before-done` bốn bậc cổng và ảnh cạnh thiết kế; `web-qa` chế
  độ So thiết kế; `security-review` luật đóng phát hiện; `eval-harness` mục chấm lại reviewer (incident → eval, shadow);
  `deployment` và `closing-sprint` hậu kiểm "tầng nào lẽ ra bắt", thân PR có rủi ro còn lại. 33 skill, 13 agent. Không đổi sáu bước,
  hai cổng, tier hay `check`. Mức phiên bản **đề xuất MINOR**, chủ quyết khi nghiệm thu.

## 0.4.0 (2026-10-23)

Gộp các đoạn "Chưa phát hành" sau 0.3.1: hồ sơ vai và thang effort (schema 2), phân loại tác vụ và effort (ứng viên),
giấy phép MIT, bài học lập PLAN lớn, bổ sung quy trình. Mức MINOR do chủ sản phẩm chốt (22/10); sửa nhãn phiên bản lệch (RQ-011) cùng lượt.

**Hồ sơ vai và thang effort 1–5:** bảng tier schema 2 cộng thêm (schema 1 vẫn
hợp lệ) có `effort_scale`, `fallback`, effort số theo tier và theo vai; thang ở `method/effort-scale.md`; ma trận mẫu
`tiers/ROLE-MATRIX.example.md`; vai Researcher (T3); khuyến nghị T1 và duyệt thay có máy kiểm (mặc định tắt); Brief 4 ô ở `intake`,
Kết luận SPEC có rủi ro; luật `task-order`, `task-gap`, `plan-goal-block`; mẫu PLAN ba nhãn; `writing-plan` có checklist 11 ô.

**Giấy phép MIT, repo công khai:** `LICENSE` chuyển sang giấy phép MIT (Copyright (c) 2026 Nguyễn Quang Đức); trường `license` ở `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` và `.claude-plugin/marketplace.json` đổi từ `UNLICENSED` sang `MIT`; `NOTICE`, `README.md`, `README.vi.md`, `INSTALL.md`, `THIRD_PARTY.md`, `UPSTREAM.md`, `docs/standardization.md` bỏ câu "private"/"giữ mọi quyền". `.agile.json` giữ `visibility: private` vì khai báo đó nói về nơi đặt hồ sơ dự án (`artifact_root` là `.`), không phải trạng thái GitHub.

**Phân loại tác vụ và effort:** method candidate có sáu trục, difficulty/effort riêng,
default medium và human override từng field; notice trước thay đổi, ba repair cycles có oracle và
handoff giữ counters. Checker/template opt-in schema 1 + manifest độc lập; 36 synthetic cases chuẩn
bị, chưa pilot. Giữ baseline tier, ngưỡng coverage/denylist, native capabilities của môi trường và hai
cổng. Hồ sơ: `docs/plans/2026-10-12-task-routing/`; migration: `docs/MIGRATION.md` mục 5.
Luật lõi/skill pressure/reviews/pilot/release có trạng thái riêng; chưa promotion.

- **2026-10-12:** thẻ `roles/verifier/dual-review.md` phân biệt lượt review với vòng thực hiện sửa có kiểm chứng; sau vòng sửa ba còn kẹt hoặc regression thì dừng assignment và bàn giao, giữ counter và chỉ định người dùng. Hồ sơ và review: `docs/plans/2026-10-12-task-routing/`.
- **2026-10-12:** nối `intake`, `writing-plan`, `running-sprint` và `token-economy` với hợp đồng phân loại/effort/notice hiện có; `running-sprint` giữ trần ba lần sửa có kiểm chứng và lịch sử bàn giao. Intake có bằng chứng một phần; ba candidate còn lại chưa kiểm chứng hành vi sau giới hạn ngân sách của người dùng. Không kế thừa kết quả thử của bản cũ cho bản mới, không phát hành hoặc đổi file luật đang chạy.

**Bài học lập PLAN lớn:** `writing-plan` mục 6b (hợp đồng bàn giao trước fan-out, tự kiểm chứng mã trước review, đồng bộ chéo sau mỗi lần sửa, trần 2–3 vòng review, PLAN ngắn) và `plan-review` mục 10 (re-review hẹp theo diff, trần vòng, phân loại phát hiện theo nguồn, bắt buộc `file:dòng`). Nguồn: chuỗi năm sprint nội bộ (10 vòng, 82 phát hiện, khoảng 15 triệu token). Không đổi sáu bước, hai cổng hay tier.

**Bổ sung quy trình:** nối thẻ Analyst đến quy trình; đưa thẻ vai vào brief và giữ
người cung cấp nguồn cùng tình trạng kiểm chứng qua bàn giao. Không thêm script, không đổi sáu bước,
hai cổng hay tier. Đã kiểm hành vi bằng tình huống mô phỏng và review độc lập; kết quả một lượt không
chứng minh độ tin cậy tổng quát.

## 0.3.1 (2026-10-14)

Gắn `.mcp.json` cho `pageindex-mcp` (SPR-13, repo dời về thư mục plugins của hệ chủ); không đổi luật lõi hay skill.
Bản phát hành để cache plugin theo kịp nguồn; phần "Chưa phát hành" phía trên vẫn chưa vào bản nào.

**MCP đi kèm plugin:** thêm `.mcp.json` khai `pageindex-mcp` theo thư mục lấy từ biến `PAGEINDEX_MCP_DIR` (tên biến trung tính do plugin định nghĩa); INSTALL mục 5 có ghi chú.

## 0.3.0 (2026-10-05)

SPR-04 — nội dung Đợt 2 (phần mới), luật bậc việc đơn giản / phức tạp, sổ tập trung, quy tắc số phiên
bản, viết lại phòng sạch 7 đích private, trả nợ máy kiểm của SPR-02. Mức MINOR theo `method/conventions.md` mục 4.1: thêm
skill, agent và luật tương thích ngược, dự án cũ không phải sửa gì (phân vân → chọn mức cao hơn: chưa có thay đổi gãy nào).

- **Tiếp nhận và làm thẳng:** một tin gom nhắc mục tiêu, phản biện có đề xuất, bậc/rủi ro từng việc và hỏi mở sprint;
  chờ xác nhận rồi mới ghi yêu cầu. Bậc làm thẳng không có hồ sơ; định nghĩa thao tác không đếm tự kiểm/test đi kèm,
  giữ sàn cỡ cho sửa luồng/tính năng/rủi ro, cấm chia một mục tiêu để né sprint. Đồng bộ role, REQUESTS mẫu/sample,
  sizing/process và hướng dẫn nâng cấp. Intake QA cùng model: baseline 2/6 → GREEN 6/6 (`n = 1`); thước `in-4` sửa sau
  quan sát để tránh hỏi lại lời giao, giới hạn ghi trong file thử.
- **Tài liệu và giới thiệu:** bổ sung lỗi cài/cập nhật, nâng cấp `0.1`/`0.2` → `0.3.0`, tổng quan và chuẩn hoá;
  trang giới thiệu được quản lý ở repo riêng, ảnh quy trình PNG và nội dung theo hai luật mới. Gói này không chứa site.
- **Model thử skill:** máy kiểm chấp nhận tên GPT có phiên bản, giữ chặn placeholder; test hồi quy GPT thấy đỏ trước
  sửa và xanh sau sửa. Ba manifest đồng bộ `0.3.0`; không thay ngưỡng coverage hay config kiểm thử.
- **Sửa sau review phát hành:** "làm luôn" chỉ thúc tiến độ, không miễn sprint/vùng rủi ro; cần người dùng nói rõ
  "không cần sprint" cho đúng việc hoặc việc đủ điều kiện làm thẳng. Thu hẹp cam kết nâng cấp thành tương thích hình
  hồ sơ, nêu nội dung có thể cần sửa. Siết hình ID GPT: một major 1–99, minor 0–99 tuỳ chọn, đúng một family;
  đây là kiểm định dạng metadata, không thay bằng chứng model thật sự chạy hay khoá danh sách phiên bản hiện tại.
- **Ranh giới đầu vào và tin tiếp nhận:** nhãn `external_input` áp khi thêm/đổi ranh giới nhận và xử lý dữ liệu
  không tin cậy; trường UI có sẵn không tự tạo nhãn, chưa loại trừ tác động bảo mật vẫn nâng lớn. Tin tiếp nhận phải
  được viết nguyên văn trong lượt hiện tại; câu hứa "sẽ gửi tin gom" chưa phải sản phẩm tiếp nhận.

- **Bậc việc** (`TK2`): việc **rất nhỏ** một `SPRINT.md` hai phần (Kế hoạch, Kết quả), việc **nhỏ** một `SPRINT.md`
  bốn phần, từ cỡ vừa bốn tài liệu; `init --tiny` và `init --size small`, mẫu `templates/sprint/SPRINT-tiny.md`, luật
  `check` `sprint-size-mismatch`, `method/sizing.md` mục 5 đối chiếu luồng orch ↔ bậc việc ↔ cổng; hai sprint mẫu mới ở
  `samples/order-desk/`. `AGENTS.md` đổi đúng một câu (bậc nhỏ và rất nhỏ); sprint cũ dạng một file bốn phần cỡ rất nhỏ vẫn
  hợp lệ.
- **Sổ tập trung** (`TK3`): khoá `ledger.project` ở `.agile.json`, biến môi trường `AGENT_AGILE_LEDGER` (mẫu đường, máy cấp),
  khuôn `templates/registry/LEDGER.md`, bốn luật `check` (`ledger-missing-row`, `ledger-stale`, `ledger-unreadable`,
  `ledger-unconfigured`), `method/process.md` mục 11 "Ghi sổ tại cổng". Dự án không khai khoá thì không áp.
- **Phương pháp** (`TK4`): `method/review-gate.md` (cổng review bốn pha), `roles/verifier/dual-review.md` (hai reviewer
  độc lập cho việc có `risk_tags` `rules` / `secret` / `auth`), `method/process.md` mục 6.1 (thiết kế vòng lặp),
  `method/evidence.md` mục 8 (cổng giao hàng, luật văn bản không hook), `skills/verify-before-done/references/loop.md`,
  luật giữ spec sống ở `templates/registry/feature-spec.md`.
- **Thẻ vai và skill quy trình** (`TK5`): thẻ Architect và Implementer (tìm cái có sẵn, theo phong cách file đang sửa, lát
  giao được độc lập); `intake` (luật nghiệp vụ không đọc được từ mã, tiêu chí nghiệm thu quan sát được), `shaping-spec`
  (+ `references/spec-mining.md`, một `FR` một hành vi), `tdd` (ca biên bắt buộc có test), `verify-before-done`,
  `running-sprint` (nhắc ghi sổ ở cổng); mỗi skill sửa có RED/GREEN và `skill_sha` mới.
- **Chuẩn code** (`TK6`): `method/standards/` — 7 chuẩn chung `common/`, `python.md`, `typescript.md`, `react.md`, `web.md`,
  bảng đối chiếu chuẩn ↔ skill; thẻ Implementer và Tech Reviewer trỏ tới, **không** nạp vào `AGENTS.md`.
- **Sáu agent mới** (`TK7`): `code-explorer`, `code-reviewer`, `test-analyzer`, `typescript-reviewer`, `react-reviewer` (chỉ
  đọc) và `build-fixer` (agent **duy nhất được sửa file**, T2); mỗi agent chạy thử trên fixture, `tests/fixtures/agents/`.
- **Bốn skill mới và phần bổ sung** (`TK8`, `TK9`): `react` (+ `references/testing.md`), `frontend` (+ `references/vite.md`),
  `e2e-testing` (+ `references/ai-regression.md`), `eval-harness`; `web-qa` (chỉ báo cáo, ranh giới và nhiệm vụ khám phá,
  cách đếm điểm, kiểm lại sau sửa), `code-review` (+ `references/duplicates.md`, sửa kèm test hồi quy là một lựa chọn),
  `closing-sprint` (phần ship, cổng CI của đúng commit, đề xuất mức phiên bản), `token-economy` mục 7 (truy xuất lặp);
  thẻ QA mục 9 (đo và ghi coverage); thẻ chuyên đề frontend mục 9 (a11y WCAG 2.2 AA).
- **Viết lại phòng sạch** (`TK10`): `bug-triage`, `adr`, `database-migrations/references/rehearsal.md`,
  `closing-sprint/references/release-notes.md` và `preflight.md`, bảng phủ `FR` → `VR` của thẻ QA, bốn ô "Bắt gì" của
  `scripts/README.md`: bản cũ gỡ khỏi cây trước, người viết mới chỉ nhận danh sách ý dạng cụm danh từ, để lại nhật ký đường
  đã đọc; 8-gram so với cả gốc private lẫn bản trước đó bằng 0 trên phần viết lại, sau khi loại stoplist cụm chung. Nguồn
  ghi dạng `concept:`; `THIRD_PARTY.md` mục 3 trống.
- **Đính chính (2026-10-04):** mục `0.2.0-dev` bên dưới ghi 7 đích đó "chưa đạt quy trình phòng sạch, phải viết lại thật
  sự trước khi công khai" — đúng tại thời điểm đó; từ `0.3.0-dev` câu này không còn đúng, 7 đích đã viết lại phòng sạch ở
  `TK10` và không còn file nào chờ viết lại. Mục `0.2.0-dev` giữ nguyên vì changelog chỉ thêm.
- **Nội dung thêm cho skill tham chiếu** (`TK11`): `github-ops`, `database-migrations`, `error-handling`, `fastapi`, `python`,
  `worktrees`, `deployment`, `postgres` thêm phần còn thiếu, mỗi skill chạy lại truy xuất bộ câu cũ.
- **Máy kiểm** (`TK12`): `tests/test_skill_tests.py` bỏ miễn theo ngày — **mọi** file thử phải có `skill_sha` và `tier`
  (ca đột biến với file ngày 2026-10-01 và 2025-01-01); `result` và `model` theo danh sách trắng; phép kiểm 8-gram nhận mọi
  cách viết, buộc điều kiện "loại stoplist"; luật `check` về nhãn mức kiểu nguồn; fixture `security-audit` đổi sang giá trị giả không khớp mẫu khoá thật; `writing-skills` thống nhất
  một quy ước "sửa lưới" và mục nạp bản worktree.
- **Thử truy xuất và định tuyến** (`TK13`): 13 skill tham chiếu (`react`, `frontend`, `e2e-testing`, `adr`, `api-design`,
  `postgres`, `github-ops`, `database-migrations`, `error-handling`, `fastapi`, `python`, `worktrees`, `deployment`) thử truy
  xuất bằng bộ câu mới do QA độc lập soạn, kỳ vọng ghi trước khi đọc skill, hai lượt: lượt 1 thấy 12/13 skill dưới ngưỡng (chỉ
  `adr` đạt; không câu nào Không đạt — skill thiếu nội dung, agent không bịa), `references/` được bổ sung có nguồn rồi chạy lại
  bộ câu mới ở lượt 2, kết quả vẫn 12/13 skill dưới ngưỡng (chỉ `adr` đạt) — để lại sang sprint sau, đổi cách đo trước khi vá
  tiếp; định tuyến 21 câu (12 câu ranh giới, đủ 5 cặp dễ nhầm) đối chiếu danh mục 49 mục; `n = 3` cho 5 skill
  (`writing-skills`, `closing-sprint`, `bug-triage`, `security-audit`, `web-qa`).
- **Quy tắc số phiên bản** (`TK15`): `method/conventions.md` mục 4.1 (MAJOR · MINOR · PATCH, bốn điều đi kèm); agent đề xuất
  mức tăng kèm lý do ở Cổng 2, người dùng quyết.
- **Dấu vết và tài liệu** (`TK14`): `UPSTREAM.md` — khối Đợt 2 thành khối chốt có bảng thành phần đã distill, bảng nguồn theo
  skill/agent và thành phần ngoài skill, mục "Đợt 3 — dự kiến"; `NOTICE` (superpowers-lab thành nguồn đã dùng),
  `THIRD_PARTY.md` mục 1; số đếm **32 skill, 13 agent** (agent chỉ đọc, riêng `build-fixer` được sửa) ở `README.md`,
  `README.vi.md`, `GUIDE.md`, `agents/README.md`, `skills/README.md`, `hosts/claude/README.md` và mô tả 3 manifest; dòng trỏ
  ở `method/README.md`, `roles/README.md`.
- **Hai vòng sửa sau review tổng thể** (`fix-1`, `fix-2`): `dual-review` nối vào luồng chính (`process.md`);
  ngoại lệ bảo mật (phát hiện tin cậy 5–6) vào danh sách chính "cần kiểm" ở cổng
  review và ở agent; `closing-sprint` so mốc với HEAD sau Cổng 2 là `sha7` của menu, tách nhãn CI không có / chưa chạy; tự
  kiểm chỉ hợp lệ ở cỡ rất nhỏ — cỡ nhỏ trở lên `qa` trùng nhãn người làm vẫn là Phải sửa dù có khai (`severity.md`,
  `roles/README.md`, `evidence.md`, `templates/README.md`), và chữ về `check` nói đúng khả năng thật (bắt khi không khai, hoặc
  khai mà `verdict: pass`); `check` không in traceback khi `.agile.json` sai hình; `description` của `closing-sprint` và
  `database-migrations` viết lại phòng sạch (đo 8-gram 0 hai mốc, sau khi loại stoplist cụm chung); `adr` điểm 3 chỉ cho ADR
  lúc PLAN, `preflight.md` ô lớn × `high` thêm reviewer kỹ thuật thứ hai; `docs-sync` chỉ sửa thân PR sau khi người dùng
  chọn push + PR.
- Phiên bản các manifest (`.claude-plugin`, `.codex-plugin`, `marketplace.json`) lên `0.3.0-dev`.

## 0.2.0-dev

Chưa phát hành. SPR-02 — làm cứng Đợt 1 (phần nội dung mới của Đợt 2 chưa làm, xem `UPSTREAM.md` mục "Đợt 2 —
dự kiến").

- Mốc Đợt 2: khối "Đợt 2 — chốt SHA 2026-10-03" và một dòng nhật ký kiểm cho 20 nguồn repo ở `UPSTREAM.md`;
  `ccusage` đổi tên chủ thành `ccusage/ccusage` (`UPSTREAM_OWNERS` giữ cả `ryoppippi`). Bảng nguồn theo
  skill/agent ghi đúng `ef648e01` cho 7 mục đã viết lại sâu, `postgres` thêm nguồn thứ hai
  `agents/database-reviewer.md`; `docs/updating-from-upstream.md` mục 4 nói rõ `base_sha` giữ nguyên khi đổi
  `source_sha`.
- Viết lại sâu 9 mục "gọn" của Đợt 1 có nguồn công khai, đối chiếu ECC `ef648e01` (và Superpowers `8ca22dba`
  cho `diagnosing.md`): `deployment` (+ `references/docker.md`), `fastapi`, `postgres` (+
  `references/diagnostics.md`), bốn agent `fastapi-reviewer`, `database-reviewer`, `comment-analyzer`,
  `rag-pipeline-reviewer`, và `writing-skills/references/diagnosing.md`.
- Viết lại 7 đích từ danh sách ý lấy từ nguồn private, có mang một số câu chữ nguồn; 8-gram bằng 0 sau khi loại stoplist 45 cụm chung (trước khi loại: còn cụm trùng ở 5/7 đích); chưa đạt quy trình phòng sạch, phải viết lại thật sự trước khi công khai (`CO2`, `RQ-021` ở hồ sơ riêng của chủ repo):
  `bug-triage`, `adr`,
  `database-migrations/references/rehearsal.md`, `closing-sprint/references/release-notes.md` và
  `preflight.md`, bảng phủ `FR` → `VR` của thẻ QA, bốn luật truy vết trong `scripts/README.md`. Cờ
  `rewrite_before_public: true` không còn ở skill hay agent nào.
- Thử áp lực nền (RED rồi GREEN) cho `intake`, `shaping-spec`, `writing-plan`, `running-sprint`,
  `closing-sprint`, `bug-triage`, và cho `security-audit`, `web-qa`; thử truy xuất cho 10 skill tham chiếu
  (`adr`, `api-design`, `database-migrations`, `deployment`, `error-handling`, `fastapi`, `github-ops`,
  `postgres`, `python`, `worktrees`); thử định tuyến 14/14. Cả 28 skill giờ có tệp thử đã chạy
  (`skills/README.md` mục 4).
- `tests/test_skill_tests.py`: máy kiểm tệp thử — skill kỷ luật có `pressure.md`, skill tham chiếu có
  `retrieval.md`, `result`/`model`/`date` hợp lệ, `skill_sha` khớp băm cây skill trừ `tests/` (skill đổi sau
  khi thử thì đỏ; `git` có mà lỗi thì đỏ, chỉ thiếu lệnh `git` mới skip); có ca đột biến cho trạng thái chưa chạy
  (kể cả giá trị mở đầu bằng dấu câu như `(pending)`), `date`, thiếu `skill_sha`/`tier`, và ca repo git tạm cho
  phép băm cùng cho kiểm thiếu tệp thử theo `metadata.kind`.
- Phiên bản các manifest (`.claude-plugin`, `.codex-plugin`, `marketplace.json`) lên `0.2.0-dev`. Số đếm không
  đổi: 28 skill, 7 agent.

## 0.1.0-dev

Chưa phát hành.

- Khung repo: cây thư mục, luật lõi dạng khung, manifest khung cho Claude và Codex, con trỏ cho
  Antigravity, hợp đồng hai điểm cắm `AGENT_AGILE_TIERS` và `AGENT_AGILE_DENYLIST`, test đồng bộ version.
- Distill Đợt 1 (SHA chốt 2026-10-01): 28 skill phẳng trong `skills/` chia 5 nhóm — Quy trình (6),
  Kỹ thuật (12, trong đó 10 skill tham chiếu `metadata.kind: reference`), Kiểm định (6), Giao tiếp & tối
  ưu (3), Meta (1) — và 7 agent reviewer chỉ-đọc trong `agents/`. Nguồn: Superpowers, ECC, gstack (MIT),
  bộ skill quy trình private (gốc không giấy phép, gắn `rewrite_before_public: true` ở 4 skill), nguồn khái
  niệm chỉ lấy ý. Mỗi skill/agent ghi `source`, `source_sha`, `license` (và `base_sha` khi có) trong
  frontmatter.
- Dấu vết: `UPSTREAM.md` (bảng nguồn theo từng skill/agent), `NOTICE` (bản quyền MIT của Superpowers, ECC,
  gstack, Supabase Agent Skills), `THIRD_PARTY.md` (nguồn chỉ lấy ý, danh sách file phải viết lại trước khi
  công khai), `docs/MIGRATION.md` (tên cũ → tên mới).
- Mẫu: SPEC thêm mục "Đổi hợp đồng / giao diện" và dấu delta `(sửa …)`/`(bỏ …)`; spec sống ghi cách gộp
  delta Thêm / Sửa / Bỏ ở Bước 5; REPORT mục Review & Retro đọc lại `Phán quyết:` và rà nợ `CO`. Thẻ QA thêm
  bảng phủ `FR` → `VR` theo tầng test thấp nhất. `pytest` gom thêm test trong `skills/`.
- Thử áp lực bắt buộc cho skill kỷ luật/quy trình (`tests/pressure.md`); skill tham chiếu miễn ở Đợt 1,
  Đợt 2 thêm `tests/retrieval.md`.
- Vòng sửa 1 sau kiểm định Đợt 1: nợ `CO` chuyển thành dòng `RQ-` trong REQUESTS ngay khi ghi REPORT (retro
  chỉ đọc khối "Đang mở"); luật `leak-denylist` khớp nguyên từ cho mục chữ, chuỗi con cho mục đường dẫn;
  `tests/test_provenance.py` kiểm nguồn gốc mọi skill/agent với `UPSTREAM.md`, `THIRD_PARTY.md`.
- TK6.5 — vướng mắc của sprint thử đầu tiên: `init --title-file` và cảnh báo tiêu đề mất dấu, cảnh báo sớm khi
  thiếu `AGENT_AGILE_TIERS`, dòng sprint thật đầu tiên xoá comment ví dụ của SPRINTS; `index` gặp sổ không UTF-8
  thoát 2 có thông báo; `check` che code span ngắt dòng (thận trọng), gợi ý khi mã bị bắt kề dấu huyền, nhận
  `.agile.json` truyền thẳng, luật Ghi chú `id-list-lead`; thiếu bảng tier thì dùng chỉ định tier → model trong
  chat, chưa có thì hỏi ở Cổng 1; mẫu REPORT có tiểu mục "Review PLAN trước Cổng 1", mẫu SPEC nhắc số đo trước
  sprint; `writing-plan` có luật cho `TK` tác động ngoài worktree; câu dẫn "tài liệu + nghĩa in đậm" trước mọi
  danh sách / bảng mã (`id-convention`, `response-style`, `AGENTS.md`, mẫu, dự án mẫu).
- TK8.1–TK8.2 — đóng gói ba harness: manifest thật (tác giả trung tính, mô tả đủ 28 skill / 7 agent; Claude
  để mặc định dò `skills/` và `agents/`), `hosts/README.md` (bảng harness + năm điểm cắm của lớp riêng + hợp
  đồng nơi lưu bài học), bốn `hosts/*/README.md` viết thật, `INSTALL.md` cho agent đọc kèm prompt dán Việt/Anh,
  `GUIDE.md` (sprint đầu tiên cho người mới), `README.md` + `README.vi.md` có mục cài và ghi nhận nguồn,
  `docs/standardization.md` (áp khuôn 13 mục: 10 áp dụng, 3 điều chỉnh).
- Ba mục khuôn còn lại: `tests/test_install_docs.py` (prompt VI/EN ≤12 dòng, đủ bước và bốn `hosts/`, link nội
  bộ không gãy — `A5`), `docs/troubleshooting.md` sáu triệu chứng, được README/GUIDE/INSTALL trỏ tới (`A10`),
  `.github/workflows/verify.yml` — 3 hệ điều hành × Python 3.9/3.13, mọi nhánh, `contents: read`, action ghim
  SHA (`A11`).
- Vòng sửa 1 sau kiểm định TK8: lệnh Windows dùng `"$HOME\agent-agile-team"` (PowerShell 5.1 không mở `~` cho
  chương trình ngoài) ở INSTALL, README, GUIDE, `hosts/claude`, kèm triệu chứng thứ bảy ở `docs/troubleshooting.md`
  và test bắt `~` trong khối PowerShell; miễn trừ chống rò thành danh sách tường minh `LEAK_EXEMPTIONS` trong
  `check.py` (mỗi mục một kiểu, một lý do): `THIRD_PARTY.md` chỉ miễn dòng ghi công, `UPSTREAM.md` chỉ che
  `owner/repo` và SHA, `docs/MIGRATION.md` chỉ che mã skill cũ `bộ:tên`; nguồn private gọi trung tính
  ("bộ skill quy trình private", `private-process-skills` trong frontmatter); `pytest==8.4.2` ghim trong CI.
- Tác giả và địa chỉ repo: ba manifest ghi `author` (tên, email, trang), `homepage`, `repository`; README
  EN/VI có mục Author/Tác giả; dòng Copyright của `NOTICE`, `LICENSE` ghi tên tác giả (giấy phép vẫn "All
  rights reserved — private"); URL repo thật thay `OWNER/agent-agile-team` ở INSTALL, README, `hosts/`. Chống rò
  thêm nhóm miễn trừ có chủ đích `author-attribution` (kiểu `author-field`, `author-section`, `author-url`) —
  tên tác giả ở chỗ khác vẫn bị chặn.
- Theo dõi nguồn gốc: `UPSTREAM.md` thêm "Sổ theo dõi nguồn gốc" (21 repo + 7 tài liệu web: vai trò, nơi nhận
  nội dung, mốc đã distill, lần kiểm gần nhất, khi nào kiểm — gồm cả nguồn đã loại và điều kiện xét lại),
  "Nhật ký kiểm bản mới" và "Đợt 2 — dự kiến" (thành phần đã chọn, đích, mức lấy/xét); quy trình
  `docs/updating-from-upstream.md` (khi nào kiểm, so HEAD với mốc, quyết định lấy/bỏ qua/hoãn, distill như một
  sprint, mở rộng phải ghi sổ trước), con trỏ từ `AGENTS.md`, README, `docs/README.md`. `UPSTREAM_OWNERS` thêm
  `rtk-ai`, `oraios`, `mksglu`, `microsoft`; `tests/test_provenance.py` đỏ khi Sổ theo dõi thiếu nguồn nhắc ở
  `UPSTREAM.md` hay frontmatter, hoặc lệch với `UPSTREAM_OWNERS`.
- CI lượt đầu đỏ ở cả ba job Python 3.9: test ghi file bằng `Path.write_text(newline=...)` — tham số chỉ có từ
  Python 3.10. Test đổi sang tiện ích `write_lf` trong `tests/conftest.py` (ghi byte UTF-8, giữ LF);
  `tests/test_common.py` đỏ khi mã trong `scripts/`, `tests/`, `skills/` vượt mức sàn Python của
  `verify.yml` (cú pháp, hoặc `write_text`/`read_text` có `newline=`).
- `A11` chạy thật: run `37077757196` (commit `2a09e34`) xanh 6/6 job (Ubuntu, Windows, macOS × Python 3.9/3.13);
  `docs/standardization.md` ghi `A11` xong. Việc để lại "chạy lần đầu `verify.yml`" bên dưới đã xong.
- `hosts/claude/README.md`: trên Claude, skill dựng sẵn tên trần `code-review` / `security-review` thắng tên trần,
  nên khi skill của repo nói "skill `code-review`" thì gọi `agent-agile-team:code-review` (tương tự
  `security-review`); skill và luật lõi giữ tên trần để không phụ thuộc harness.

**Việc để lại (Đợt 2):**

- Chạy thử áp lực 6 skill quy trình đã có kịch bản: `intake`, `shaping-spec`, `writing-plan`,
  `running-sprint`, `closing-sprint`, `bug-triage`.
- Viết và chạy thử áp lực `security-audit`, `web-qa` (ngoại lệ chỉ báo cáo ở Đợt 1 — `skills/README.md`
  mục 2).
- `tests/retrieval.md` cho 10 skill tham chiếu.
- Chạy lần đầu `.github/workflows/verify.yml` khi đẩy lên GitHub private (`A11` — đã viết, chưa chạy).

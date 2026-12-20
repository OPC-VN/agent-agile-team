# templates/

Mẫu tài liệu cho dự án áp dụng: bốn tài liệu sprint, hai bản gộp một file cho việc rất nhỏ và việc nhỏ, ba sổ gốc, spec sống của
tính năng và cấu hình dự án. File này là **hợp đồng** giữa mẫu và ba công cụ `init` · `check` · `index`:
khoá frontmatter, giá trị cho phép, tiêu đề bắt buộc, khuôn sổ gốc và tập con YAML mà `scripts/_common.py`
đọc được. Đổi mẫu thì đổi file này cùng lượt.

## 1. Danh sách mẫu

| Mẫu | Ra file nào trong dự án | Dùng khi |
|---|---|---|
| `sprint/SPEC.md` | `<thư mục sprint>/SPEC.md` | Sprint cỡ vừa và lớn — làm cái gì. Mục «Checklist soát SPEC» dùng trước khi trình Cổng 1. |
| `sprint/PLAN.md` | `<thư mục sprint>/PLAN.md` | Như trên — làm thế nào |
| `sprint/PROGRESS.md` | `<thư mục sprint>/PROGRESS.md` | Như trên — đang ở đâu, vướng gì. Mục «Biên nhận khoá test» ghi băm khi test đỏ, khi test xanh và phán quyết mở khoá nếu có. |
| `sprint/REPORT.md` | `<thư mục sprint>/REPORT.md` | Như trên — kết quả, bàn giao |
| `sprint/SPRINT.md` | `<thư mục sprint>/SPRINT.md` | Cỡ nhỏ: bốn phần SPEC · PLAN · PROGRESS · REPORT gộp một file (`size: small`) |
| `sprint/TASK.md` | `<thư mục sprint>/TASK.md` | Cỡ rất nhỏ: hai phần "Kế hoạch" / "Kết quả" (`size: tiny`, `doc: task`); thay `SPRINT.md` hai phần của hồ sơ cũ |
| `sprint/BRIEF.md` | không dựng — `init` không chép; người giao tự điền | Brief người giao 4 ô, điền trước khi giao việc. `BRIEF.md` là lời giao của NGƯỜI cho agent ở bước tiếp nhận (skill intake); `HANDOFF.md` là bàn giao của AGENT cho agent khác phiên hoặc khác hãng |
| `sprint/HANDOFF.md` | không dựng — `init` không chép; người hoặc agent tự thêm ở gốc thư mục sprint khi giao ra ngoài phiên | Hai phần: **Giao** (≤40 dòng, bảy ô đánh số, khối kiểm cố định ≤10 dòng) và **Trả** (bốn ô). `doc: handoff`: `check` nhận tên, không áp luật hình (chỉ luật chung về mã) |
| `sprint/ANALYSIS.md` | không dựng — tự thêm vào `evidence/` khi dùng hay nâng một nguồn ngoài, hoặc phương án dài hơn một đoạn | Sáu mục: kết luận · bảng nguồn · kiểm an toàn nguồn · đánh giá từng thay đổi · điều kiện tiên quyết · phương án và khuyến nghị |
| `sprint/CLAIMS.md` | không dựng — tự thêm vào `evidence/` khi PLAN từ cỡ vừa khẳng định điều gì về mã, bản cài hay thứ đang chạy | Bảng ba cột Số · Khẳng định · Bằng chứng, và bảng "Chưa kiểm" |
| `sprint/RESEARCH.md` | không dựng — `init` không chép; người mở sprint cỡ vừa hay lớn chép vào gốc thư mục sprint trước khi viết SPEC | Bước 1b ([method/process.md](../method/process.md) mục 2b). Bảy mục: kết luận · câu hỏi nghiên cứu · nguồn · nhận định (số trơn · trạng thái quan sát / suy ra / chưa biết · nhận định · nguồn) · thảo luận · chuyển sang SPEC · đã đọc, không xác minh được. `doc: research`: `check` nhận tên, không áp luật hình (chỉ luật chung về mã) |
| `sprint/SUMMARY.html` | không dựng — `init` không chép; `scripts/summary_build.py build` ghi `<thư mục sprint>/SUMMARY.html` sau gộp và push, sprint cỡ vừa trở lên | Báo cáo đọc cho người: tám mục cố định thêm mục 5b bằng chứng hình ảnh (ảnh nhúng, bấm xem toàn màn hình). Không điền tay: khuôn manifest ở [skills/closing-sprint/references/summary-html.md](../skills/closing-sprint/references/summary-html.md) |
| `registry/ROADMAP.md` | không dựng — tự thêm ở gốc thư mục hồ sơ chương trình khi một mục tiêu cần từ hai sprint | Bảy mục: mục tiêu · bảng lát · hợp đồng dùng chung · quyết định còn hiệu lực · bài học · điểm vào cho phiên mới · rủi ro. `doc: roadmap`: `check` nhận tên, không áp luật hình (chỉ luật chung về mã) |
| `registry/REQUESTS.md` | `paths.requests` | Sổ yêu cầu theo timeline |
| `registry/SPECS.md` | `paths.specs` | Mục lục tính năng |
| `registry/feature-spec.md` | `<paths.feature_specs_dir>/<slug>.md` | Spec sống của một tính năng |
| `registry/SPRINTS.md` | `paths.sprints` | Sổ sprint theo timeline |
| `registry/LEDGER.md` | file sổ tập trung trong kho sổ của máy (không thuộc repo dự án; `init` không dựng) | Sổ tập trung nhiều dự án, bật bằng `ledger.project` (mục 7); khi nào ghi: [`method/process.md`](../method/process.md) mục 11 |
| `project/agile.json` | `.agile.json` ở gốc dự án | Cấu hình đường dẫn, coverage, chế độ hiển thị |
| `repo-skeleton/` | cả cây sao chép ra gốc repo xưởng mới (không phải mẫu hồ sơ sprint; `init` không dựng) | Khung repo xưởng, 7 file: `.gitignore` (cache, `.tmp/`, `.worktrees/`, `.claude/worktrees/`), `.gitattributes` (LF), `NOTICE` tối thiểu (chỉ điều giấy phép buộc), `README.md` mẫu của repo mới, `docs/README.md`, `hosts/README.md` và `scripts/README.md` tuỳ chọn; quy tắc cấu trúc ở `docs/STRUCTURE.md` |

**Bảng tên chuẩn của file kèm** (khoá khớp `_common.EVIDENCE_NAMES`; tên cũ của hồ sơ có từ trước quy ước vẫn đọc được, `check` chỉ ghi chú `evidence-name` với hồ sơ mới):

| Khoá | Tên chuẩn | Tên cũ | Đặt ở |
|---|---|---|---|
| `gate_verdict` | `GATE-<N>-VERDICT.md` | `gate-<N>-verdict.md` | `evidence/` |
| `task_report` | `REPORT-TK<n>.md` | `tk<n>-report.md`, `TK<n>-REPORT.md` | `evidence/` |
| `plan_review` | `PLAN-REVIEW-<vai>.md` | `<vai>-plan-review.md`, `plan-review.md`, `plan-review-<vai>.md` | `evidence/` |
| `research` | `RESEARCH-<chủ-đề>.md` | `research.md`, `research-<chủ-đề>.md` | `evidence/` |
| `analysis` | `ANALYSIS.md` | `analysis.md` | `evidence/` |
| `claims` | `CLAIMS.md` | `claims.md` | `evidence/` |
| (ngoài `EVIDENCE_NAMES`) | `HANDOFF.md` | Không có | gốc thư mục sprint |
| (ngoài `EVIDENCE_NAMES`) | `ROADMAP.md` | Không có | gốc thư mục hồ sơ chương trình |

`RESEARCH-<chủ-đề>.md` trong `evidence/` là tên hồ sơ cũ: sprint mới dùng một `RESEARCH.md` ở gốc thư mục sprint (mẫu `sprint/RESEARCH.md`); tệp cũ vẫn đọc được, dùng làm nguồn, không xoá.

**Ánh xạ với luật nền `core.md`** (mục *Workflow*: bốn artifact PLAN · CHANGESET · VERIFICATION · HANDOFF):

| Artifact của `core.md` | Ở hồ sơ agile |
|---|---|
| PLAN | `PLAN.md` |
| CHANGESET | diff và commit Git của nhánh sprint; REPORT mục "Cách dùng, đã đổi gì, cách hoàn tác" tóm tắt |
| VERIFICATION | PROGRESS (nhật ký kiểm) và REPORT mục "Kết quả kiểm định" (bảng `VR`); báo cáo việc `REPORT-TK<n>.md` làm nguồn |
| HANDOFF | REPORT mục "Cách dùng, đã đổi gì, cách hoàn tác" khi không giao ra ngoài phiên; `HANDOFF.md` phần Trả khi giao cho phiên hoặc agent khác |

KHI việc chạy ngoài agile THÌ `VERIFICATION.md` và `HANDOFF.md` vẫn được dùng; tên `SUMMARY.md`, `NOTES.md`, `BRIEF-<x>.md` không dựng.

**Giá trị trong mẫu là ví dụ hợp lệ**, không phải chỗ trống kiểu `<...>`: nhờ vậy `check` chạy được trên
chính thư mục `templates/`. Phần thân ví dụ là để người viết thay. Dòng ví dụ của sổ gốc nằm trong comment
HTML nên `init` chép sang là sổ rỗng.

Khi tạo file thật, `init` ghi lại frontmatter như sau (khoá không có trong mẫu thì không thêm):

| Tạo gì | Khoá được ghi |
|---|---|
| Sổ gốc | `next_id` = mã đầu tiên theo `id_width`, `updated` = ngày chạy |
| Sprint mới (4 file; hoặc một `TASK.md` khi `--tiny` / `--size tiny`; hoặc một `SPRINT.md` khi `--size small`) | `id` = `<sprint>-<doc>`, `sprint` = `next_id` của SPRINTS, `request`/`feature` theo tham số (không có thì `null`), `title`, `created`, `updated`; **đặt lại trạng thái**: `status` = `drafting` (PROGRESS, SPRINT, TASK) hoặc `draft` (SPEC, PLAN, REPORT), `review_round: 0`, `gate_1`/`verdict`/`gate_2` = `pending`, `*_at`/`*_quote` = `null`, mọi vai trong `roles` = `[tier, pending]`; `size`/`risk`/`risk_tags` theo tham số (mặc định `medium`/`normal`/`[]`, `--tiny` → `tiny`); mẫu theo cỡ: `tiny` → `sprint/TASK.md` (ghi ra `TASK.md`), `small` → `sprint/SPRINT.md`, `medium`/`large` → bốn file |
| SPRINTS khi tạo sprint | thêm một dòng Timeline ở đầu bảng (Mã, Mở = ngày chạy, Mục tiêu = `title`; Đóng và Kết luận để trống) và tăng `next_id` |

Tiêu đề cấp 1 thay cụm "Tên mục tiêu sprint" bằng `title`. Chạy lại cùng `slug` không đổi gì.

Chỉ dẫn viết nằm trong comment HTML `<!-- ... -->` ngay dưới mỗi tiêu đề; người viết được xoá sau khi viết.

## 2. Tập con YAML của frontmatter

Frontmatter là khối giữa dòng `---` **đầu tiên của file** và dòng `---` kế tiếp. Chỉ dùng tập con sau;
ngoài tập con là lỗi đầu vào, `check` báo `đường-dẫn:dòng` và không đoán.

| Thành phần | Dạng | Ví dụ |
|---|---|---|
| Dòng trống | bỏ qua | |
| Comment cả dòng | `#` sau khoảng trắng tuỳ ý | `# ghi chú` |
| Comment cuối dòng | ` #` (có khoảng trắng trước) ngoài dấu nháy kép; bị bỏ | `sprint: null  # chưa có sổ` |
| Cặp khoá–giá trị | `khoá: giá trị`, bắt đầu ở cột 0 | `size: medium` |
| Khoá | `[a-z][a-z0-9_-]*` — khoá gốc dùng `snake_case`, khoá vai dùng `kebab-case`; không trùng trong cùng cấp | `gate_1`, `business-reviewer` |
| Khối lồng một cấp | khoá có giá trị rỗng; các dòng con thụt **đúng 2 dấu cách**, mỗi dòng là một cặp khoá–giá trị | `roles:` rồi `  analyst: [3, agent-a]` |
| `null` | chữ `null`; khoá rỗng **không có dòng con** cũng là `null` | `gate_1_at: null`, `feature:` |
| Bool | `true` / `false` | |
| Số nguyên | `-?[0-9]+` | `review_round: 0` |
| Chuỗi trần | phần sau `: `, cắt khoảng trắng hai đầu; không bắt đầu bằng `[` `"` `'` `{` `>` `&` `*` `!` `%` `@`, dấu sổ đứng hay dấu huyền, không bắt đầu bằng `- ` | `status: in_progress` |
| Chuỗi nháy kép | `"..."`, chỉ có hai escape `\"` và `\\`; dùng khi chuỗi chứa ` #`, `: `, `,` hoặc bắt đầu bằng ký tự bị cấm | `gate_1_quote: "duyệt, làm tiếp"` |
| Danh sách inline | `[a, b]`; phần tử là chuỗi trần (không chứa `,` `[` `]`), chuỗi nháy kép, số, bool hoặc `null`; `[]` là rỗng | `risk_tags: [secret, auth]` |
| Ngày, giờ | đọc là **chuỗi**, không đổi kiểu | `created: 2026-01-15` |

**Không hỗ trợ** (báo lỗi đầu vào): danh sách dạng khối `- mục`, chuỗi nhiều dòng `|` `>`, nháy đơn, map
inline `{}`, anchor/alias/tag, lồng sâu hơn một cấp, ký tự tab, nhiều tài liệu trong một khối.

> `FR3.1` (frontmatter chung) mô tả `roles` có bốn trường `role`, `tier`, `agent`, `note`. Tập con này viết
> chúng thành map một cấp: khoá = vai, giá trị = `[tier, agent]` hoặc `[tier, agent, "note"]`. Tài liệu viết
> `roles` dạng danh sách khối là ngoài tập con.

## 3. Khoá frontmatter

Giá trị là token tiếng Anh cho máy đọc; thân tài liệu dùng nhãn tiếng Việt tương ứng.

`check` áp luật tài liệu theo khoá `doc` **có mặt và thuộc bảng dưới**. File `.md` có frontmatter mà không có
`doc` (thẻ vai, skill, phương pháp) chỉ chịu luật chung về mã; `doc` có mà lạ → Ghi chú. Khoá ngoài bảng này
→ mức **Ghi chú**, không phải lỗi. Thiếu khoá bắt buộc của loại tài liệu → Phải sửa.

| Khoá | Có ở | Giá trị |
|---|---|---|
| `id` | mọi file | sprint: `<sprint>-<doc>` (`SPR-01-spec`); spec sống: `FS-NNN`; sổ gốc: `REQUESTS` · `SPECS` · `SPRINTS` |
| `doc` | mọi file | `spec` · `plan` · `progress` · `report` · `sprint` (gộp) · `task` (việc rất nhỏ, file `TASK.md`) · `feature` · `requests` · `specs` · `sprints` |
| `title` | mọi file | chuỗi tự do |
| `sprint` | tài liệu sprint | `SPR-NN` |
| `request` | tài liệu sprint | `RQ-NNN`, hoặc danh sách inline khi sprint phục vụ nhiều yêu cầu |
| `feature` | tài liệu sprint | `FS-NNN`, danh sách inline, hoặc `null` |
| `status` | mọi file trừ sổ gốc | xem bảng trạng thái dưới |
| `size` | tài liệu sprint | `tiny` (rất nhỏ) · `small` (nhỏ) · `medium` (vừa) · `large` (lớn) |
| `risk` | tài liệu sprint | `normal` · `high` — `high` buộc `size: large` |
| `risk_tags` | tài liệu sprint | danh sách con của `secret`, `auth`, `external_input`, `public_api`, `infra`, `data_migration`, `rules`; khác rỗng buộc `risk: high`; cổng `delegated` đã kết luận buộc khai `risk_tags` là danh sách chuỗi (`[]` khi không có nhãn), `check` báo `gate-delegation-invalid` nếu vắng hoặc sai kiểu |
| `tier_scale` | tài liệu sprint | `2` = thang Tier 1–5: mẫu và `init` ghi sẵn, `roles` ghi tier bằng số 1–4 (mục 3.1). Vắng khoá = thang cũ (nhãn chữ), hồ sơ cũ giữ nguyên kết quả của `check`. Giá trị khác `2` được đọc như vắng. Mẫu đặt khoá ngay trên `gate_1` (hoặc trên `roles` ở tài liệu không có `gate_1`) |
| `roles` | tài liệu sprint | khối lồng; khoá vai → `[tier, agent]` hoặc `[tier, agent, "note"]` (mục 3.1) |
| `gate_1` · `gate_1_at` · `gate_1_quote` | SPEC, PLAN, SPRINT | `pending` · `approved` · `changes_requested`; thời điểm và câu duyệt nguyên văn, chưa có thì `null` |
| `gate_1_mode` · `gate_2_mode` | SPEC, PLAN, SPRINT (Cổng 1) · REPORT, SPRINT (Cổng 2) | `delegated` (mặc định của sprint mới: Gate Delegate ký theo lời cấp thường trực, [method/process.md](../method/process.md) mục 3) · `human` (người tự ký, gồm hồ sơ cũ vắng khoá) · `tier4` (Người duyệt Tier 4 ký theo sổ `S8` cho hồ sơ có nhãn `auth` và vắng nhãn `secret`). Giá trị khác báo `frontmatter-value`. `delegated` cần `gate_N_quote` bắt đầu `duyệt thay:` và `risk_tags` hợp lệ. `tier4` cần `gate_N_quote` bắt đầu `duyệt Tier 4:` hoặc `Tier 4 approval:` khi cổng đã kết luận |
| `delegation` | nơi có `gate_N_mode: delegated` | khối lồng một cấp, tám khoá sau và năm khoá agile tuỳ chọn (`level` · `program` · `channel` · `orchestrator` · `sessions_cap`, ý nghĩa ở `method/agile.md` mục 3; có một khoá hoặc `grant` bắt đầu `Bật autopilot` — chữ mở đầu cũ mà `check` còn đọc, cố ý giữ — là kích luật duyệt thay) — khoá ngoài hai nhóm này cũng báo, kể cả khi cổng còn mở (một lần mỗi tài liệu): `grant` (lời cấp nguyên văn) · `grant_at` · `scope` (`[gate_1]`, `[gate_2]` hoặc cả hai) · `expires` (`sprint_end` hoặc `YYYY-MM-DD`) · `by` (nhãn agent giữ vai kiểm định tier cao trong `roles` của chính PLAN, REPORT hoặc `SPRINT.md`: tier 3 hoặc 4 ở thang Tier 1–5, tier cao nhất của thang cũ ở hồ sơ cũ; chuyên đề chỉ tính khi thuộc danh sách `security-specialist`, `data-specialist`, `backend-specialist`, `frontend-specialist`; SPEC không đòi) · `tier` (tier của người duyệt thay: 3 hoặc 4 ở thang Tier 1–5; hồ sơ cũ ghi tier cao nhất của thang cũ) · `files` (file luật nêu đích danh, `[]` nếu không) · `revoked_at` (`null` hoặc thời điểm thu hồi). Thời điểm dạng `YYYY-MM-DD` hoặc `YYYY-MM-DD HH:MM +TZ` |
| `verdict` | REPORT, SPRINT | kết luận vòng kiểm định cuối: `pending` · `pass` (Đạt) · `conditional_pass` (Đạt có điều kiện) · `fail` (Không đạt) |
| `gate_2` · `gate_2_at` · `gate_2_quote` | REPORT, SPRINT | kết luận của chủ sản phẩm, cùng bộ giá trị với `verdict`; thời điểm, câu nguyên văn |
| `review_round` | PROGRESS, REPORT, SPRINT | số nguyên ≥ 0 — vòng kiểm định hiện tại |
| `requests` · `sprints` | spec sống | danh sách inline `RQ-NNN` / `SPR-NN` đã chạm tính năng |
| `next_id` | sổ gốc | mã kế tiếp sẽ cấp: `RQ-NNN` · `FS-NNN` · `SPR-NN` |
| `locale` | any document (optional) | `vi` or `en`: the language of the machine-read labels of the document. A document without the key is read as before; a value that is not a shipped locale is reported by `locale-invalid` |
| `created` · `updated` | mọi file (sổ gốc: chỉ `updated`) | `YYYY-MM-DD` |
| `links` | SPEC, PLAN, PROGRESS, REPORT | khối lồng; khoá `spec` · `plan` · `progress` · `report` → đường dẫn tương đối |

**Trạng thái (`status`):**

| Tài liệu | Giá trị |
|---|---|
| SPEC, PLAN | `draft` (nháp) · `in_review` (đang review) · `approved` (đã qua Cổng 1) · `superseded` (bị thay) |
| PROGRESS, SPRINT, TASK — trạng thái sống của cả sprint | `drafting` (viết SPEC/PLAN) · `awaiting_gate_1` · `in_progress` (thực thi) · `verifying` (kiểm định) · `blocked` (có `BR` đang mở) · `awaiting_gate_2` · `done` · `dropped` |
| REPORT | `draft` · `submitted` (đã trình Cổng 2) · `accepted` (Cổng 2 đã kết luận) |
| spec sống | `proposed` (đề xuất) · `in_progress` (đang làm) · `live` (đang chạy) · `deprecated` (ngừng) · `dropped` (bỏ) |

`TASK.md` (`doc: task`) mang đúng các khoá của SPRINT ở mọi dòng bảng trên; `id` của nó là `<sprint>-task`. `doc` phải khớp tên file: `TASK.md` mang `doc: task`, `SPRINT.md` mang `doc: sprint`, sai thì `frontmatter-value`.

### 3.1. Khoá vai và luật "người làm không tự chấm"

- Vai thực thi: `analyst`, `architect`, `implementer`, `qa`, `researcher`. Vai kiểm định: `business-reviewer`,
  `tech-reviewer` và chuyên đề `<tên>-specialist` (`security-specialist`, `data-specialist`,
  `backend-specialist`, `frontend-specialist`; tên chuyên đề khác → `roles-invalid`) và `gate-delegate` (vai kiểm định
  Tier 4, người duyệt thay cổng). Vai tư vấn: `advisor` (Tier 4). Ở thang Tier 1–5 `gate-delegate` và `advisor` buộc tier 3 hoặc 4 (khác → `roles-invalid`;
  mẫu ghi 4); ở hồ sơ cũ (không có `tier_scale`) hai vai buộc tier cao nhất của thang cũ.
- `tier` là số 1–4 khi tài liệu có `tier_scale: 2` (vai → tier: Researcher 1 · QA và Implementer 2 · Analyst, Architect và Tech Reviewer 3 ·
  Business Reviewer, Gate Delegate và Advisor 4); tier 5 là bậc dự phòng chỉ người, gán cho agent → `roles-invalid`. Hồ sơ cũ không có `tier_scale` giữ ba nhãn chữ của thang cũ. `agent` là **nhãn phiên hoặc subagent** (`agent-a`), không phải tên model —
  hai phiên của cùng một model là hai agent khác nhau. Chưa giao thì `pending`. Model và effort thực tế ghi ở cột
  "Vai · tier · model · effort" của PROGRESS (và của bảng trạng thái trong `SPRINT.md`): effort là số 1–5 theo
  `method/effort-scale.md`, ví dụ `Implementer · Tier 2 · model-x · 3`; chưa giao thì ghi `—`.
- Luật `check` dựa vào: trong một file, không nhãn `agent` nào (trừ `pending`) vừa giữ vai thực thi vừa giữ
  vai kiểm định (mức Chặn). Một agent được giữ nhiều vai thực thi. Nhãn Advisor trùng nhãn Business Reviewer hay Tech Reviewer
  là hợp lệ (Advisor không chấm việc của người làm) **trừ khi** nhãn đó là `delegation.by` (Advisor không ký duyệt thay: `self-review`); trùng nhãn Analyst/Architect hoặc Gate Delegate là `self-review`
  (Advisor không soạn SPEC/PLAN và không duyệt thay khuyến nghị của chính mình). Khoá `advisor` ghi ở `roles` của cả SPEC
  lẫn PLAN (để `check` so được với `analyst` ở SPEC và `architect` ở PLAN).
- Người duyệt thay (`delegation.by`) cũng không được trùng nhãn một vai thực thi trong `roles` của cùng file: mức Chặn, cùng luật `self-review`.
  Ở tài liệu có bản ghi duyệt thay (PLAN, REPORT, `SPRINT.md`) `by` còn phải giữ ít nhất một vai kiểm định tier cao trong `roles` của chính tài liệu (tier 3 hoặc 4 ở thang Tier 1–5, tier cao nhất của thang cũ ở hồ sơ cũ;
  nhiều vai kiểm định khác tier: đủ một vai đạt); `roles` vắng, nhãn lạ hoặc chỉ vai tier thấp hơn → Phải sửa `gate-delegation-invalid`. SPEC không đòi.
- **Độc lập kiểm định:** file có `VR` (REPORT, SPRINT) thì nhãn `qa` phải khác nhãn `implementer` và
  `architect`. Trùng nhãn → Phải sửa, trừ khi việc cỡ **rất nhỏ** và dòng `VR` ghi rõ "tự kiểm, chưa độc lập"; khi đó
  `verdict` tối đa `conditional_pass`. Cỡ nhỏ trở lên không có tự kiểm: `qa` trùng nhãn người làm vẫn là Phải sửa dù
  `VR` có khai.
- Phần tử thứ ba `"note"` là chuỗi tự do, ghi theo tiền tố để một chuỗi chứa được nhiều việc: `model: <lý do>` khi chủ
  sản phẩm chỉ định model khác tier mặc định cho lượt đó; `reviewer 2: <nhãn agent>` cho reviewer thứ hai của
  `dual-review` (ví dụ `reviewer 2: agent-b; model: chủ sản phẩm chọn model X`). Máy không so nhãn trong `note` với
  vai thực thi — người điều phối tự bảo đảm reviewer thứ hai khác người làm.

## 4. Tiêu đề bắt buộc

`check` so tiêu đề cấp 2 (`## `) theo kiểu **chứa cụm**, không phân biệt hoa thường, bỏ qua số thứ tự đầu
dòng (`## 3. Rủi ro` khớp "Rủi ro"). Thứ tự không bị kiểm. Tài liệu sprint và spec sống còn phải có khối
trích bắt đầu bằng `> **Kết luận:**` trước tiêu đề cấp 2 đầu tiên.
Mẫu SPEC và PLAN còn có mục `## Tóm tắt cho người không chuyên` (không nằm trong bảng dưới): luật `plain-summary` (Nên sửa) chỉ xét hồ sơ có `created` từ ngày hiệu lực.

| Tài liệu | Cụm tiêu đề cấp 2 bắt buộc |
|---|---|
| SPEC | Bối cảnh · Câu chuyện người dùng · Yêu cầu chức năng · Tiêu chí thành công · Ngoài phạm vi · Câu hỏi cần làm rõ (Truy vết: Nên có từ cỡ vừa; Đổi hợp đồng / giao diện: bắt buộc khi cỡ lớn hoặc `risk_tags` có `public_api`, cỡ khác xoá mục — `check` chưa kiểm) |
| PLAN | Mục tiêu · Kiến trúc · Ràng buộc chung · File luật và file sàn cứng sẽ chạm · Trọng tâm review · Việc · Rủi ro · Quyết định cần người · Ước lượng |
| PROGRESS | Bảng trạng thái việc · Nhật ký · Vướng mắc · Vòng kiểm định hiện tại |
| REPORT | Tóm tắt cho người không chuyên · Kết quả kiểm định · Phát hiện của reviewer · Rủi ro còn lại · Cách dùng, đã đổi gì, cách hoàn tác · Bài học · Việc để lại · Review & Retro · Bản tin agile (`check` đọc cả tên cũ `Bản tin autopilot` của hồ sơ cũ; nội dung là bản tin cuối khi agile bật) · Nhật ký quyết định (ai ký, model, bằng chứng, lệnh hoàn tác) · Cổng 2 (tiểu mục `### Review PLAN trước Cổng 1` dưới "Phát hiện của reviewer": nơi chuẩn của `RF` review PLAN, nên có từ cỡ vừa — `check` không bắt buộc) |
| SPRINT (gộp), TASK | theo cỡ — xem bảng hợp đồng `size × doc` dưới |
| spec sống | Hành vi hiện hành · Tiêu chí đang giữ · Giới hạn đã biết · Quyết định liên quan · Lịch sử sprint |
| REQUESTS, SPRINTS | Đang mở · Timeline |
| SPECS | Đang mở · Danh mục |

Mục không có nội dung vẫn giữ tiêu đề và ghi "Không có." — không xoá tiêu đề.

**Mục tuỳ chọn và cột thêm của mẫu sprint** (`check` không đòi mục tuỳ chọn; hồ sơ cũ thiếu chúng hoặc có bảng ít cột vẫn hợp lệ). Hai mục tuỳ chọn: `## Tiếp nối` ở PROGRESS, ngay dưới Kết luận, sáu ô *Đọc theo thứ tự* · *Nguồn sự thật* · *Đang ở* · *Việc kế* · *Đừng làm lại* · *Bẫy môi trường mới gặp* (cỡ nhỏ: `SPRINT.md` giữ ba dòng *Đang ở* · *Việc kế* · *Đừng làm lại* ở phần PROGRESS); `## Sau Cổng 2` ở PLAN, trước Rủi ro, chỉ khi có bước ghi thật sau Cổng 2 (không có dấu hiệu thì xoá mục). Ô và cột thêm: SPEC mục Bối cảnh có dòng `Kế thừa:` ("Không có." khi trống); bảng `SC` có sáu cột Mã · Tiêu chí · Cách đo · Ngưỡng · Môi trường đo · Khi không đo được; bảng `CQ` thêm cột Hệ quả cho thực thi (trước cột Người quyết); PLAN mục Ràng buộc chung có ô *Môi trường thực thi*; bảng `VR` của REPORT thêm ba cột Môi trường · Mốc · Thời điểm (đặt trước cột Bằng chứng, tiêu đề cột Kết quả giữ nguyên chữ vì luật `vr-result-not-pass` đọc cột đó theo tên); khối `roles` của SPEC, PLAN, PROGRESS, REPORT và `SPRINT.md` có khoá `gate-delegate`. Nhãn của các ô và cột này nằm ở `labels/vi.json` và `labels/en.json`.

PLAN: mục `Mục tiêu` có ba dòng nhãn của mẫu (luật `plan-goal-block`, Ghi chú khi thiếu); số `TK` = thứ tự làm (luật `task-order`, `task-gap`).

**Cổng `delegated` hoặc `tier4`** ghi mục `## Bản ghi duyệt thay` trong PLAN (Cổng 1), REPORT (Cổng 2) hoặc `SPRINT.md`. Ghi ba dòng `- **Phương án chọn:**` · `- **Phương án bị loại:**` (mỗi phương án một lý do) · `- **Nếu sai thì tốn gì:**`, kèm đường tới lời cấp ở dòng `- **Lời cấp:**`. Bản ghi của Cổng 1 nằm ở PLAN khi hồ sơ có SPEC riêng. `check` kiểm bằng `gate-delegation-invalid` hoặc `gate-tier4-invalid` theo chế độ. Với `tier4`, mục này chỉ nhận bốn nhãn trên, dòng tiếp thụt lề dưới một nhãn (kể cả gạch con) và dòng trống. Công cụ băm bỏ qua phần ghi hợp lệ. `check` báo nội dung ngoài khuôn bằng `gate-tier4-invalid`, kể cả khi cổng còn mở.

**Hợp đồng `size × doc`** (luật bậc việc: [method/sizing.md](../method/sizing.md) mục 1). `size` ở frontmatter quyết
hình tài liệu; `check` đối chiếu hai thứ:

| Cỡ (`size`) | Tài liệu | Tiêu đề cấp 2 bắt buộc | Mã tối thiểu | Luật áp |
|---|---|---|---|---|
| `tiny` (rất nhỏ) | một `TASK.md` hai phần | Kế hoạch · Kết quả | `SC`, `TK` trỏ `SC` (phần Kế hoạch); `VR` cho mỗi `SC` (phần Kết quả) | `task-without-trace`, `report-sc-without-vr`; `heading-missing` khi thiếu phần |
| `tiny` (tương thích ngược) | một `SPRINT.md` hai phần (hồ sơ cũ) | Kế hoạch · Kết quả | như hàng `tiny` | như hàng `tiny` |
| `tiny` (tương thích ngược) | một `SPRINT.md` bốn phần | SPEC · PLAN · PROGRESS · REPORT | như hàng `small` | như hàng `small` |
| `small` (nhỏ) | một `SPRINT.md` bốn phần | SPEC · PLAN · PROGRESS · REPORT | `FR`, `SC`, `TK` trỏ `FR`/`SC`, `VR` cho mỗi `SC` | `task-without-trace`, `report-sc-without-vr`; thiếu phần → `heading-missing` |
| `small` (sprint cũ) | bốn file | như từng tài liệu ở bảng trên | như cỡ vừa | như cỡ vừa — vẫn hợp lệ |
| `medium` · `large` (vừa · lớn) | bốn file | như từng tài liệu ở bảng trên | `US`, `FR`, `SC`, `TK`, `VR` cho mỗi `FR` và `SC` | đủ luật; **`SPRINT.md` ở cỡ này → `sprint-size-mismatch`** (báo một lần) |
| `tiny` mà dựng **bốn file** | — | — | — | `sprint-size-mismatch` (báo một lần cho cả thư mục) |
| `TASK.md` ở cỡ khác `tiny`, có bốn phần, hoặc cạnh `SPRINT.md` / bốn file (trừ thư mục mẫu `templates/sprint/`) | — | — | — | `sprint-size-mismatch` (báo một lần cho cả thư mục); hình bốn phần chỉ còn hợp lệ với `SPRINT.md` cũ |

Thiếu khoá `size` do `frontmatter-key-missing` báo; `sprint-size-mismatch` không báo đúp.

## 5. Mã và nhãn trong thân

- Mã mục theo tài liệu sở hữu: SPEC `US` `FR` (`FR1.2` là kịch bản) `SC` `CQ` · PLAN `TK` (`TK1.1` là việc
  con) `RK` `DN` · PROGRESS `BR` · REPORT `VR` `RF` `LN` `CO`. Hồ sơ sổ gốc có gạch nối: `RQ-` ≥ 3 chữ số,
  `FS-` ≥ 3 chữ số, `SPR-` ≥ 2 chữ số (độ rộng theo `id_width` của cấu hình).
- Trước mỗi bảng / danh sách mã có **câu dẫn**: tài liệu nào + nghĩa của mã in đậm + mã trong ngoặc —
  `SPEC có 1 **user story** (US):`, `Sổ REQUESTS ghi mỗi dòng một **request** (RQ), mới nhất ở trên:` (sổ
  gốc không ghi số đếm vì `init` thêm dòng). `check` báo `id-list-lead` (Ghi chú) khi bảng có cột đầu "Mã" mà
  dòng không trống ngay trên không có chữ in đậm; khối "Đang mở" do `index` sinh được miễn.
- Ô mã của bảng viết `Mã (tên ngắn)`, ví dụ `TK1 (hàm tra cứu đơn)`. Tiêu đề việc trỏ spec:
  `### TK1 — Tên (→ FR1.1, SC1)`. Nhắc sang tài liệu khác: `FS-001/FR1.1`.
- `check` coi một mã là **được định nghĩa** khi nó đứng đầu tiêu đề, đứng đầu ô thứ nhất của bảng có cột đầu
  "Mã", hoặc đứng đầu gạch đầu dòng in đậm (`- **FR1.1 (…):**`). Việc `TK` được nhận ở tiêu đề lẫn gạch đầu
  dòng in đậm (`- **TK1 (…) → FR1.1, SC1:**`) và phải trỏ ít nhất một `FR`/`SC` trên chính dòng đó; `TK1.1`
  không tự khai thì kế thừa phần trỏ của `TK1`. Khoảng `SC1–SC3` tính đủ ba mã. Mã trong code span, khối
  code, comment HTML, hoặc sau dấu `/` (`FS-001/FR1.1`) không được đối chiếu.
- Kết quả phép kiểm (`VR`, cột trạng thái việc): Đạt · Không đạt · Chưa chạy · Không áp dụng (kèm lý do);
  bảng việc thêm Đang làm · bỏ.
- Phủ kiểm của REPORT: mỗi `SC` của SPEC xuất hiện trong ít nhất một dòng `VR`; mỗi `FR` cũng vậy — dòng `VR`
  trỏ `FRn` hoặc một kịch bản `FRn.m` đều tính. `FR` có trạng thái `bỏ` ở dòng định nghĩa ("(bỏ)" hoặc "— bỏ"
  cuối dòng), hoặc được ghi `NOT_APPLICABLE` kèm lý do, thì được miễn.
- Mức phát hiện và rủi ro: Chặn · Phải sửa · Nên sửa · Ghi chú. Kết luận: Đạt · Đạt có điều kiện · Không đạt.
- Điều chỉnh nội bộ trong nhật ký PROGRESS theo khuôn
  `Phán quyết: <quyết gì> — <vì sao> — <sai thì tốn gì>`. Mục Review & Retro của REPORT đọc lại các dòng này
  và rà nợ để lại ở khối "Đang mở" của REQUESTS (mỗi `CO` đã thành một dòng `RQ-` ghi nguồn `từ SPR-xx/COn`).
- Delta so với spec sống: dòng `FR` của SPEC ghi `(sửa FS-001/FR1.2)` hoặc `(bỏ FS-001/FR1.2)` ở cuối; không
  ghi gì là Thêm. Dấu delta khác trạng thái `bỏ` của chính mục (`(bỏ)` trần): `FR` mang delta Bỏ vẫn cần `VR`
  chứng minh hành vi đã gỡ. Bước 5 gộp theo delta (cách gộp: comment đầu `registry/feature-spec.md`); cột "Đổi
  gì" của lịch sử sprint ghi `Thêm … · Sửa … · Bỏ …`.
- Trạng thái trong cột bảng sổ gốc viết chữ Việt: REQUESTS `mới` · `đang làm` · `xong` · `bỏ`; SPECS
  `đề xuất` · `đang làm` · `đang chạy` · `ngừng` · `bỏ` (khớp `status` của spec sống theo thứ tự ở mục 3).

## 6. Sổ gốc và khối "Đang mở"

- Mỗi sổ có đúng một khối giữa hai dòng `<!-- agile:open:start -->` và `<!-- agile:open:end -->`. `index` ghi
  lại **toàn bộ** nội dung giữa hai dấu mốc, không đụng phần khác; cùng đầu vào cho cùng đầu ra (sắp theo mã
  giảm dần). Không có mục thì ghi đúng câu "Không có … nào đang mở." như mẫu.
- Bảng chính của sổ: cột đầu là mã, **mới nhất ở trên**, thứ tự cột cố định như mẫu.

| Sổ | Nguồn của khối "Đang mở" | Cột của khối |
|---|---|---|
| REQUESTS | dòng bảng Timeline có trạng thái `mới` hoặc `đang làm` | Mã · Ngày · Tóm tắt · Trạng thái · Sprint |
| SPECS | frontmatter các spec sống trong `paths.feature_specs_dir` có `status` là `proposed` hoặc `in_progress` | Mã · Tính năng · Trạng thái · Spec sống |
| SPRINTS | frontmatter `PROGRESS.md` (hoặc `SPRINT.md`, `TASK.md`) của từng thư mục sprint có `status` khác `done` và `dropped`; mục tiêu lấy từ dòng Timeline cùng mã | Mã · Mở · Mục tiêu · Trạng thái · Vòng · Thư mục |

Cột Trạng thái của khối viết chữ Việt: SPECS `proposed` → đề xuất, `in_progress` → đang làm; SPRINTS
`drafting` → đang viết SPEC/PLAN, `awaiting_gate_1` → chờ Cổng 1, `in_progress` → đang làm, `verifying` → đang
kiểm định, `blocked` → vướng, `awaiting_gate_2` → chờ Cổng 2.

## 7. Cấu hình dự án (`project/agile.json` → `.agile.json`)

| Khoá | Mặc định | Ý nghĩa |
|---|---|---|
| `schema` | `1` | Phiên bản hình dạng file |
| `visibility` | `private` | `private`: hồ sơ nằm trong repo dự án. `public`: `artifact_root` **phải** trỏ ra ngoài repo (không đưa kế hoạch nội bộ lên repo công khai); `check` so đường dẫn tuyệt đối và báo mức **Chặn** nếu `artifact_root` nằm trong gốc dự án |
| `artifact_root` | `.` | Gốc của mọi đường dẫn trong `paths` trừ `adr_dir`; tương đối theo gốc dự án hoặc tuyệt đối |
| `paths.*` (chung) | — | Đường **tương đối**, không chứa `..`; `init`/`index` từ chối ghi ra ngoài gốc dự án và `artifact_root` (thoát 2), `check` báo `config-invalid` |
| `paths.requests` · `paths.sprints` | `docs/plans/REQUESTS.md` · `docs/plans/SPRINTS.md` | Hai sổ timeline |
| `paths.sprint_dir` | `docs/plans/{date}-{slug}` | Thư mục mỗi sprint; `{date}` = `YYYY-MM-DD` ngày mở, `{slug}` = kebab-case |
| `paths.specs` · `paths.feature_specs_dir` | `docs/specs/SPECS.md` · `docs/specs` | Mục lục tính năng và thư mục spec sống |
| `paths.adr_dir` | `docs/architecture/adr` | ADR `NNNN-<slug>.md`; luôn tương đối theo gốc dự án |
| `id_width.request` · `.feature` · `.sprint` | `3` · `3` · `2` | Số chữ số tối thiểu của `RQ-` · `FS-` · `SPR-` |
| `coverage.line_min_percent` | `80` | Ngưỡng coverage dòng cho code mới và code được sửa |
| `coverage.reason` | `""` | Bắt buộc khác rỗng khi ngưỡng khác 80 |
| `ledger.project` | `""` | **Công tắc sổ tập trung**: rỗng (hoặc không có khoá) = tắt, `check` không đọc sổ dù máy đặt biến; điền tên dự án (chữ, số, `.`, `_`, `-`) = bật. Máy cấp mẫu đường file sổ bằng biến môi trường `AGENT_AGILE_LEDGER` chứa `{project}` — đường máy không vào repo. Sai hình (không phải object, không phải chuỗi, có `/`, `\`, `..`) → `config-invalid`. Khuôn file sổ: `registry/LEDGER.md` |

## 8. Bằng chứng routing theo pilot

PLAN giữ phạm vi, nguồn phân loại và criteria version đã khóa. PROGRESS giữ các record
`classification` và `attempt` trong body, mỗi record có marker `routing-evidence:v1` rồi một khối JSON
fenced ngay sau. Hình dạng canonical là `evals/task-routing/run.schema.json` với `schema: 1`;
`unknown_reasons` giải thích từng field null. `requested`, `effective` và `actual` là ba nguồn
khác nhau; chỉ có yêu cầu gửi đi không chứng minh actual. Human override phải giữ quote/scope và chỉ pin
field được chỉ định. Thông báo phải có timestamp trước dispatch, criteria đổi phải version lại và đánh giá
cả hai nhánh hoặc mở experiment mới.

REPORT dẫn tới record, manifest và kết quả đối chiếu source coverage, không gộp lỗi lần đầu với vòng sửa.
Hồ sơ pilot chạy `check.py --routing-manifest` cùng manifest QA khóa độc lập; checker bắt cả record thiếu
marker, assignment/attempt trùng hay vắng, và source coverage chưa reconcile. Mẫu không tự sinh record
giả, không thêm frontmatter bắt buộc, và hồ sơ ngoài pilot không phải điền routing.

---
title: Overview — what agent-agile-team is, how it works, how to install
type: guide
status: active
updated: 2026-10-05
---

# agent-agile-team — tổng quan

> **Kết luận:** agent-agile-team là một **phương pháp làm phần mềm cho đội AI agent**: bạn giao việc bằng lời
> thường, xác nhận **một tin trao đổi** lúc tiếp nhận (mục tiêu, bậc việc, có mở sprint không), rồi trả lời đúng
> **hai lần** (duyệt kế hoạch, nghiệm thu kết quả), đội agent làm phần còn lại, ghi sổ,
> và nhờ **agent khác** kiểm. Repo gồm luật lõi, 42 skill, 17 agent, bộ mẫu tài liệu và ba công cụ kiểm; cài
> được trên Claude Code, Codex và Antigravity. Bản hiện tại `0.4.0`, repo công khai (MIT).

File này là nguồn cho trang giới thiệu <https://github.com/OPC-VN/agent-agile-team>. Số liệu và tên file khớp repo
ở bản `0.4.0`; đổi repo thì sửa file này cùng lượt. Người mới cài xong đọc tiếp [`GUIDE.md`](GUIDE.md). Vai ba tài liệu: `README.md` ở gốc là cửa vào (giới thiệu và cài), `docs/GUIDE.md` đi một sprint đầu tiên từng bước, file này là toàn cảnh và tra cứu.

## 1. Định vị và lợi ích

**Một câu:** agent-agile-team biến "nhờ AI viết code" thành một quy trình có kế hoạch, có kiểm định độc lập
và có hồ sơ — bạn chỉ phải quyết ở hai điểm, phần còn lại agent tự chạy và tự ghi lại.

Lợi ích cho người không chuyên:

- **Nói lời thường, không cần biết thuật ngữ.** Bạn mô tả việc muốn làm; agent tự viết ra "làm gì" (SPEC) và
  "làm thế nào" (PLAN) rồi trình bản tóm tắt ngắn để bạn duyệt.
- **Một tin trao đổi lúc tiếp nhận, rồi chỉ bị hỏi đúng hai lần.** Khi nhận việc, agent gửi **một tin gom**: nhắc
  lại mục tiêu theo cách hiểu, câu hỏi phản biện, khuyến nghị bậc việc và có cần mở sprint không — bạn trả lời một
  lần. Sau đó: Cổng 1: duyệt hoặc điều chỉnh kế hoạch. Cổng 2: Đạt / Đạt có điều kiện / Không đạt.
  Agent hỏi lẻ giữa chừng là lỗi quy trình — bạn được quyền nhắc.
- **Người làm không tự chấm.** Agent viết code không được kết luận "xong" cho chính nó; một agent khác kiểm và
  ghi bằng chứng (lệnh đã chạy, kết quả thật).
- **Mọi việc đều có dấu vết.** Mỗi yêu cầu, mỗi sprint, mỗi quyết định có mã và nằm trong tài liệu tra được —
  tháng sau mở lại vẫn biết vì sao làm vậy.
- **Việc nhỏ đi đường nhẹ.** Sửa một dòng chữ không cần bốn tài liệu; bậc việc quyết độ dày hồ sơ, không phải
  nghi thức. Việc 1–2 thao tác có kết quả rõ, hay bạn nói "không cần sprint", agent **làm thẳng** — không hồ sơ,
  vẫn kiểm và báo kết quả.

Con số của bản hiện hành (sau `0.4.0`): **6** bước · **2** cổng người · **7** vai · **3** tier · **39** skill · **16** agent ·
**3** công cụ Python · **3** harness được hỗ trợ.

## 2. Tính năng

### 2.1 Quy trình sáu bước, hai cổng người

Một sprint = một mục tiêu, đi đúng sáu bước; bạn xác nhận một tin trao đổi lúc tiếp nhận rồi chỉ quyết ở hai cổng.

- Tiếp nhận (một tin trao đổi gom: mục tiêu, câu hỏi phản biện, bậc việc, có mở sprint không) → SPEC + PLAN
  (**Cổng 1**) → Thực thi ↔ Kiểm định (vòng lặp, khuyến nghị 3 vòng) → REPORT (**Cổng 2**) → Bài học.
- Ngoài tin trao đổi tiếp nhận và hai cổng, agent chỉ dừng hỏi ở **bốn điều kiện**: hành động không hoàn tác được; chạm bảo mật hay
  secret; tác động ra ngoài phạm vi đã giao (push, deploy, gửi tin); kế hoạch hỏng vì giả định sai.
- Chỗ kế hoạch chưa nói tới, agent tự quyết và ghi một dòng `Phán quyết: <gì> — <vì sao> — <sai thì tốn gì>`
  vào nhật ký, không hỏi.
- Không viết code trước Cổng 1; không push, không gộp nhánh chính trước Cổng 2 và khi bạn chưa gật.
- Bạn có thể xin vai kiểm định (Tier 3–4) **khuyến nghị** về quyết định ở cổng. Vai kiểm định được ủy quyền có thể **duyệt thay** theo lời cấp có phạm vi và hạn.
  `check` kiểm tra hồ sơ cấp quyền. [Duyệt thay](../method/process.md#duyệt-thay-mặc-định)

**Quy trình đích (lộ trình).** Quy trình bảy bước (lộ trình) có bước bật và chọn chế độ trước khi tiếp nhận.
Quy trình thêm bước Nghiên cứu trước đặc tả và kế hoạch, với một tệp `RESEARCH.md` (lộ trình) trong thư mục plan của sprint.
Autopilot (lộ trình) dự kiến có hai mức uỷ quyền ký cổng. [Tài liệu quy trình](PROCESS.vi.md) mô tả cả hai quy trình.

### 2.2 Bậc việc — việc đơn giản đi đường nhẹ

Bậc "làm thẳng" và bốn cỡ việc quyết độ dày tài liệu và độ sâu kiểm định; rủi ro chỉ được **nâng** cỡ, không hạ.
Agent khuyến nghị bậc trong tin trao đổi lúc tiếp nhận; bạn xác nhận.

| Cỡ | Dấu hiệu | Hồ sơ | Kiểm định |
|---|---|---|---|
| Làm thẳng | 1–2 thao tác, kết quả rõ; hoặc bạn nói "không cần sprint". Không áp khi chạm vùng rủi ro, file luật, secret, việc không hoàn tác — trừ khi bạn nói rõ không cần sprint | không hồ sơ, không sprint | agent tự kiểm (lệnh + kết quả mới chạy) và báo trong lời trả lời |
| Rất nhỏ | đổi chữ hoặc một chỗ, giữ nguyên hành vi và quyền, lời giao nêu rõ kết quả | một `TASK.md` hai phần (Kế hoạch · Kết quả) | tự kiểm ghi "chưa độc lập", hoặc agent khác kiểm nhanh |
| Nhỏ | sửa cục bộ một luồng có sẵn, một yêu cầu chức năng, không đổi hợp đồng | một `SPRINT.md` bốn phần | một reviewer khác người làm |
| Vừa | tính năng hay luồng mới, hoặc nhiều yêu cầu chức năng | bốn file SPEC · PLAN · PROGRESS · REPORT | Business Reviewer và Tech Reviewer |
| Lớn | nhiều phần, đổi hợp đồng / schema, hoặc rủi ro cao | bốn file + mục đổi hợp đồng + ADR + kế hoạch hoàn tác | hai reviewer + thẻ chuyên đề |

- Chạm secret, xác thực, đầu vào từ ngoài, API công khai, hạ tầng, migration dữ liệu hay file luật → nhãn
  `risk_tags`, cỡ tối thiểu là **lớn**, dù diff chỉ một dòng.
- **Phân vân giữa hai cỡ → chọn cỡ nặng hơn**: nghi có đổi hành vi hay hợp đồng thì không phải rất nhỏ
  ([`method/sizing.md`](../method/sizing.md) mục 1).
- `init --tiny` và `init --size small` dựng đúng hình hồ sơ; `check` báo khi hồ sơ không khớp cỡ.

### 2.3 Vai và tier — giao việc theo năng lực, không theo tên model

Chín vai agent chia ba nhóm; mỗi vai có tier; repo không chứa tên model thật.

- **Thực thi:** Analyst (điều phối, Tier 3) · Architect (Tier 3) · Implementer (Tier 2) · QA (Tier 2) · Researcher (Tier 1, thu thập nguồn). **Kiểm định:** Business
  Reviewer (Tier 4) · Tech Reviewer (Tier 3) · Gate Delegate (Tier 4, ký cổng khi được cấp quyền). Khi rủi ro cao, kéo thẻ phù hợp trong bốn chuyên đề security, data, backend và frontend. **Tư vấn:** Advisor (Tier 4, phản biện kế hoạch và đề xuất thay đổi).
- Tier 5 dành riêng cho người. Bảng tier → model nằm **ngoài repo**, do `AGENT_AGILE_TIERS` trỏ tới, dùng schema hiện hành `3`. Hình ma trận vai × hãng ở `tiers/ROLE-MATRIX.example.md`.
  Khi thiếu bảng, agent dùng chỉ định của bạn trong chat. [Cấu hình tier và schema cũ](../tiers/README.md#2-hợp-đồng-điểm-cắm-agent_agile_tiers)
- Effort là một số **1–5** dùng chung cho mọi hãng: sàn theo vai, nâng theo độ khó, chỉ định của bạn thắng
  ([`method/effort-scale.md`](../method/effort-scale.md)).
- Cạn hạn mức model: dừng tier đó, ghi vướng mắc, báo bạn — **không tự hạ tier**.
- Mỗi lần giao việc cho agent con, hồ sơ ghi đủ vai · tier · model · effort thực tế.

### 2.4 Bộ 42 skill và 17 agent

Skill là năng lực thường trực: agent rà danh mục trước mỗi hành động và tự gọi skill khớp tình huống.

- **42 skill**, năm nhóm: Quy trình (8: `intake`, `shaping-spec`, `writing-plan`, `running-sprint`,
  `closing-sprint`, `bug-triage`, `agile`, `rust-porting`) · Kỹ thuật (20: `tdd`, `debugging`, `gcp-devops`, `gcp-incident-response` và 16 skill tham chiếu như `python`, `rust`, `tauri-desktop`,
  `fastapi`, `postgres`, `react`, `deployment`…) · Kiểm định (7: `verify-before-done`, `code-review`,
  `plan-review`, `security-review`, `security-audit`, `web-qa`, `hooks-guardrails`) · Giao tiếp và tối ưu (5: `response-style`, `explain`,
  `id-convention`, `token-economy`, `progress-report`) · Meta (2: `writing-skills`, `eval-harness`).
- Skill **kỷ luật** (26) có luật sắt và được thử áp lực; skill **tham chiếu** (16) là bảng tra kỹ thuật và được
  thử truy xuất. 42 trong 42 skill có tệp thử đã chạy; `agile` 9/10 lượt GREEN (n = 2, chưa có lượt RED, AG-5 1/2).
- **17 agent** chuyên đề: 16 agent **chỉ đọc** (reviewer theo ngôn ngữ, bảo mật, CSDL, săn lỗi bị nuốt, kiểm
  comment, kiểm test, lần bản đồ code…) và `build-fixer` — agent duy nhất được sửa file, chỉ sửa đúng chỗ lỗi
  build đòi.
- Thứ tự gọi: skill quy trình trước, skill kỹ thuật sau. "Làm X" → định hình spec trước; "sửa lỗi" → debug trước.

### 2.5 Kiểm định độc lập

Kết luận Đạt chỉ đến từ bằng chứng **mới chạy** do agent **khác** người làm ghi.

- Reviewer nhận ngữ cảnh soạn riêng, không dán lịch sử phiên; được trả 0 phát hiện nhưng phải ghi phần không
  đánh giá.
- Một thang mức chung cho mọi phát hiện: **Chặn / Phải sửa / Nên sửa / Ghi chú**; một thang kết luận: **Đạt /
  Đạt có điều kiện / Không đạt**. Thang cũ của mọi nguồn quy về một bảng duy nhất. Reviewer phân vân giữa hai
  mức → chọn mức **nặng hơn** và nói rõ vì sao ([`method/severity.md`](../method/severity.md)).
- Việc chạm file luật, secret hay xác thực → `dual-review`: hai reviewer độc lập cùng rubric, cả hai Đạt mới Đạt.
- Từ cỡ vừa: cổng review bốn pha — review song song theo khía cạnh, gộp theo bằng chứng, kiểm đối kháng từng
  phát hiện Chặn / Phải sửa, và **lỗi thì đóng** (khía cạnh nào không chạy thì không ghi Đạt).
- "Chưa chạy", "chắc chạy được", "đã test" không kèm lệnh — không bao giờ là Đạt.

### 2.6 Máy kiểm: `init` · `check` · `index`

Ba công cụ Python chỉ dùng thư viện chuẩn (3.9+), chạy trên Windows và macOS, không cần cài gói nào.

- `init` dựng `.agile.json`, ba sổ gốc và khung sprint từ mẫu; mặc định chạy thử, **không bao giờ ghi đè**.
- `check` kiểm chuẩn tài liệu bằng 41 luật: đủ mục, mã đúng chuẩn, mỗi tiêu chí có kết quả kiểm, không ai tự
  chấm, cổng đã kết luận thì có câu nguyên văn. Thoát 0 = Đạt, 1 = Không đạt, 2 = lỗi đầu vào.
- `check --self` kiểm chính repo phương pháp: lõi sạch, ngân sách `AGENTS.md` (≤120 dòng, ≤10 KB), và luật
  **chống rò** — không một đường máy, tên người hay dự án riêng nào lọt vào lõi.
- `index` sinh lại khối "Đang mở" ở đầu ba sổ gốc để agent tra nhanh việc đang chạy.

### 2.7 Sổ tập trung

Dự án có thể bật một sổ Markdown ngoài repo để nhìn trạng thái nhiều dự án ở một chỗ.

- Bật bằng khoá `ledger.project` trong `.agile.json`; máy cấp mẫu đường kho sổ qua biến `AGENT_AGILE_LEDGER`.
- Ghi tại năm thời điểm: mở sprint, qua Cổng 1, quay lại thực thi, Cổng 2, đóng sprint — luôn kèm bằng chứng.
- `check` bắt sổ lệch hồ sơ (thiếu dòng, trạng thái cũ, file sổ không đọc được). Dự án không khai khoá thì
  không áp.

### 2.8 Chuẩn code `method/standards/`

Chuẩn là luật ngắn; skill giữ mẫu code và lý do.

- 7 chuẩn chung (`common/`: phong cách, test, bảo mật, git, code review, quy trình phát triển, giao việc agent)
  và 4 chuẩn theo ngôn ngữ (`python`, `typescript`, `react`, `web`).
- Implementer đọc chuẩn của ngôn ngữ đang viết; Tech Reviewer đọc khi review. Chuẩn **không** nạp vào luật lõi.
- Ngưỡng coverage mặc định 80 % cho code mới và code được sửa; đổi ngưỡng phải ghi lý do.

### 2.9 Quy tắc phiên bản

Số phiên bản `MAJOR.MINOR.PATCH`, mỗi đợt tăng đúng một phần, do thay đổi nặng nhất quyết.

- Dưới `1.0.0`, thay đổi gãy chỉ tăng MINOR; bản chưa phát hành mang hậu tố `-dev`.
- Agent **đề xuất** mức tăng kèm lý do ở Cổng 2; bạn quyết. Agent không tự tăng version, không ghi đè CHANGELOG.
- Ba manifest plugin và mục đầu `CHANGELOG.md` phải cùng một số — có test giữ điều này.

### 2.10 Nguồn gốc và giấy phép

Repo chưng cất từ các bộ skill mã nguồn mở. Nguồn, bản quyền và giấy phép nằm ở `NOTICE`; hồ sơ nguồn từng skill nằm ngoài repo.

- Phần từng lấy từ nguồn private đã được **viết lại phòng sạch**: bản cũ gỡ khỏi cây, người viết mới chỉ nhận
  danh sách ý; hiện không còn file nào chờ viết lại.
- Giấy phép của repo là **MIT**. Nội dung bên thứ ba giữ giấy phép
  gốc (`NOTICE`).

## 3. Cách hoạt động — một ví dụ

Bạn nói với agent trong thư mục dự án: *"Dùng agent-agile-team: thêm chức năng tra cứu đơn theo mã cho dự án
này."* Sáu bước diễn ra như sau.

| Bước | Ai làm | Tạo ra gì | Bạn làm gì |
|---|---|---|---|
| 1. Tiếp nhận | Analyst | **một tin trao đổi**: nhắc lại mục tiêu, vài câu hỏi phản biện (tra theo mã nào, ai dùng, xong là gì), khuyến nghị cỡ **vừa** (hành vi mới) và mở sprint; sau khi bạn xác nhận: một dòng yêu cầu `RQ-001` trong sổ REQUESTS kèm câu trả lời của bạn; giả định ghi nhãn ASSUMPTION; điểm còn chưa rõ gom thành câu hỏi cho Cổng 1 | trả lời tin trao đổi một lần (xác nhận mục tiêu, cỡ, có mở sprint) |
| 2. SPEC rồi PLAN | Analyst viết SPEC; Architect viết PLAN; Tech Reviewer soát PLAN | thư mục sprint `docs/plans/<ngày>-order-lookup/` với SPEC (người dùng cần gì, kịch bản KHI… THÌ…, tiêu chí thành công) và PLAN (từng việc: ai làm, kiểm ra sao, hoàn tác thế nào) | **Cổng 1:** đọc bản tóm tắt vài dòng, trả lời "duyệt" hoặc "điều chỉnh: …" |
| 3. Thực thi | Implementer (code, test), QA (chạy test) | code trên nhánh riêng; PROGRESS ghi từng việc kèm bằng chứng và các dòng `Phán quyết:` | không gì |
| 4. Kiểm định | Business Reviewer, Tech Reviewer — agent **khác** người làm | phát hiện có mức và bằng chứng; còn Chặn / Phải sửa thì quay lại bước 3 (một vòng) | không gì; sau 3 vòng còn lỗi thì chọn làm tiếp hay dừng |
| 5. REPORT | Analyst | REPORT: kết luận một câu, tóm tắt cho người không chuyên, kết quả kiểm, cách dùng, cách hoàn tác, việc để lại; sau khi bạn kết luận: spec sống của tính năng cập nhật, sprint đóng trong sổ SPRINTS | **Cổng 2:** Đạt / Đạt có điều kiện / Không đạt; rồi chọn gộp nhánh, push + PR, hay giữ nguyên |
| 6. Bài học | Analyst | bài học tái dùng ghi trong REPORT và vào nơi môi trường quy định; nợ để lại thành dòng `RQ-` mới | quyết có nâng bài học thành luật hay skill không |

Hồ sơ của đúng ví dụ này — bốn sprint (một cỡ vừa đủ bốn tài liệu, một cỡ nhỏ, hai cỡ rất nhỏ), ba sổ gốc và
một spec sống — nằm ở [`samples/order-desk/`](../samples/README.md).

## 4. Cấu trúc thư mục

Luật lõi ở một chỗ, chi tiết tách theo thư mục; mỗi thư mục có `README.md` riêng.

```text
agent-agile-team/
├── AGENTS.md            luật lõi — agent đọc mỗi phiên (≤120 dòng, ≤10 KB)
├── GEMINI.md            con trỏ tới AGENTS.md cho Antigravity
├── README.md · README.vi.md   giới thiệu ngắn (Anh · Việt)
├── method/              luật chơi: process, sizing, severity, evidence, review-gate, conventions
│   └── standards/       chuẩn code chung và theo ngôn ngữ
├── roles/               thẻ vai: executor/ (5) · verifier/ (2 + dual-review + 4 chuyên đề)
├── tiers/               ba tier, hợp đồng bảng tier → model và ma trận mẫu (tiers.example.json)
├── skills/              42 skill, mỗi skill một thư mục skills/<tên>/SKILL.md
├── agents/              17 agent chuyên đề, mỗi agent một file
├── templates/           khuôn hồ sơ: sprint/ (6) · registry/ (5) · project/agile.json
├── scripts/             init.py · check.py · index.py (+ _common.py)
├── tests/               bộ test pytest và fixture
├── samples/order-desk/  một dự án mẫu đã dùng thật, kết quả kỳ vọng cố định
├── hosts/               cài và nạp theo harness: claude · codex · antigravity · claude-desktop
├── docs/                OVERVIEW · GUIDE · INSTALL · MIGRATION · standardization · troubleshooting
├── NOTICE · LICENSE     bản quyền, giấy phép
├── CHANGELOG.md         mục mới nhất đứng đầu, trùng version của manifest
└── .claude-plugin/ · .codex-plugin/   manifest plugin cho Claude Code và Codex
```

Ý nghĩa khi dùng:

| Thư mục / file | Khi nào bạn hoặc agent chạm tới |
|---|---|
| `AGENTS.md` | nạp đầu **mọi** phiên; là bản rút gọn của `method/` — khác nhau thì `method/` thắng |
| `method/process.md` · `sizing.md` · `severity.md` · `evidence.md` | khi phân vân có được hỏi người dùng không, chọn cỡ việc, gán mức phát hiện, ghi kết quả kiểm |
| `method/review-gate.md` · `roles/verifier/dual-review.md` | khi review diff cỡ vừa trở lên, hoặc việc chạm luật / secret / xác thực |
| `roles/executor/*.md` · `roles/verifier/*.md` | khi giao vai cho một agent: mục đích, đầu vào, đầu ra, được làm, không được làm, khi nào dừng |
| `skills/<tên>/SKILL.md` | agent tự gọi theo tình huống; `tests/pressure.md` hay `tests/retrieval.md` là bằng chứng skill đã thử |
| `agents/<tên>.md` | Tech Reviewer kéo theo trigger; trên Codex / Antigravity đọc như thẻ vai trong brief |
| `templates/sprint/` · `templates/registry/` | `init` chép ra dự án của bạn; `templates/README.md` là hợp đồng khoá, tiêu đề, trạng thái mà `check` dựa vào |
| `templates/project/agile.json` → `.agile.json` | đường dẫn hồ sơ, ngưỡng coverage, sổ tập trung của từng dự án |
| `scripts/` | agent chạy trước mỗi cổng; bạn chỉ đọc dòng cuối |
| `samples/order-desk/` | xem hồ sơ thật trông thế nào trước khi mở sprint đầu tiên |
| `hosts/<harness>/README.md` | cài, kiểm, cập nhật, gỡ trên harness của bạn |
| `docs/troubleshooting.md` | triệu chứng → nguyên nhân → cách xử lý khi cài, cập nhật và dùng lần đầu |
| `docs/MIGRATION.md` | gặp tên skill cũ trong hồ sơ lịch sử; nâng cấp dự án từ bản `0.1`/`0.2` lên `0.3.0` |

Tra nhanh:

| Tôi muốn … | Mở file … |
|---|---|
| hiểu bộ này trong 5 phút | `docs/OVERVIEW.md` (file này), rồi `README.vi.md` |
| cài lên máy | `docs/INSTALL.md` (dán prompt cho agent) hoặc `hosts/<harness>/README.md` (tự gõ) |
| chạy sprint đầu tiên | `docs/GUIDE.md` |
| biết agent được phép làm gì, dừng khi nào | `AGENTS.md`, rồi `method/process.md` |
| biết việc này cỡ nào, có cần ADR không | `method/sizing.md`, `method/conventions.md` |
| xem một hồ sơ sprint mẫu | `samples/order-desk/docs/plans/` |
| biết mỗi mã (`FR`, `TK`, `VR`…) nghĩa gì | `skills/id-convention/SKILL.md` |
| biết `check` báo lỗi gì, vì sao | `scripts/README.md` mục "Luật của `check`" |
| sửa hay thêm skill | `skills/writing-skills/SKILL.md`, `skills/README.md` |
| biết bản quyền, giấy phép của nội dung bên thứ ba | `NOTICE`, `LICENSE` |
| gặp tên skill cũ trong hồ sơ lịch sử; nâng cấp từ bản cũ | `docs/MIGRATION.md` |
| cài rồi mà agent không biết luật; cập nhật rồi mà skill vẫn cũ | `docs/troubleshooting.md` |

## 5. Hồ sơ một sprint

Mỗi sprint là một thư mục. Cỡ vừa và lớn có bốn tài liệu, cỡ nhỏ dùng `SPRINT.md` và cỡ rất nhỏ dùng `TASK.md`.

| Tài liệu | Trả lời câu | Ai viết | Mã sống ở đây |
|---|---|---|---|
| SPEC | làm **cái gì**, cho ai, thế nào là xong | Analyst | `US` `FR` `SC` `CQ` |
| PLAN | làm **thế nào**, ai làm, kiểm ra sao | Architect | `TK` `RK` `DN` |
| PROGRESS | đang **ở đâu**, vướng gì, đã quyết gì; đầu file là **thẻ trạng thái** (năm mục; «Mâu thuẫn chờ quyết» là dòng con của mục vấn đề mới; ≤ 3.396 ký tự), bản tóm tắt sống của sprint | vai thực thi, cập nhật sau mỗi việc; nhật ký chỉ thêm, không sửa; thẻ cập nhật ngay khi có quyết định mới hay đổi | `BR` |
| REPORT | **kết quả**: kiểm được gì, phát hiện gì, dùng thế nào, hoàn tác thế nào | Analyst | `VR` `RF` `LN` `CO` |
| `SPRINT.md` | đủ bốn phần cho cỡ nhỏ | như trên | mã của cả bốn phần |
| `TASK.md` | Kế hoạch và Kết quả cho cỡ rất nhỏ | lập kế hoạch, rồi thực thi và kiểm định | `SC`, `TK`, `VR` |

Ba **sổ gốc** sống lâu hơn sprint, mỗi sổ có khối "Đang mở" ở đầu do `index` sinh: REQUESTS (mọi yêu cầu,
`RQ-`), SPRINTS (mọi sprint, `SPR-`), SPECS + spec sống từng tính năng (`FS-`). Nợ để lại của một sprint thành
một dòng `RQ-` mới — không ai phải mở REPORT cũ để tìm nợ.

Mã định danh có tiền tố **hai chữ cái** lấy từ tên tiếng Anh, luôn đi kèm tên ngắn trong chat ("`FR3` (tra theo
mã đơn)"). Bảng dưới liệt kê các **mã** chính:

| Mã | Tên | Nghĩa | Ở tài liệu |
|---|---|---|---|
| `RQ-` | request | một yêu cầu của bạn, theo thời gian (`RQ-001`) | sổ REQUESTS |
| `SPR-` | sprint | một sprint = một mục tiêu (`SPR-01`) | sổ SPRINTS |
| `FS-` | feature spec | spec sống của một tính năng đang chạy (`FS-001`) | sổ SPECS |
| `US` | user story | ai cần gì, vì sao | SPEC |
| `FR` | functional requirement | hành vi phải có; `FR1.2` là một kịch bản KHI… THÌ… | SPEC |
| `SC` | success criterion | thế nào là xong, đo được | SPEC |
| `CQ` | clarifying question | điều chưa rõ, hỏi một lần ở Cổng 1 | SPEC |
| `TK` | task | một việc: vai, tier, cách kiểm, hoàn tác; `TK2.3` là việc con | PLAN |
| `RK` | risk | rủi ro và cách giảm | PLAN |
| `DN` | decision | quyết định cần bạn | PLAN |
| `BR` | blocker | vướng mắc khiến agent dừng hỏi | PROGRESS |
| `VR` | verification result | kết quả một phép kiểm: Đạt · Không đạt · Chưa chạy · Không áp dụng | REPORT |
| `RF` | review finding | phát hiện của reviewer, mang mức Chặn / Phải sửa / Nên sửa / Ghi chú | REPORT |
| `LN` | lesson | bài học tái dùng | REPORT |
| `CO` | carry-over | việc để lại, có chủ và mốc | REPORT |

Frontmatter của mỗi tài liệu (khối khoá–giá trị ở đầu file, tiếng Anh) ghi cỡ, rủi ro, vai và nhãn agent, trạng
thái cổng kèm **câu duyệt nguyên văn** của bạn (hoặc câu `duyệt thay:` khi bạn đã cấp quyền) — `check` đọc chúng để bắt hồ sơ lệch.

## 6. Cài đặt và dùng

Cần **Git** và **Python 3.9+**; ba script không cần cài gói nào (chỉ `pytest` khi muốn chạy bộ test của repo).

**Repo công khai (MIT).** Clone được từ `https://github.com/OPC-VN/agent-agile-team` mà không cần quyền đặc biệt.

### 6.1 Cách nhanh nhất: để agent cài

Dán prompt ở cuối [`INSTALL.md`](INSTALL.md) vào Claude Code, Codex hoặc Antigravity. Agent đọc file đó, làm
lần lượt, và **hỏi trước** mỗi lần cài phần mềm, sửa file luật của harness hay đặt biến môi trường. Cài xong agent
chép nguyên dòng cuối của `check.py --self` cho bạn.

### 6.2 Tự làm — bước chung

```bash
git clone https://github.com/OPC-VN/agent-agile-team ~/agent-agile-team        # macOS, bash
```

```powershell
git clone https://github.com/OPC-VN/agent-agile-team "$HOME\agent-agile-team"  # Windows PowerShell
```

Windows PowerShell 5.1 không mở `~` cho `git`, `python`, `claude` — dùng `"$HOME\agent-agile-team"`. Trên macOS
mọi lệnh `python` dưới đây là `python3`.

### 6.3 Theo harness

| Harness | Skill và agent | Luật lõi cho mọi dự án | Chi tiết |
|---|---|---|---|
| **Claude Code** (terminal, IDE, tab Code của ứng dụng Claude) | `claude plugin marketplace add ~/agent-agile-team` rồi `claude plugin install agent-agile-team@agent-agile-team`; skill hiện với tiền tố `agent-agile-team:` | thêm một dòng `@~/agent-agile-team/AGENTS.md` vào `~/.claude/CLAUDE.md` | [`hosts/claude/`](../hosts/claude/README.md) |
| **Codex** (CLI hoặc desktop) | cài plugin từ `.codex-plugin/plugin.json` theo `codex plugin --help`, hoặc mở thẳng thư mục repo | ghép `AGENTS.md` vào `~/.codex/AGENTS.md` bằng một script sinh của môi trường, không chép tay | [`hosts/codex/`](../hosts/codex/README.md) |
| **Antigravity** | mỗi skill một liên kết thư mục từ `~/.gemini/antigravity/skills/<tên>` về `skills/<tên>/` của bản clone | ghép vào `~/.gemini/GEMINI.md` như Codex | [`hosts/antigravity/`](../hosts/antigravity/README.md) |
| Claude Desktop, tab chat | **chưa hỗ trợ** — dùng tab Code | — | [`hosts/claude-desktop/`](../hosts/claude-desktop/README.md) |

Trên Codex và Antigravity, 17 agent trong `agents/` là thẻ vai Markdown: brief của agent con ghi "đọc
`agents/<tên>.md` rồi làm theo".

### 6.4 Điểm cắm (tuỳ chọn)

Không đặt gì repo vẫn chạy. Muốn cố định thì đặt biến ở mức tài khoản, trỏ file **ngoài repo**, rồi mở phiên mới:

| Biến | Trỏ tới | Thiếu thì |
|---|---|---|
| `AGENT_AGILE_TIERS` | file JSON bảng tier → model (schema hiện hành `3` như trong `tiers/tiers.example.json`) | agent dùng chỉ định tier → model bạn nêu trong chat; chưa có thì hỏi ở Cổng 1 |
| `AGENT_AGILE_DENYLIST` | file văn bản từ cấm, một từ một dòng | `check --self` báo luật chống rò **Chưa chạy** (`NOT_CONFIGURED`) — không phải lỗi |
| `AGENT_AGILE_LEDGER` | mẫu đường file sổ tập trung, chứa `{project}` | chỉ dự án khai `ledger.project` mới dùng |

### 6.5 Kiểm sau khi cài

```bash
cd ~/agent-agile-team && python3 scripts/check.py --self                                   # macOS
```

```powershell
python "$HOME\agent-agile-team\scripts\check.py" --self --root "$HOME\agent-agile-team"    # Windows
```

Dòng cuối có `→ Đạt` là lõi nguyên vẹn. Rồi mở **phiên mới** và hỏi agent: *"luật lõi agent-agile-team nói gì về
hai cổng?"* — trả lời đúng là luật đã nạp.

### 6.6 Dùng lần đầu trong dự án của bạn

```bash
python3 ~/agent-agile-team/scripts/init.py .            # chạy thử: in sẽ tạo gì, không ghi
python3 ~/agent-agile-team/scripts/init.py . --apply    # tạo .agile.json + REQUESTS, SPRINTS, SPECS
python3 ~/agent-agile-team/scripts/check.py docs/plans  # kiểm hồ sơ sprint
python3 ~/agent-agile-team/scripts/index.py .           # sinh lại khối "Đang mở"
```

`init` không ghi đè file có sẵn; chạy lại không đổi gì. Sau đó giao việc bằng lời thường — ví dụ *"Dùng
agent-agile-team: thêm chức năng tra cứu đơn theo mã cho dự án này."* — và đọc tiếp [`GUIDE.md`](GUIDE.md).

Cập nhật: `git pull --ff-only` trong bản clone (Claude Code thêm `claude plugin marketplace update agent-agile-team`
và `claude plugin update agent-agile-team@agent-agile-team` — thiếu hai lệnh này thì bản cài vẫn là skill cũ; Antigravity
tạo liên kết cho skill mới thêm; Codex chạy lại script sinh luật). Gỡ không xoá sổ gốc hay hồ sơ sprint của dự án.
Lên bản lớn hơn (ví dụ `0.2` → `0.3.0`): đọc [`docs/MIGRATION.md`](MIGRATION.md) mục 4 — hồ sơ cũ vẫn hợp lệ, có thứ
mới để bật.

## 7. Câu hỏi thường gặp

**Tôi không phải lập trình viên, dùng được không?** Được ở vai người giao việc và nghiệm thu: bạn nói lời
thường, đọc bản tóm tắt vài dòng ở hai cổng, và được quyền hỏi "`FR3` là gì?". Phần kỹ thuật agent làm và tự ghi.

**Agent có tự push code hay deploy không?** Không. Push, PR, gộp nhánh chính, deploy là tác động ra ngoài — chỉ
sau Cổng 2 và khi bạn gật. Agent cũng không bỏ hook, không force-push, không hạ ngưỡng test để qua kiểm.

**Việc nhỏ cần hồ sơ nào?** Việc rất nhỏ dùng `TASK.md` hai phần và Cổng 1 là "đạt theo lời giao". Việc nhỏ dùng `SPRINT.md` bốn phần.
Cỡ vừa và lớn dùng bốn file riêng.

**Repo có chứa tên model, giá tiền hay tài khoản nào không?** Không. Repo chỉ biết ba tier; bảng tier → model,
danh sách từ cấm và nơi lưu bài học nằm ngoài repo, cắm vào qua biến môi trường. `check --self` bảo đảm lõi
không lộ dấu riêng của máy nào.

**Có cần Node, Docker hay dịch vụ ngoài không?** Không. Chỉ Git và Python 3.9+. Hai công cụ đo token
(`ccusage`, `repomix`) trong skill `token-economy` gọi qua `npx` khi bạn muốn, không bắt buộc.

**Chạy trên Windows được không?** Được. Bộ test chạy trên Ubuntu, Windows, macOS × Python 3.9 và 3.13 ở CI.
Lưu ý duy nhất: Windows PowerShell 5.1 không mở `~` cho chương trình ngoài.

**Hồ sơ sprint có bắt buộc nằm trong repo dự án không?** Không. Repo công khai thì đặt `visibility: public`
và `artifact_root` trỏ ra ngoài trong `.agile.json`; `check` chặn nếu hồ sơ nội bộ lại nằm trong repo công khai.

**Dùng cho việc không phải viết code được không?** Phương pháp và luật lõi viết cho phát triển phần mềm (code,
test, review, nhánh git); bộ mẫu tài liệu và ba công cụ không đòi code, nhưng phần lớn skill kỹ thuật và agent
reviewer là cho phần mềm.

## 8. Giới hạn hiện tại

Trung thực về chỗ chưa tới:

- **Quy trình bảy bước và Autopilot (lộ trình) đang chờ triển khai.** Quy trình hiện hành gồm sáu bước ở trên.
- **Repo công khai (MIT), chưa có Release công khai.** `0.3.0` là bản đầu tiên mang số không có
  hậu tố `-dev` (quy tắc ở `method/conventions.md` mục 4.1); chưa có Release công khai. Nâng cấp dự án đang dùng
  bản `0.1`/`0.2`: [`docs/MIGRATION.md`](MIGRATION.md) mục 4.
- **9/14 skill tham chiếu chưa đạt ngưỡng truy xuất** (đạt: `adr`, `deployment`, `rag-pageindex`, và `postgres`, `react` sau lượt thử lại ngày 12/11): agent tìm đúng chỗ nhưng nội dung còn
  thiếu để trả lời hẳn; đang bổ sung và sẽ đổi cách đo trước khi vá tiếp. Trong 91 câu thử chỉ 1 câu Không đạt.
- **Tệp thử skill chạy trên một dòng model** (Tier 2 cho vai QA, bản ghi cũ ghi `T3`). Kết quả có thể khác trên model khác.
- **Claude Desktop tab chat chưa hỗ trợ**; Codex và Antigravity không nạp `agents/` như agent riêng — đọc như thẻ vai.
- **`check` chứng minh hồ sơ nhất quán, không chứng minh nội dung đúng**: bằng chứng vẫn do agent khác chạy;
  `check` không mở link, không đọc kết quả thật trong ô bằng chứng.
- **Sổ tập trung:** `init` và `index` chưa tự ghi dòng sổ; so ngày theo ngày nên hai lần đổi trạng thái trong
  cùng ngày chỉ bắt được qua trạng thái.
- **Luật chống rò chỉ chạy khi có danh sách từ cấm** (biến `AGENT_AGILE_DENYLIST`); ở CI không có danh sách
  nên luật báo `NOT_CONFIGURED` và một test skip có lý do — không tính là Đạt.
- **Chưa có bản tiếng Anh** của skill, phương pháp và trang giới thiệu; frontmatter và `README.md` là tiếng Anh.

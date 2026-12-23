# agent-agile-team

![Quy trình agile cho đội agent AI: tiếp nhận, SPEC và PLAN, thực thi và kiểm định, báo cáo, bài học, với hai cổng người](docs/media/hero.svg)

> **Trạng thái: bản `0.20.1`, kho riêng tư (`.agile.json`: `"visibility": "private"`).**
> Cài: xem mục [Cài](#cài).
> Cài được trên Claude Code, Codex và Antigravity. Plugin chưa được đưa lên kho công khai. [README tiếng Anh](README.md)

## Tính năng

Phương pháp agile cho đội agent AI. Một người giao việc bằng lời thường, xác nhận một tin trao đổi lúc tiếp
nhận (mục tiêu, bậc việc, có mở sprint không) và chỉ trả lời ở đúng hai cổng; đội agent làm phần còn lại và ghi sổ.

- **Một quy trình, sáu bước, hai cổng người:** tiếp nhận (một tin trao đổi gom: nhắc lại mục tiêu, câu hỏi phản
  biện, khuyến nghị bậc, mở sprint hay làm thẳng) → SPEC + PLAN (**Cổng 1:** duyệt / điều chỉnh) →
  thực thi ↔ kiểm định (vòng lặp, khuyến nghị 3 vòng) → REPORT (**Cổng 2:** Đạt / Đạt có điều kiện / Không
  đạt) → bài học. Ở cổng, người dùng có thể xin vai kiểm định (Tier 3–4) khuyến nghị. Gate Delegate (Tier 4) chỉ duyệt thay khi có lời cấp rõ, có
  phạm vi và hạn.
  Việc 1–2 thao tác có kết quả rõ, hay người dùng nói "không cần sprint", thì làm thẳng, không hồ
  sơ. Agent chỉ dừng hỏi ở bốn trường hợp đã nêu tên; hỏi ngoài đó là lỗi quy trình.
- **Tier theo vai:** Researcher ở Tier 1 thu thập nguồn. Implementer và QA ở Tier 2. Analyst, Architect và Tech Reviewer ở Tier 3.
  Business Reviewer, Gate Delegate và Advisor ở Tier 4. Tier 5 dành riêng cho người.
  Mức nỗ lực (effort) dùng chung thang 1–5 cho mọi hãng. **Kiểm định độc lập với người làm.**
- **Tài liệu agent tra rẻ:** bốn tài liệu sprint (SPEC, PLAN, PROGRESS, REPORT; việc rất nhỏ dùng một
  `TASK.md` hai phần, việc nhỏ một `SPRINT.md` bốn phần) và ba sổ gốc dự án (yêu cầu, sprint, spec sống) có khối "Đang mở" ở đầu. Mọi mục có mã hai chữ cái
  (`FR3.2`, `TK4`, `RF2`).
- **42 skill và 17 agent** cho quy trình, kỹ thuật, kiểm định, giao tiếp và tối ưu token. Trong số 17 agent, 14 là công cụ của vai và 3 đảm nhiệm vai sprint có tên.
  `build-fixer` (Tier 2) được sửa file để khắc phục lỗi build.
- **Ba công cụ Python chỉ dùng thư viện chuẩn:** `init` dựng khung không ghi đè gì, `check` giữ chuẩn tài
  liệu, `index` sinh lại khối "Đang mở".

Lõi trung tính: không biết gì về máy, người hay dự án cụ thể nào. Môi trường dùng repo cắm vào qua năm điểm
cắm khai báo — nạp luật đầu phiên, `AGENT_AGILE_TIERS`, `AGENT_AGILE_DENYLIST`, nơi lưu bài học, cầu gọi chéo
hãng ([`hosts/README.md`](hosts/README.md)).

## Chuẩn tài liệu — đọc trước khi mở một sprint

Xem bảng thuật ngữ đầy đủ và nguồn luật của từng hàng. [docs/GLOSSARY.md](docs/GLOSSARY.md)

### Việc cỡ nào, cần tài liệu gì

| Bậc | Dấu hiệu | Tài liệu | Agent sau đọc gì trước |
|---|---|---|---|
| Làm thẳng | 1–2 thao tác có kết quả rõ hoặc người dùng nói rõ không cần sprint | lời trả lời kèm lệnh và kết quả | lời trả lời |
| Rất nhỏ (`tiny`) | đổi chữ hoặc sửa một chỗ, kết quả rõ, giữ nguyên hành vi và quyền | `TASK.md` gồm Kế hoạch và Kết quả | `TASK.md` |
| Nhỏ (`small`) | một luồng có sẵn, một yêu cầu chức năng, tối đa bốn việc cấp một | `SPRINT.md` đủ bốn phần | ba dòng Tiếp nối trong `SPRINT.md` |
| Vừa (`medium`) | hành vi hay luồng mới, nhiều hơn một yêu cầu hoặc vượt ngưỡng cỡ nhỏ | `SPEC.md` · `PLAN.md` · `PROGRESS.md` · `REPORT.md` | khối Tiếp nối trong `PROGRESS.md` |
| Lớn (`large`) | nhiều phần, đổi hợp đồng, giao diện hoặc lược đồ, hoặc rủi ro cao | bốn file, mục đổi hợp đồng, bản ghi quyết định kiến trúc (ADR) và kế hoạch hoàn tác | như Vừa |
| Chương trình | từ hai sprint cho một mục tiêu | `ROADMAP.md`. Mỗi sprint con là một **lát** tự định cỡ | `ROADMAP.md` mục Điểm vào |

Phân vân giữa hai bậc thì chọn bậc nặng hơn. Sáu dấu hiệu quyết định phần kèm. Hai bậc nhẹ nhất dùng một câu mỗi dấu hiệu. Bàn giao khác phiên dùng `HANDOFF.md` ở gốc thư mục sprint. Tra tên tệp trong bảng thuật ngữ. [Phần kèm](method/doc-addons.md) · [Bằng chứng](method/evidence.md)
Hồ sơ mới dùng tên tệp chuẩn viết hoa. Hồ sơ cũ giữ tên cũ. [Chuyển đổi](docs/MIGRATION.md)

### Khái niệm

| Tên | Nghĩa |
|---|---|
| Sprint | một mục tiêu, một thư mục hồ sơ, hai cổng theo cỡ |
| Cổng 1 · Cổng 2 | duyệt kế hoạch trước khi làm · nghiệm thu kết quả trước khi gộp |
| Dấu hiệu · phần kèm | điều quan sát được, chẳng hạn người làm ở phiên khác · mục hoặc file cần thêm |
| Rủi ro (`risk_tags`) | vùng nhạy cảm như bí mật, quyền hay file luật. Có nhãn rủi ro thì nâng lên cỡ lớn |
| Tiếp nối · Kế thừa | đọc gì trước, đang ở đâu, việc kế · lấy gì từ sprint trước |
| Nguồn sự thật | SPEC quyết phạm vi, PLAN quyết cách làm, PROGRESS ghi tình trạng, REPORT ghi kết quả đóng và Git ghi thay đổi đã đẩy hoặc gộp |
| Môi trường thực thi · Sau Cổng 2 | thư mục được ghi và giới hạn phạm vi · bước ghi thật và điểm lùi nếu có |
| Tier | năm mức giao theo vai, từ `Tier 1` đến `Tier 5`. Tier 5 dành riêng cho người |
| Vai · subagent | chín vai thuộc nhóm thực thi, kiểm định và tư vấn · `agents/` có 14 công cụ phục vụ vai và 3 agent đảm nhiệm vai có tên |

### Mã định danh

Bảng mã hồ sơ gồm **câu chuyện người dùng, yêu cầu, tiêu chí thành công, quyết định và các mục liên quan**. Quy ước cũng hướng dẫn cách ghi tham chiếu sản phẩm.

| Thuộc | Mã | Ví dụ |
|---|---|---|
| SPEC | `US` câu chuyện người dùng · `FR` yêu cầu chức năng · `SC` tiêu chí thành công · `CQ` câu hỏi cần chốt | `FR3.2` |
| PLAN | `TK` việc · `RK` rủi ro · `DN` quyết định cần người | `TK4` |
| PROGRESS | `BR` điều buộc dừng | `BR1` |
| REPORT | `VR` kết quả kiểm · `RF` phát hiện review · `LN` bài học · `CO` việc để lại | `RF2` |
| Sổ gốc (có gạch nối, không tái dùng) | `RQ-` yêu cầu · `SPR-` sprint · `FS-` spec sống | `RQ-014` |
| Sản phẩm (dự án gắn một sản phẩm, luôn có gạch nối) | `MOD-` · `FE-` · `UC-` · `SCR-` · `FR-` | `FE-01` |

Ghi mã kèm tên ngắn, chẳng hạn `TK4 (giao diện)`. Dùng tiền tố đã duyệt. Nối mã sản phẩm như `FR-47` với yêu cầu SPEC như `FR3` bằng dòng tham chiếu. [Chuẩn mã](skills/id-convention/SKILL.md)

### Thang chữ

| Thang | Giá trị |
|---|---|
| Kết luận (cổng, review) | Đạt · Đạt có điều kiện (không còn Chặn; phần còn mở được người dùng chấp nhận ghi rõ hoặc hoãn thành `CO` có chủ và mốc, hoặc tự kiểm ở cỡ rất nhỏ; chưa được phép gộp hay phát hành) · Không đạt |
| Kết quả một phép kiểm | Đạt · Không đạt · Chưa chạy · Không áp dụng (kèm lý do). Kết quả Đạt cần phép kiểm đã chạy |
| Mức phát hiện | Chặn · Phải sửa · Nên sửa · Ghi chú |
| Ưu tiên | Bắt buộc · Nên có · Có thì tốt · Không làm đợt này |
| Trạng thái sổ | mới · đang làm · xong · bỏ |

### Quy trình tóm tắt

| Bước | Ai | Ra gì |
|---|---|---|
| 1. Tiếp nhận | Analyst | một lượt trao đổi về mục tiêu, bậc và có mở sprint hay không, thêm dòng `RQ-` nếu mở sprint |
| 2. SPEC rồi PLAN → **Cổng 1** | Analyst và Architect, có Tech Reviewer hoặc Advisor kiểm PLAN từ cỡ vừa; người dùng hoặc agent được cấp quyền ký | `SPEC.md`, `PLAN.md` |
| 3. Thực thi | Implementer | commit theo `TK` và cập nhật `PROGRESS.md` |
| 4. Kiểm định | QA và reviewer độc lập với người làm | `VR`, `RF` |
| 5. REPORT → **Cổng 2** | Analyst viết báo cáo, người dùng hoặc agent được cấp quyền ký | `REPORT.md` |
| 6. Bài học | Analyst | `LN` và các dòng `RQ-` cho việc để lại |

Quy trình bảy bước (lộ trình) thêm bước Nghiên cứu với một tệp `RESEARCH.md` (lộ trình) trong thư mục plan của sprint.
Autopilot (lộ trình) và cấu trúc 13 skill (lộ trình) là các thay đổi đã lên kế hoạch.
Xem [tài liệu quy trình](docs/PROCESS.vi.md) và [trang sơ đồ quy trình](docs/process/index.html).

Agile mặc định tắt. Người dùng điều khiển bằng `/agent-agile-team:agile` trên Claude Code.

**Theo nền tảng.** Claude Code bật agile bằng lệnh trên. Trên Codex và Antigravity, bật agile cần dùng lối script. Agent ở đó nhận việc qua phần Giao của `HANDOFF.md` và ghi kết quả ở phần Trả.
Khi được giao thẳng trên Codex hoặc Antigravity mà thiếu `HANDOFF.md`, làm thẳng hoặc dùng `TASK.md` như khi agile tắt. Lối bật bằng script trên hai nền tảng này chưa được chạy thử. [Agile, mục 9](method/agile.md#9-ba-host)
Xem cách nạp luật lõi cho từng nền tảng. [hosts/](hosts/README.md)

## Cài

Dán prompt ở cuối [docs/INSTALL.md](docs/INSTALL.md) cho agent; agent làm theo file đó và hỏi trước khi chạm vào máy.
Tự làm theo từng harness: [`hosts/`](hosts/README.md). Claude Code tóm tắt:

```bash
git clone https://github.com/OPC-VN/agent-agile-team ~/agent-agile-team            # macOS, bash
claude plugin marketplace add ~/agent-agile-team
claude plugin install agent-agile-team@agent-agile-team
```

```powershell
git clone https://github.com/OPC-VN/agent-agile-team "$HOME\agent-agile-team"      # Windows PowerShell
claude plugin marketplace add "$HOME\agent-agile-team"
claude plugin install agent-agile-team@agent-agile-team
```

rồi thêm dòng `@~/agent-agile-team/AGENTS.md` vào `~/.claude/CLAUDE.md` để luật lõi nạp ở mọi phiên. Kiểm:
`python scripts/check.py --self` kết thúc bằng `Đạt`. Lỗi hay gặp: [docs/troubleshooting.md](docs/troubleshooting.md).

## Trạm dữ liệu

Hồ sơ sprint và sổ gốc vẫn nằm trong dự án dùng plugin. Sản phẩm kỹ thuật khác (tài liệu, hạ tầng, hỗ trợ, bảo mật, sự cố, báo cáo) đặt ở trạm `09_ENGINEERING` khai trong `workspace.station.json`; thêm `--client <tên>` thì nằm dưới `_PROJECTS/<tên>/`.

- **Cài trong OpcOS** (đã đặt `OPCOS_ROOT` hoặc `OPCOS_WORKSPACES`): từ gốc plugin chạy `python scripts/station_resolve.py slot docs`.
- **Cài riêng lẻ:** chạy `python scripts/station_resolve.py init --station "<đường dẫn tuyệt đối>"`, rồi `slot <ô>` với cùng `--station`, hoặc đặt `WS_AGENT_AGILE_TEAM`. Bản cài từ cache chưa chỉ trạm thì báo `WS_STATION_UNSET`.

## Sprint đầu tiên

[docs/GUIDE.vi.md](docs/GUIDE.vi.md) dẫn người mới đi một sprint. Vai ba tài liệu: README này là cửa vào (giới thiệu và cài), `docs/GUIDE.md` đi một sprint đầu tiên từng bước, `docs/OVERVIEW.md` là toàn cảnh và tra cứu; [`samples/order-desk/`](samples/README.md) là một dự án
sau bốn sprint. Tổng quan cả repo cho người mới (tính năng, cách hoạt động, cấu trúc, cài đặt):
[docs/OVERVIEW.md](docs/OVERVIEW.md) — cũng là trang web <https://github.com/OPC-VN/agent-agile-team>.

## Cấu trúc

| Đường dẫn | Mục đích |
|---|---|
| `AGENTS.md` | Luật lõi nạp đầu phiên (ngân sách ≤120 dòng, ≤10 KB) |
| `method/` | Quy trình, cỡ việc, thang mức, bằng chứng, quy ước, cổng review; `standards/` là các chuẩn code |
| `roles/` · `tiers/` | Thẻ vai (thực thi, kiểm định, chuyên đề); định nghĩa tier và hợp đồng bảng tier |
| `skills/` · `agents/` | Skill để phẳng (`skills/<tên>/SKILL.md`) và agent chỉ đọc. `build-fixer` (Tier 2) được sửa file để khắc phục lỗi build |
| `templates/` | Mẫu tài liệu sprint, sổ gốc, cấu hình dự án |
| `scripts/` · `tests/` · `samples/` | `init`, `check`, `index`; test; dự án mẫu kèm kết quả kỳ vọng |
| `hosts/` | Cài và nạp theo từng harness, điểm cắm của lớp riêng |
| `docs/` | Tổng quan repo, [bảng thuật ngữ](docs/GLOSSARY.md), bảng tên cũ → tên mới, hồ sơ áp khuôn chuẩn hóa và xử lý sự cố |

## Skill và lệnh

Plugin có 42 skill; agent tự nạp skill khi việc khớp: skill quy trình (tiếp nhận, viết SPEC, lập PLAN, chạy sprint, kiểm trước khi nói «xong», đóng sprint), skill kỹ thuật (Python, Rust, React, PostgreSQL, triển khai, xử lý lỗi và nhiều hơn) và skill giao tiếp. Thư mục `commands/` có hai lệnh gạch chéo: `agile-goal` và `progress-report`. Hằng ngày bạn chỉ cần tả việc bằng lời thường, agent tự chọn skill phù hợp.

## Demo và mẫu

Ví dụ làm trọn vẹn nằm ở [`samples/order-desk/`](samples/README.md): một dự án nhỏ sau bốn sprint, có đủ tài liệu sprint, ba sổ gốc và kết quả kiểm kỳ vọng, để bạn thấy hồ sơ trông ra sao trước khi tự bắt đầu. [docs/GUIDE.vi.md](docs/GUIDE.vi.md) dẫn đi một sprint từng bước.

## Thuộc hệ OpcOS

agent-agile-team là plugin cài riêng được: bạn cài một mình trên Claude Code, Codex hay Antigravity bằng các lệnh ở trên và không cần thêm gì. Repo cũng là một plugin của hệ sinh thái OpcOS, nơi nó cung cấp quy trình phát triển; vai của repo trong hệ đó nằm ở [ECOSYSTEM.md](ECOSYSTEM.md).

## Ghi nhận

Nguồn, thông báo bản quyền và giấy phép: [NOTICE](NOTICE).

## Giấy phép

Repo phát hành theo giấy phép MIT; xem toàn văn ở [LICENSE](LICENSE). Bạn được dùng, sao chép, sửa và phân phối lại, kể cả thương mại, miễn là giữ thông báo bản quyền. Nội dung bên thứ ba giữ giấy phép riêng, ghi ở [NOTICE](NOTICE).

## Tác giả

**Nguyễn Quang Đức** (Tobi) — nhà sáng lập, CEO KPIM và đồng sáng lập COMPA Class; chuyên gia Data/AI và giảng viên công nghệ tại Việt Nam.

Website: https://opc-os.one/ · GitHub: [OPC-VN](https://github.com/OPC-VN) · Liên hệ: ducnguyen.ams@gmail.com

Repo: <https://github.com/OPC-VN/agent-agile-team>.

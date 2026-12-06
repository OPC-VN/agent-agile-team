# agent-agile-team

![Quy trình agile cho đội agent AI: tiếp nhận, SPEC và PLAN, thực thi và kiểm định, báo cáo, bài học, với hai cổng người](docs/media/hero.svg)

> **Trạng thái: bản `0.13.1`, kho riêng tư (`.agile.json`: `"visibility": "private"`).** Cài được trên Claude Code,
> Codex và Antigravity; chưa đưa lên kho plugin công khai nào. Bản tiếng Anh: [README.md](README.md).

## Tính năng

Phương pháp agile cho đội agent AI. Một người giao việc bằng lời thường, xác nhận một tin trao đổi lúc tiếp
nhận (mục tiêu, bậc việc, có mở sprint không) và chỉ trả lời ở đúng hai cổng; đội agent làm phần còn lại và ghi sổ.

- **Một quy trình, sáu bước, hai cổng người:** tiếp nhận (một tin trao đổi gom: nhắc lại mục tiêu, câu hỏi phản
  biện, khuyến nghị bậc, mở sprint hay làm thẳng) → SPEC + PLAN (**Cổng 1:** duyệt / điều chỉnh) →
  thực thi ↔ kiểm định (vòng lặp, khuyến nghị 3 vòng) → REPORT (**Cổng 2:** Đạt / Đạt có điều kiện / Không
  đạt) → bài học. Ở cổng, người dùng có thể xin T1 khuyến nghị; T1 chỉ duyệt thay khi có lời cấp rõ, có
  phạm vi và hạn (mặc định tắt).
  Việc 1–2 thao tác có kết quả rõ, hay người dùng nói "không cần sprint", thì làm thẳng, không hồ
  sơ. Agent chỉ dừng hỏi ở bốn trường hợp đã nêu tên; hỏi ngoài đó là lỗi quy trình.
- **Vai theo tier, không theo tên model:** Analyst, Architect, Implementer, QA, Researcher (T3, tìm đọc, không
  kết luận), Business Reviewer, Tech Reviewer, Gate Delegate, Advisor (chín vai, ba nhóm: thực thi, kiểm định, tư vấn); tier `T1` tư duy · `T2` thực thi · `T3` việc vặt và chạy test;
  effort là một số 1–5 dùng chung cho mọi hãng. **Người làm không tự chấm.**
- **Tài liệu agent tra rẻ:** bốn tài liệu sprint (SPEC, PLAN, PROGRESS, REPORT; việc rất nhỏ dùng một
  `SPRINT.md` hai phần, việc nhỏ một `SPRINT.md` bốn phần) và ba sổ gốc dự án (yêu cầu, sprint, spec sống) có khối "Đang mở" ở đầu. Mọi mục có mã hai chữ cái
  (`FR3.2`, `TK4`, `RF2`).
- **42 skill và 17 agent** cho quy trình, kỹ thuật, kiểm định, giao tiếp và tối ưu token; agent chỉ đọc, riêng
  `build-fixer` được sửa file (T2).
- **Ba công cụ Python chỉ dùng thư viện chuẩn:** `init` dựng khung không ghi đè gì, `check` giữ chuẩn tài
  liệu, `index` sinh lại khối "Đang mở".

Lõi trung tính: không biết gì về máy, người hay dự án cụ thể nào. Môi trường dùng repo cắm vào qua năm điểm
cắm khai báo — nạp luật đầu phiên, `AGENT_AGILE_TIERS`, `AGENT_AGILE_DENYLIST`, nơi lưu bài học, cầu gọi chéo
hãng ([`hosts/README.md`](hosts/README.md)).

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

## Sprint đầu tiên

[docs/GUIDE.md](docs/GUIDE.md) dẫn người mới đi một sprint. Vai ba tài liệu: README này là cửa vào (giới thiệu và cài), `docs/GUIDE.md` đi một sprint đầu tiên từng bước, `docs/OVERVIEW.md` là toàn cảnh và tra cứu; [`samples/order-desk/`](samples/README.md) là một dự án
sau bốn sprint. Tổng quan cả repo cho người mới (tính năng, cách hoạt động, cấu trúc, cài đặt):
[docs/OVERVIEW.md](docs/OVERVIEW.md) — cũng là trang web <https://github.com/OPC-VN/agent-agile-team>.

## Cấu trúc

| Đường dẫn | Mục đích |
|---|---|
| `AGENTS.md` | Luật lõi nạp đầu phiên (ngân sách ≤120 dòng, ≤10 KB) |
| `method/` | Quy trình, cỡ việc, thang mức, bằng chứng, quy ước, cổng review; `standards/` là các chuẩn code |
| `roles/` · `tiers/` | Thẻ vai (thực thi, kiểm định, chuyên đề); định nghĩa tier và hợp đồng bảng tier |
| `skills/` · `agents/` | Skill để phẳng (`skills/<tên>/SKILL.md`); agent (chỉ đọc, riêng `build-fixer` được sửa — T2) |
| `templates/` | Mẫu tài liệu sprint, sổ gốc, cấu hình dự án |
| `scripts/` · `tests/` · `samples/` | `init`, `check`, `index`; test; dự án mẫu kèm kết quả kỳ vọng |
| `hosts/` | Cài và nạp theo từng harness, điểm cắm của lớp riêng |
| `docs/` | Tổng quan repo; bảng tên cũ → tên mới; hồ sơ áp khuôn chuẩn hóa; xử lý sự cố |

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

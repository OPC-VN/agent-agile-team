---
title: Agile process reference
type: reference
status: active
updated: 2026-12-07
---

# Quy trình agile

> **Kết luận:** Khi người dùng bật agile, plugin áp dụng sáu bước với hai cổng duyệt. Quy trình bảy bước và các chức năng mang nhãn **(lộ trình)** là đích đã duyệt.

[English](PROCESS.md)

**Mục lục**

1. [Đang có và lộ trình](#current-and-roadmap)
2. [Định nghĩa và khái niệm](#concepts)
3. [Các bước](#steps)
4. [Chế độ và lệnh](#commands)
5. [Trạng thái và thang chữ](#status)
6. [Vai và tier](#roles)
7. [Cổng và người ký](#gates)
8. [Bốn điều kiện dừng](#stop-conditions)
9. [Bảy mục luôn chặn](#always-blocked)
10. [Cỡ việc](#sizes)
11. [Danh mục tài liệu](#documents)
12. [Cấu trúc skill](#skills)
13. [Nguồn luật và đọc tiếp](#sources)

<a name="current-and-roadmap"></a>

## 1. Đang có và lộ trình

| Đang có | Đích đã duyệt |
|---|---|
| Sáu bước từ tiếp nhận đến bài học, hai cổng duyệt | Quy trình bảy bước (lộ trình), có Bước 0 để bật và Bước 2 để nghiên cứu |
| Công tắc theo phiên hoặc theo repo, chế độ auto và manual | Autopilot (lộ trình) có hai mức uỷ quyền |
| Bốn tài liệu SPEC, PLAN, PROGRESS, REPORT từ cỡ vừa và HANDOFF khi cần | `RESEARCH.md` và `SUMMARY.html` (lộ trình), cùng bảng ánh xạ tên tài liệu OpcOS (lộ trình) |
| Rà SPEC/PLAN, bảng truy vết và kiểm định độc lập | Checklist SPEC, đối soát hai chiều, khoá test bằng biên nhận, luật hội tụ (lộ trình) |
| Skill `worktrees` hướng dẫn dùng cây làm việc tách riêng | Tuỳ chọn cách ly `isolation` (lộ trình) |
| Skill riêng theo nhóm công việc | Một skill gốc và 12 nhánh (lộ trình) |

Luật hiện hành nằm trong [AGENTS.md](../AGENTS.md) và [quy trình sáu bước](../method/process.md). Các phần có nhãn lộ trình dẫn theo bản phân tích lộ trình đã duyệt 07/12/2026.

<a name="concepts"></a>

<a id="concepts"></a>

## 2. Định nghĩa và khái niệm

| Khái niệm | Nghĩa |
|---|---|
| Agile bật / tắt | Mặc định tắt. Người dùng gõ lệnh để đổi công tắc. Khi tắt, làm việc thường theo luật dự án. |
| Auto | Chế độ mặc định khi bật. Gate Delegate ký trong phạm vi lời cấp, có ngoại lệ ở mục 7. |
| Manual | Người dùng ký cả hai cổng, quyết định tại điểm dừng và chọn phiên bản. |
| Autopilot (lộ trình) | Hai mức uỷ quyền. Một mức giữ Cổng 2 cho người, mức toàn phần giao cả hai cổng cho người duyệt thay Tier 4. |
| Gate Delegate | Người duyệt thay Tier 4 ở phiên mới, độc lập với người làm và Advisor của sprint, chỉ ký trong lời cấp. |
| Cổng 1 và Cổng 2 | Cổng 1 duyệt đặc tả và kế hoạch trước khi thực thi. Cổng 2 nghiệm thu kết quả trước khi chọn cách xử lý nhánh trong phạm vi lời cấp. |
| Tier | Bậc năng lực gắn với vai, từ tìm nguồn, thi công, phân tích và rà kỹ thuật đến phản biện nghiệp vụ và ký cổng. |
| Tệp sàn cứng và tệp rào | Tệp chứa quy tắc lõi hoặc cơ chế bảo vệ. Khi PLAN khai chạm các tệp này, cổng hiện hành về người. |
| Duyệt 5 ý | Trình thay đổi, vị trí, ảnh hưởng, lợi ích, rủi ro kèm cách hoàn tác. Người dùng xác nhận trong chat trước khi sửa luật. |
| Bốn điều kiện dừng | Không đảo ngược, bảo mật hoặc secret, ngoài phạm vi, hoặc kế hoạch hỏng. Xem mục 8 để biết dừng ở đâu. |
| Bảy mục luôn chặn | Danh sách đóng ở mục 9. Người duyệt thay có thể hoãn, bỏ hoặc đổi cách làm phần bị chặn. |
| Cỡ việc | Bậc quyết định hồ sơ, kiểm định và cổng. Rủi ro chỉ nâng cỡ. |
| `RESEARCH.md` (lộ trình) | Một tệp chứng cứ trước SPEC, đặt thẳng trong thư mục plan cạnh SPEC và PLAN. Mỗi nhận định mang trạng thái quan sát, suy ra hoặc chưa biết. |
| Checklist SPEC (lộ trình) | Danh sách kiểm dùng khi rà đặc tả trước Cổng 1. |
| Đối soát / đối soát mở rộng (lộ trình) | Đối chiếu nguồn với SPEC, truy vết xuôi và ngược từ câu chuyện đến tiêu chí đo. Rà mở rộng so thêm luật, tệp sàn, hồ sơ đang mở, ca biên và hoàn tác. |
| Khoá test bằng biên nhận (lộ trình) | Ghi lệnh, lỗi khi test đỏ, mã băm SHA-256 của tệp test và người soát. Khi test xanh, so lại mã băm. |
| Luật hội tụ (lộ trình) | Yêu cầu thiếu kết quả kiểm Đạt quay lại thực thi. Tối đa ba vòng sửa mỗi lượt giao. |
| `isolation` (lộ trình) | Cách ly sprint bằng cây làm việc riêng, làn Git của OpcOS hoặc cây làm việc dùng chung, tùy cỡ và điều kiện. |
| Lát | Một gói việc của lộ trình. Mã sprint được cấp khi mở lát. Các lát trong một đợt có thể chạy song song nếu phạm vi tệp tách nhau. |
| Mã hồ sơ và mã mục | Sổ cấp mã ổn định cho yêu cầu, tính năng và sprint. Mỗi tài liệu dùng tiền tố riêng cho các mục bên trong. |
| `SUMMARY.html` (lộ trình) | Bản HTML tự chứa cho người đọc, sinh sau khi gộp và đẩy thành công theo lời cấp. Nội dung và số liệu lấy từ hồ sơ đã kiểm. |
| Mission và Task trong Orbit (lộ trình) | Một sprint là một Mission, mỗi việc là một Task có vòng sửa riêng, chạy trong Khung đã được người dùng ký. |

Quy tắc đặt mã, kèm tên ngắn, giữ mã khi bỏ mục và tham chiếu chéo nằm trong [id-convention](../skills/id-convention/SKILL.md).

Các tài liệu sprint và sổ gốc dùng những **tiền tố định danh** sau. Mỗi tiền tố đi cùng loại mục mà nó nhận diện.

| Tài liệu hoặc sổ | Tiền tố và loại mục |
|---|---|
| Sổ gốc | `RQ-` yêu cầu, `FS-` đặc tả tính năng sống, `SPR-` sprint. |
| SPEC | `US` câu chuyện người dùng, `FR` yêu cầu chức năng, `SC` tiêu chí thành công, `CQ` câu hỏi cần làm rõ. |
| PLAN | `TK` việc, `RK` rủi ro, `DN` quyết định cần người dùng. |
| PROGRESS | `BR` vướng mắc. |
| REPORT | `VR` kết quả kiểm, `RF` phát hiện, `LN` bài học, `CO` việc để lại. |

<a name="steps"></a>

<a id="steps"></a>

## 3. Các bước

### Sáu bước hiện hành

| Bước | Việc | Người làm và kết quả |
|---|---|---|
| 1 | Tiếp nhận | Analyst gửi một tin gom, nêu mục tiêu, cỡ và có cần sprint. Tin này không chờ phản hồi. Việc cần hồ sơ có dòng trong REQUESTS. |
| 2 | SPEC → PLAN → Cổng 1 | Analyst viết SPEC, Architect viết PLAN. Từ cỡ vừa, Tech Reviewer hoặc Advisor rà kế hoạch. Người ký duyệt trước khi thi công. |
| 3 | Thực thi | Implementer và QA làm việc theo PLAN, ghi PROGRESS. Điều chỉnh kỹ thuật trong phạm vi được ghi vào nhật ký. |
| 4 | Kiểm định | Business Reviewer và Tech Reviewer kiểm độc lập theo cỡ. Nếu còn Chặn hoặc Phải sửa thì quay Bước 3, theo luật vòng kiểm định. |
| 5 | REPORT → Cổng 2 | Analyst gom bằng chứng, phát hiện, cách dùng, hoàn tác và việc để lại. Người ký kết luận nghiệm thu. |
| 6 | Bài học | Analyst ghi bài học, nơi lưu và đề xuất nâng luật nếu cần. |

Phần kiểm định và thi công lặp ở Bước 3–4. Khi lượt giao đã qua ba vòng sửa mà vẫn gặp cùng lỗi, thiếu tiến triển hoặc còn hồi quy, dừng lượt đó và bàn giao lên tier cao hơn trong quyền đã cấp. Người nhận có vòng sửa riêng. Xem [quy trình, mục 6](../method/process.md#6-bước-4--kiểm-định-bởi-agent-khác-vòng-lặp).

### Bảy bước sau khi bật (lộ trình)

Bước 0 (lộ trình) là thao tác mở quy trình. Bảy bước làm việc được đánh số từ 1 đến 7.

| Bước | Việc | Người làm và kết quả |
|---|---|---|
| 0 | Bật và chọn chế độ (lộ trình) | Người dùng bật công tắc, chọn chế độ và cách ly `isolation` (lộ trình). |
| 1 | Tiếp nhận (lộ trình) | Analyst Tier 3 gửi một tin gom và ghi yêu cầu vào REQUESTS. |
| 2 | Nghiên cứu và làm rõ (lộ trình) | Điều phối tìm `RESEARCH.md` (lộ trình) trong thư mục plan. Researcher Tier 1 bổ sung hoặc nghiên cứu mới, Analyst và Architect thảo luận một lượt, tối đa hai. |
| 3 | SPEC → PLAN → rà → Cổng 1 (lộ trình) | Analyst và Architect viết hồ sơ. Advisor phiên mới rà, dùng Checklist SPEC và đối soát hai chiều (lộ trình), rồi người có thẩm quyền ký. |
| 4 | Thực thi (lộ trình) | Implementer Tier 2 làm trong cây làm việc được giao, cập nhật PROGRESS và khoá test bằng biên nhận (lộ trình). |
| 5 | Kiểm định (lộ trình) | Tech Reviewer Tier 3 và Business Reviewer Tier 4 kiểm. Việc sửa luật cần hai Tech Reviewer độc lập. Luật hội tụ (lộ trình) đưa yêu cầu thiếu bằng chứng Đạt về Bước 4. |
| 6 | REPORT → Cổng 2 → xử lý nhánh (lộ trình) | Người ký nghiệm thu. Khi Đạt và có lời cấp, gộp, đẩy và dọn cây làm việc. Điều phối sinh `SUMMARY.html` (lộ trình) sau khi gộp và đẩy thành công. |
| 7 | Bài học (lộ trình) | Analyst ghi bài học và đề xuất điều chỉnh luật nếu cần. |

**Cách ly sprint (lộ trình).** Tuỳ chọn `isolation` (lộ trình) mặc định dùng `worktree` từ cỡ vừa và đặt cây làm việc ngoài thư mục plugin. `lane` dùng làn Git của OpcOS khi có hỗ trợ. `shared` dành cho làm thẳng và cỡ rất nhỏ.

**Nghiên cứu (lộ trình).** Từ cỡ vừa, bổ sung vào đúng một tệp `RESEARCH.md` (lộ trình) ở thư mục plan, cạnh SPEC và PLAN. Dùng mục Nghiên cứu trong `SPRINT.md` hoặc `TASK.md` cho cỡ tương ứng. Vị trí `evidence/` dành cho các bằng chứng khác.

**Rà hồ sơ (lộ trình).** Mỗi quan sát được đưa vào SPEC hoặc ghi rõ lý do bỏ. Đối soát hai chiều (lộ trình) nối câu chuyện, yêu cầu, việc và tiêu chí, mỗi tiêu chí có lệnh đo. Đối soát mở rộng (lộ trình) kiểm tệp sàn, xung đột với hồ sơ đang mở, ca biên và hoàn tác. Điều chưa biết thành câu hỏi làm rõ hoặc giả định ghi rõ.

**Khoá test bằng biên nhận (lộ trình).** Chạy để thấy test hỏng đúng lý do, ghi biên nhận, rồi kiểm mã băm ở lượt test xanh. Khi test sai kỹ thuật, Tech Reviewer có thể mở khoá và ghi phán quyết vào PROGRESS. Đổi điều test kỳ vọng là điều kiện dừng.

**Luật hội tụ (lộ trình).** Hết ba vòng sửa của một lượt giao, Tier 4 quyết ở auto hoặc người dùng quyết ở manual.

<a name="commands"></a>

## 4. Chế độ và lệnh

Bảng công tắc áp dụng ở Claude Code khi trình xử lý lệnh của plugin đã chạy.

| Người dùng gõ | Tác dụng |
|---|---|
| `/agent-agile-team:agile` | Bật phiên hiện tại ở chế độ auto. |
| `/agent-agile-team:agile always` | Bật cho mọi phiên của repo. |
| `/agent-agile-team:agile manual` | Bật chế độ manual, người dùng ký hai cổng. |
| `/agent-agile-team:agile stop` | Tắt agile và secure cho phiên này, xoá manual và always ở repo. Secure của phiên khác giữ nguyên. |
| `/agent-agile-team:agile status` | Chỉ báo trạng thái, không đổi công tắc. |
| `/agent-agile-team:agile secure` hoặc `/agent-agile-team:agile secure on` | Bật rào secure cho phiên này, độc lập với agile. |
| `/agent-agile-team:agile secure off` hoặc `/agent-agile-team:agile secure stop` | Tắt secure cho phiên này, giữ trạng thái agile. |
| `/agent-agile-team:agile autopilot` (lộ trình) | Chưa có, gõ lệnh này không làm gì. |
| `/agent-agile-team:agile autopilot gate2` (lộ trình) | Chưa có, gõ lệnh này không làm gì. |

Claude Code cũng nhận dạng dạng ngắn `/agile`. Khi phiên thiếu dòng trạng thái của `SessionStart`, kiểm xem plugin và hook (trình xử lý sự kiện) đã chạy. Skill chỉ đọc và báo trạng thái, đồng thời ghi một vướng mắc tạm dừng cho mỗi sprint mở sau lệnh `stop` có hiệu lực. Xem [skill agile](../skills/agile/SKILL.md).

| Lệnh hỗ trợ | Tác dụng |
|---|---|
| `/agent-agile-team:explain` | Diễn giải tin trước, đoạn trích hoặc tệp chỉ định bằng lời dễ hiểu, giữ nguyên dữ kiện. [Skill explain](../skills/explain/SKILL.md) |
| `/agent-agile-team:progress-report` | Báo tiến độ từ sổ, hồ sơ sprint và Git, chỉ đọc, dùng được khi agile tắt. Có thể chỉ định mã sprint hoặc đường dẫn. [Lệnh progress-report](../commands/progress-report.md) |
| `/agent-agile-team:agile-goal` | In một khối `/goal` từ sprint đang mở hoặc được chỉ định. Người dùng gửi khối đó để đặt mục tiêu. [Lệnh agile-goal](../commands/agile-goal.md) |

### Codex và Antigravity

| Cách dùng | Trạng thái |
|---|---|
| Công tắc bằng lệnh chat | Hai nền tảng chưa có hook công tắc. Thiếu dòng trạng thái thì các skill quy trình tự loại, luật hành vi của dự án vẫn áp dụng. |
| Giao việc trực tiếp | Có thể chỉ định một việc và skill phù hợp trong chat. Việc nhỏ, rõ phạm vi có thể dùng mẫu `TASK.md` khi muốn ghi hồ sơ gọn. |
| Đường dự phòng | Người dùng tự chạy `python scripts/agile_state.py always --project <project-dir>` rồi dán dòng trạng thái `agile: ON …` từ `status`. Luật hiện hành ghi cách này **Chưa chạy** trên hai nền tảng. |

Đường dự phòng dùng cờ repo trong thư mục trạng thái chung. Phiên Claude Code cùng repo có thể đọc cờ và báo `non-hook ON`, secure vẫn độc lập. Xem [luật về ba nền tảng](../method/agile.md#9-ba-host), [hướng dẫn Codex](../hosts/codex/README.md) và [hướng dẫn Antigravity](../hosts/antigravity/README.md).

<a name="status"></a>

## 5. Trạng thái và thang chữ

| Nơi ghi | Giá trị và cách đọc |
|---|---|
| Cổng 1 trong SPEC và PLAN | Chưa duyệt thì `pending`, Đạt ghi `approved` để mở thực thi. Nếu cần chỉnh, cập nhật hồ sơ và trình lại. |
| Cổng 2 trong REPORT | Đạt (`pass`), Đạt có điều kiện (`conditional_pass`), Không đạt (`fail`). Chờ ký ghi `pending`. |
| Yêu cầu trong REQUESTS | mới · đang làm · xong · bỏ. |
| Sprint trong SPRINTS | Đạt · Đạt có điều kiện · Không đạt · bỏ. Khi còn mở, để trống cột Đóng. |
| Việc trong PROGRESS | Chưa chạy · Đang làm · Đạt · Không đạt · Không áp dụng (kèm lý do) · bỏ. |
| Từng phép kiểm trong REPORT | Đạt · Không đạt · Chưa chạy · Không áp dụng. Bằng chứng ghi lệnh và kết quả thực tế, hoặc vị trí trong tệp. |

Chưa chạy và Không áp dụng không được tính là Đạt. Khi bỏ một mục, giữ mã và ghi trạng thái bỏ. Xem khuôn [REQUESTS](../templates/registry/REQUESTS.md), [SPRINTS](../templates/registry/SPRINTS.md), [PROGRESS](../templates/sprint/PROGRESS.md) và [REPORT](../templates/sprint/REPORT.md).

| Mức phát hiện | Cách xử lý |
|---|---|
| Chặn | Sửa trong vòng hiện tại trước khi kết luận Đạt. |
| Phải sửa | Sửa trước Cổng 2. Mở vòng mới nếu đã qua lượt kiểm định. |
| Nên sửa | Có thể hoãn thành việc để lại có người phụ trách. |
| Ghi chú | Ghi quan sát hoặc góp ý để người làm cân nhắc. |

Cổng 2 Đạt khi hết Chặn và Phải sửa, mọi tiêu chí thành công có kết quả kiểm Đạt. Đạt có điều kiện ghi rõ điều kiện và việc để lại. Nếu còn Chặn hoặc thiếu kết quả Đạt cho tiêu chí bắt buộc, kết luận Không đạt. Xem [thang chữ](../method/severity.md).

<a name="roles"></a>

## 6. Vai và tier

| Vai | Bậc | Trách nhiệm chính |
|---|---|---|
| Researcher | Tier 1 | Tìm và trích nguồn cho hồ sơ nghiên cứu, để người phân tích kết luận. |
| Implementer | Tier 2 | Thi công mã, test hoặc tài liệu theo việc được giao. |
| QA | Tier 2 | Chạy test, đo độ phủ, kiểm trình duyệt và ghi kết quả từng phép kiểm. |
| Analyst | Tier 3 | Tiếp nhận, viết SPEC, điều phối, ghi phán quyết, REPORT và bài học. |
| Architect | Tier 3 | Viết PLAN và ghi quyết định kiến trúc. |
| Tech Reviewer | Tier 3 | Rà mã, test, bảo mật và dữ liệu, thêm chuyên đề khi rủi ro cao. |
| Business Reviewer | Tier 4 | Kiểm từ câu chuyện người dùng đến yêu cầu và tiêu chí thành công. |
| Advisor | Tier 4 | Phản biện SPEC và PLAN trước Cổng 1. Việc soạn hồ sơ và ký cổng thuộc các vai tương ứng. |
| Gate Delegate | Tier 4 | Mặc định ký hai cổng trong lời cấp. Phiên mới, khác người làm và Advisor, tier bằng hoặc cao hơn người làm. |
| Người dùng | Tier 5 | Bậc dành riêng cho người. Ký hoặc quyết định theo chế độ và rào. |

Người làm không tự chấm. Giao việc theo vai và tier, ghi vai, tier, model và mức nỗ lực thực tế vào PROGRESS. Cạn hạn mức thì dừng phần việc của tier đó và báo. Xem [vai và tier](../method/agile.md#12-vai-và-tier), [thẻ vai](../roles/README.md) và [bảng tier](../tiers/README.md).

<a name="gates"></a>

<a id="gates"></a>

## 7. Cổng và người ký

| Điểm quyết định | Manual | Auto | Autopilot giữ Cổng 2 (lộ trình) | Autopilot toàn phần (lộ trình) |
|---|---|---|---|---|
| Giao việc, lời cấp gộp và đẩy | Người dùng | Người dùng | Người dùng | Người dùng |
| Duyệt 5 ý trước khi sửa luật | Người dùng | Người dùng | Người dùng | Người dùng |
| Cổng 1 | Người dùng | Gate Delegate, về người khi thuộc ngoại lệ bên dưới | Tier 4 trong lời cấp | Tier 4 trong lời cấp |
| Điểm dừng được uỷ quyền | Người dùng | Gate Delegate xử lý phần được uỷ quyền. PLAN hỏng thì dừng sprint. | Tier 4 có thể trình kế hoạch mới trong lời cấp. | Tier 4 có thể trình kế hoạch mới trong lời cấp. |
| Cổng 2 Đạt | Người dùng | Gate Delegate, về người khi thuộc ngoại lệ bên dưới | Người dùng | Tier 4 trong lời cấp |
| Cổng 2 Đạt có điều kiện | Người dùng | Dừng để xử lý điều kiện. Có một vòng sửa và ký lại, việc cần người vào báo cuối. | Người dùng | Tier 4 có thể cho gộp theo lời cấp nếu mọi điều kiện đã vào REQUESTS và không mục nào luôn chặn. |
| Bảy mục luôn chặn | Hoãn bước bị chặn, ghi báo cuối | Hoãn bước bị chặn, ghi báo cuối | Hoãn bước bị chặn, ghi báo cuối | Hoãn bước bị chặn, ghi báo cuối |

**Chuyển cổng về người.** Khi PLAN khai tệp sàn cứng hoặc tệp rào, máy kiểm dùng luật `gate-route-floor` để đưa cổng về người.
Ví dụ có [AGENTS.md](../AGENTS.md), [quy trình](../method/process.md), [cỡ việc](../method/sizing.md), [luật agile](../method/agile.md), các tệp rào của skill [tiếp nhận](../skills/intake/references/agile.md), [thực thi](../skills/running-sprint/references/agile.md), [đóng sprint](../skills/closing-sprint/references/agile.md) và [cấu hình hook](../hooks/hooks.json).

Cổng cũng về người khi người dùng tự ký, hoặc sprint có nhãn `secret` hay `auth`. Sửa luật cần trình và được duyệt 5 ý trước khi sửa. Autopilot (lộ trình) dự kiến cho Tier 4 ký phần được giao đối với tệp luật trong `delegation.files` đã được người dùng duyệt 5 ý, vẫn giữ rào `secret` và `auth`.

Push, yêu cầu gộp, gộp vào `main`, tag và phát hành cần lời cấp trong PLAN và Cổng 2 Đạt theo luật hiện hành. Xem [lời cấp và kênh](../method/agile.md#4-lời-cấp-và-kênh), [luật Git](../method/git-conventions.md) và ngoại lệ cỡ rất nhỏ ở mục 10.

<a name="stop-conditions"></a>

## 8. Bốn điều kiện dừng

| Điều kiện | Ví dụ |
|---|---|
| (a) Hành động không đảo ngược hoặc phá huỷ | Xoá dữ liệu hoặc viết lại lịch sử Git. |
| (b) Chạm bảo mật hoặc secret | Mở tệp chứa khoá hoặc đổi quyền xác thực. |
| (c) Tác động ngoài phạm vi hoặc cây làm việc đã giao | Triển khai dịch vụ, gửi tin hoặc sửa tệp ngoài nhiệm vụ. |
| (d) PLAN hỏng | Giả định sai làm đổi tiêu chí thành công hoặc đi tiếp chỉ còn cách đoán. |

Ghi vướng mắc vào PROGRESS, dừng đúng bước và tiếp tục phần độc lập nếu có. Các mục (a) và (b) về người, Gate Delegate chỉ hoãn, bỏ hoặc đổi cách làm. Với (c), Gate Delegate xử lý trong quyền được cấp hoặc đưa vào báo cuối. Với (d), dừng cả sprint.

Ngoài các điều kiện này, hai cổng, mốc sau vòng kiểm định thứ ba và tình huống cạn hạn mức tier là những điểm xử lý riêng. Xem [bốn điều kiện dừng](../method/process.md#5-bốn-điều-kiện-dừng-giữa-chừng).

<a name="always-blocked"></a>

## 9. Bảy mục luôn chặn

Luật agile mục 5 có bảy **khoá chặn** dùng để nhận diện việc phải dừng và đưa vào báo cuối.

| Khoá và tên ngắn | Việc |
|---|---|
| `secret` · Dữ liệu bí mật | Đọc, ghi hoặc in secret. |
| `auth` · Xác thực và quyền | Đổi xác thực hoặc quyền. |
| `rules_unlisted` · Luật chưa khai | Sửa tệp luật chưa nêu trong `delegation.files` và chưa được duyệt 5 ý. |
| `user_soul` · Hồ sơ người dùng | Ghi USER hoặc SOUL. |
| `license` · Giấy phép | Đổi giấy phép. |
| `network_fetch` · Tải dữ liệu thật | Tải dữ liệu thật từ mạng khi chưa được phép cho từng URL. |
| `irreversible_delete` · Xoá không đảo ngược | Xoá dữ liệu theo cách không hoàn tác được. |

Gate Delegate chỉ có thể hoãn, bỏ hoặc đổi cách làm. Ghi mục bị chặn vào “Việc cần người” của báo cuối, tiếp tục phần độc lập. Xem [những thứ luôn chặn](../method/agile.md#5-những-thứ-luôn-chặn).

<a name="sizes"></a>

## 10. Cỡ việc

| Cỡ | Khi dùng | Hồ sơ, kiểm định và cổng |
|---|---|---|
| Làm thẳng | Một đến hai thao tác đã rõ kết quả, hoặc người dùng nói rõ không cần sprint. | Không mở hồ sơ sprint. Tự kiểm bằng bằng chứng mới chạy. Mọi rào và điều cấm vẫn áp dụng. |
| Rất nhỏ | Đổi chữ hoặc một chỗ, không đổi hành vi hay quyền. | `TASK.md` với Kế hoạch và Kết quả. Cổng 1 đạt theo lời giao, Cổng 2 gộp vào báo cuối. Nếu duyệt thay, Tech Reviewer ký, không có Gate Delegate riêng. Tự kiểm ghi chưa độc lập, kết luận tối đa Đạt có điều kiện. |
| Nhỏ | Một yêu cầu, sửa cục bộ luồng đã có, không đổi hợp đồng. Tối đa bốn việc cấp một và ước tính tối đa tám phiên agent. | `SPRINT.md` gộp SPEC, PLAN, PROGRESS, REPORT. Một reviewer độc lập kiểm cả nghiệp vụ lẫn kỹ thuật. Có hai cổng thật. |
| Vừa | Hành vi hoặc luồng mới, hay nhiều hơn một yêu cầu chức năng. | Bốn tệp đầy đủ. Tech Reviewer hoặc Advisor rà PLAN trước Cổng 1, hai vai kiểm định ở Bước 4. |
| Lớn | Nhiều phần, đổi hợp đồng, giao diện hoặc cấu trúc dữ liệu, hay rủi ro cao. | Bốn tệp, mục đổi hợp đồng, bản ghi quyết định kiến trúc (ADR) và kế hoạch hoàn tác. Có kiểm định chuyên đề, diễn tập chuyển đổi dữ liệu khi áp dụng và kiểm hoàn tác ở Cổng 2. |
| Chương trình | Nhiều mục tiêu hoặc nhiều lát, mỗi sprint một mục tiêu. | `ROADMAP.md` xếp thứ tự các lát, từng sprint giữ hồ sơ và cổng theo cỡ của nó. |

Rủi ro chỉ nâng cỡ. Nếu phân vân giữa hai cỡ, chọn cỡ cao hơn. Người dùng là người quyết hạ cỡ ở Cổng 1. Xem [quy tắc định cỡ](../method/sizing.md).

<a name="documents"></a>

<a id="documents"></a>

## 11. Danh mục tài liệu

Tên tệp dưới đây dùng cho hồ sơ sprint. Cột Bước ghi số của quy trình hiện hành, trừ các hàng có nhãn (lộ trình).

| Tệp | Bước | Ai viết | Nội dung | Hiệu lực | Cỡ cần |
|---|---|---|---|---|---|
| `RESEARCH.md` (lộ trình) | 2 (lộ trình) | Researcher và Analyst | Nguồn, nhận định có trạng thái, kết quả thảo luận. Một tệp ở thư mục plan. | (lộ trình) | Vừa trở lên. Nhỏ hoặc rất nhỏ ghi mục nghiên cứu trong tệp gộp (lộ trình). |
| [SPEC.md](../templates/sprint/SPEC.md) | 2 | Analyst | Mục tiêu, câu chuyện, yêu cầu, tiêu chí thành công đo được, ngoài phạm vi và câu hỏi. | Đang có | Vừa trở lên, nhỏ dùng phần gộp. |
| [PLAN.md](../templates/sprint/PLAN.md) | 2 | Architect | Việc, tệp, lệnh kiểm, truy vết, rủi ro, quyết định cần người và lời cấp. | Đang có | Vừa trở lên, nhỏ dùng phần gộp. |
| [PROGRESS.md](../templates/sprint/PROGRESS.md) | 3–4 | Điều phối sprint | Trạng thái từng việc, bằng chứng, nhật ký, vướng mắc và vòng sửa. | Đang có | Vừa trở lên, nhỏ dùng phần gộp. |
| [REPORT.md](../templates/sprint/REPORT.md) | 5–6 | Analyst với reviewer | Kết quả kiểm, phát hiện, điều kiện, cách dùng, hoàn tác và bài học. | Đang có | Vừa trở lên, nhỏ dùng phần gộp. |
| [HANDOFF.md](../templates/sprint/HANDOFF.md) | Khi cần | Người bàn giao | Trạng thái, cách tiếp tục hoặc hoàn tác, việc còn mở khi chuyển phiên. | Đang có | Khi cần chuyển phiên. |
| `SUMMARY.html` (lộ trình) | Sau gộp và đẩy (lộ trình) | Điều phối Tier 3 | Tổng kết đọc ngoại tuyến, cách dùng, thay đổi, bảng trạng thái, việc còn mở, bài học và nguồn. | (lộ trình) | Vừa trở lên. |
| [SPRINT.md](../templates/sprint/SPRINT.md) | Theo các bước | Điều phối | Bốn phần gộp. | Đang có | Nhỏ. |
| [TASK.md](../templates/sprint/TASK.md) | Theo các bước | Người làm hoặc điều phối | Kế hoạch và Kết quả. | Đang có | Rất nhỏ. |
| `evidence/gate-1-verdict.md` và `evidence/gate-2-verdict.md` | 2 và 5 | Người ký cổng | Phiếu kết luận cổng, căn cứ, lời cấp và lựa chọn. | Đang có khi duyệt thay | Nhỏ trở lên với cổng duyệt thay. |

Khi dùng `SUMMARY.html` (lộ trình), đặt tệp cạnh hồ sơ sprint. Tóm tắt tính năng và cách dùng, ghi việc còn mở, dẫn tệp gốc và chỉ dùng số liệu đã ghi trong REPORT.

Sổ gốc cấp mã **request** (RQ), **sprint** (SPR) và xếp các lát trong lộ trình chương trình.

| Sổ | Nội dung |
|---|---|
| [REQUESTS.md](../templates/registry/REQUESTS.md) | Yêu cầu, trạng thái, tính năng và sprint liên quan. Điều kiện hoặc việc để lại trong REPORT được ghi thành yêu cầu mới. |
| [SPRINTS.md](../templates/registry/SPRINTS.md) | Mục tiêu, ngày mở và đóng, kết luận, đường tới thư mục sprint. |
| [ROADMAP.md](../templates/registry/ROADMAP.md) | Thứ tự các lát, phụ thuộc và tiến độ của chương trình. |

Xem [khuôn tài liệu](../templates/README.md) và [ghi sổ tại cổng](../method/process.md#11-ghi-sổ-tại-cổng).

### Ánh xạ tên tài liệu OpcOS (lộ trình)

| Tên ở OpcOS | Bộ tên chung dự kiến (lộ trình) |
|---|---|
| PLAN | `PLAN.md` cùng `SPEC.md` khi cần tách đặc tả (lộ trình). |
| CHANGESET | `PROGRESS.md` và bản chênh lệch tệp (lộ trình). |
| VERIFICATION | `REPORT.md`, gồm kết quả từng phép kiểm (lộ trình). |
| HANDOFF | `HANDOFF.md` khi cần chuyển phiên (lộ trình). |
| Nghiên cứu và tổng kết | Bổ sung `RESEARCH.md` và `SUMMARY.html` (lộ trình). |

Ánh xạ tên OpcOS (lộ trình) giữ nguyên hồ sơ lịch sử. Phần mở rộng agile gồm hai cổng, mã định danh, sổ và vai Gate Delegate.

<a name="skills"></a>

<a id="skills"></a>

## 12. Cấu trúc skill

### Hiện hành theo nhóm

| Nhóm | Skill tiêu biểu |
|---|---|
| Quy trình | `agile`, `intake`, `shaping-spec`, `writing-plan`, `running-sprint`, `closing-sprint`. |
| Kỹ thuật | `tdd`, `debugging`, `worktrees`, Python, backend, frontend, Rust và vận hành. |
| Kiểm định | `verify-before-done`, `code-review`, `plan-review`, `security-review` và `web-qa`. |
| Giao tiếp và tối ưu | `response-style`, `explain`, `progress-report`, `id-convention` và `token-economy`. |
| Meta | `writing-skills` và `eval-harness`. |

Xem [danh mục skill đang có](../skills/README.md).

### Một skill gốc và 12 nhánh (lộ trình)

Bộ 13 skill (lộ trình) được gom sau bản 0.21.0.

| Skill dự kiến (lộ trình) | Loại | Nội dung gom | Khi dùng |
|---|---|---|---|
| `agile` (lộ trình) | Gốc | Công tắc, chế độ, bản đồ bước, định tuyến, mã, cỡ, rào, vai, báo tiến độ, goal và mẫu Orbit. | Khi agile bật hoặc người dùng gọi lệnh. |
| `sprint-plan` (lộ trình) | Quy trình | Tiếp nhận, nghiên cứu, đối soát mở rộng, SPEC, PLAN, rà kế hoạch, ADR và Cổng 1. | Bước 1–3. |
| `sprint-run` (lộ trình) | Quy trình | Thực thi, cách ly `isolation` (lộ trình), vòng kiểm định và theo dõi phiên. | Bước 4–5. |
| `sprint-close` (lộ trình) | Quy trình | Tiền kiểm, Cổng 2, đồng bộ tài liệu, ghi chú phát hành, bài học và chọn cách xử lý nhánh. | Bước 6–7. |
| `quality` (lộ trình) | Kỹ thuật | Viết test trước, gỡ lỗi, phân loại lỗi, xác minh và review mã. | Khi việc khớp. |
| `communication` (lộ trình) | Giao tiếp | Văn phong, diễn giải và tiết kiệm ngữ cảnh. | Khi việc khớp. |
| `backend` (lộ trình) | Kỹ thuật | Python, FastAPI, PostgreSQL, chuyển đổi dữ liệu, thiết kế API và xử lý lỗi. | Khi việc khớp. |
| `frontend` (lộ trình) | Kỹ thuật | Frontend, React, kiểm đầu cuối và kiểm web. | Khi việc khớp. |
| `rust` (lộ trình) | Kỹ thuật | Rust, chuyển mã và Tauri. | Khi việc khớp. |
| `security` (lộ trình) | Kỹ thuật | Rà bảo mật, kiểm toán và rào hook. | Khi việc khớp. |
| `devops` (lộ trình) | Kỹ thuật | Triển khai, vận hành Google Cloud, ứng phó sự cố và GitHub. | Khi việc khớp. |
| `ai-eval` (lộ trình) | Kỹ thuật | Bộ kiểm mô hình và tra tài liệu theo mục lục. | Khi việc khớp. |
| `writing-skills` (lộ trình) | Meta | Giữ skill viết skill, thêm quy ước gốc, nhánh và tệp tham chiếu. | Khi việc khớp. |

Bố cục skill (lộ trình) dùng các thư mục phẳng dưới `skills/`. Mỗi `SKILL.md` tối đa 150 dòng, nêu khi nào đọc mỗi tệp trong `references/`. Các ca thử áp lực gom theo nhánh. Luật chung vẫn có nguồn ở `method/`.

Đợt gom skill (lộ trình) giữ nguyên các lệnh gõ tay ở mục 4. Bảng chuyển tên và con trỏ chuyển tiếp sẽ giúp tìm nhánh khi gặp tên skill cũ.

<a name="sources"></a>

## 13. Nguồn luật và đọc tiếp

- [Luật lõi](../AGENTS.md), [quy trình](../method/process.md), [công tắc và quyền](../method/agile.md), [cỡ việc](../method/sizing.md), [thang chữ](../method/severity.md) và [bằng chứng](../method/evidence.md).
- [Hướng dẫn sprint đầu tiên](GUIDE.vi.md), [tổng quan plugin](OVERVIEW.vi.md) và [bảng thuật ngữ](GLOSSARY.md).
- [Trang sơ đồ quy trình](process/index.html), được bổ sung cùng bộ tài liệu.
- Nguồn cho các mục có nhãn (lộ trình) là bản phân tích lộ trình đã duyệt 07/12/2026.

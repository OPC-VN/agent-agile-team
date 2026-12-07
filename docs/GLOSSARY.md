---
title: Glossary — documents, sizes, concepts, codes, scales
type: reference
status: active
updated: 2026-12-07
---

# Bảng thuật ngữ

Bảng tra. Khi lệch với file ở cột Nguồn luật thì file luật thắng và bảng này phải sửa theo.

## 1. Sổ gốc và hồ sơ chương trình

| Tên | Ý nghĩa và khi dùng | Nguồn luật |
|---|---|---|
| `REQUESTS.md` | Sổ yêu cầu theo thời gian, gồm cả vấn đề mới phát hiện ngoài phạm vi sprint | [Mẫu, mục 1 và 6](../templates/README.md) |
| `SPRINTS.md` | Sổ sprint theo thời gian, trỏ tới hồ sơ từng sprint | [Mẫu, mục 1 và 6](../templates/README.md) |
| `SPECS.md` | Mục lục tính năng, trỏ tới spec sống theo mã `FS-` | [Mẫu, mục 1 và 6](../templates/README.md) |
| Spec sống (`<slug>.md`) | Đặc tả hiện hành của một tính năng, nằm trong `paths.feature_specs_dir` | [Mẫu spec sống](../templates/registry/feature-spec.md) |
| `ROADMAP.md` | Bản đồ khi một mục tiêu cần từ hai sprint. Mỗi lát có một hồ sơ riêng. Khi trạng thái lệch, sổ gốc thắng | [Cỡ việc, mục 3](../method/sizing.md) |
| `LEDGER.md` | Sổ tập trung nhiều dự án, bật bằng `ledger.project` và lưu ở kho sổ của máy | [Quy trình, mục 11](../method/process.md) |

## 2. Tài liệu sprint theo cỡ

| Tên | Công dụng | Cỡ dùng và điểm vào cho phiên sau | Nguồn luật |
|---|---|---|---|
| Lời trả lời | Ghi việc đã làm, kết quả kiểm mới chạy và cách hoàn tác nếu có | Làm thẳng. Đọc lời trả lời | [Cỡ việc, mục 1](../method/sizing.md) |
| `TASK.md` | Kế hoạch gồm mục tiêu, tiêu chí và việc. Kết quả gồm nhật ký ngắn và phép kiểm cho từng tiêu chí | Rất nhỏ. Đọc cả hai phần. Cổng 1 theo lời giao, Cổng 2 gộp vào lời báo cuối | [Cỡ việc, mục 1](../method/sizing.md) |
| `SPRINT.md` | Gộp bốn phần SPEC, PLAN, PROGRESS, REPORT | Nhỏ. Mở ba dòng Tiếp nối ở phần PROGRESS nếu có | [Mẫu, mục 4](../templates/README.md) |
| `SPEC.md` | Xác định vấn đề, yêu cầu và tiêu chí thành công | Vừa, lớn. Đọc khi cần xác nhận phạm vi và yêu cầu | [Mẫu, mục 4](../templates/README.md) |
| `PLAN.md` | Thiết kế, thứ tự việc, rủi ro, quyết định và cách kiểm | Vừa, lớn. Đọc phần thực thi tương ứng với việc kế | [Mẫu, mục 4](../templates/README.md) |
| `PROGRESS.md` | Nhật ký thực thi, bằng chứng, phán quyết và vướng mắc | Vừa, lớn. Mở khối Tiếp nối nếu có | [Mẫu, mục 4](../templates/README.md) |
| `REPORT.md` | Kết quả kiểm, phát hiện, cách dùng, hoàn tác và bàn giao | Vừa, lớn. Mở kết luận và mục bàn giao sau khi sprint đóng | [Quy trình, mục 7](../method/process.md) |
| ADR | Bản ghi quyết định kiến trúc, lựa chọn, lý do và giải pháp được chọn | Lớn khi có quyết định kiến trúc. Mở từ mục tương ứng trong PLAN | [Cỡ việc, mục 1](../method/sizing.md), [Kỹ năng ADR](../skills/adr/SKILL.md) |

Việc nhỏ cần thỏa cả ngưỡng một yêu cầu chức năng, một luồng hiện có, giữ hợp đồng, giao diện và lược đồ, tối đa bốn việc cấp một và ước tính tối đa tám phiên agent. Cỡ rất nhỏ dùng `TASK.md` cho hồ sơ mới. Mẫu `SPRINT.md` cỡ `tiny` của hồ sơ cũ vẫn hợp lệ. [Cỡ việc, mục 1 và 3.1](../method/sizing.md)

## 3. File kèm và tên chuẩn

Làm thẳng và rất nhỏ dùng một câu mỗi dấu hiệu. Cỡ nhỏ ghi 1–3 dòng. Cỡ vừa dùng một mục trong SPEC hoặc PLAN, quá 30 dòng thì chuyển vào `evidence/`. Cỡ lớn dùng file bằng chứng và bản ghi quyết định kiến trúc (ADR). Bảng dưới ghi vị trí và tên khi phần kèm được lưu thành file. [Phần kèm, mục 2](../method/doc-addons.md)

| Tên chuẩn | Khoá và khi dùng | Vị trí | Tên cũ | Nguồn luật |
|---|---|---|---|---|
| `BRIEF.md` | Người giao điền bốn ô trước khi giao việc | Mẫu ở `templates/sprint/` | — | [Mẫu, mục 1](../templates/README.md) |
| `HANDOFF.md` | Agent bàn giao sang phiên hoặc hãng khác, gồm phần Giao và Trả | Gốc thư mục sprint | — | [Mẫu, mục 1](../templates/README.md), [Phần kèm, mục 1](../method/doc-addons.md) |
| `ANALYSIS.md` | `analysis` · dùng hoặc nâng nguồn ngoài, hoặc phân tích phương án dài hơn một đoạn | `evidence/` | `analysis.md` | [Mẫu, mục 1](../templates/README.md) |
| `CLAIMS.md` | `claims` · lưu bằng chứng cho khẳng định của PLAN từ cỡ vừa, gồm phép đo khi có | `evidence/` | `claims.md` | [Mẫu, mục 1](../templates/README.md), [Phần kèm, mục 1](../method/doc-addons.md) |
| `RESEARCH.md` | `research` · một tệp nghiên cứu của sprint từ cỡ vừa (Bước 1b): nguồn, nhận định có trạng thái, thảo luận, chuyển sang SPEC; `RESEARCH-<chủ-đề>.md` trong `evidence/` là tên hồ sơ cũ, vẫn đọc được | Gốc thư mục sprint (hồ sơ cũ: `evidence/`) | `RESEARCH-<chủ-đề>.md`, `research.md`, `research-<chủ-đề>.md` | [Quy trình, mục 2b](../method/process.md), [Mẫu, mục 1](../templates/README.md), [Phần kèm, mục 2](../method/doc-addons.md) |
| `PLAN-REVIEW-<vai>.md` | `plan_review` · lưu kết quả soát PLAN của vai kiểm định, thực hiện từ cỡ vừa | `evidence/` | `<vai>-plan-review.md`, `plan-review.md`, `plan-review-<vai>.md` | [Mẫu, mục 1](../templates/README.md), [Quy trình, mục 3](../method/process.md) |
| `GATE-<N>-VERDICT.md` | `gate_verdict` · ghi biên bản kết luận của một cổng khi lưu riêng | `evidence/` | `gate-<N>-verdict.md` | [Mẫu, mục 1](../templates/README.md), [Agile, mục 8](../method/agile.md) |
| `REPORT-TK<n>.md` | `task_report` · báo cáo một việc làm nguồn cho PROGRESS và REPORT | `evidence/` | `tk<n>-report.md`, `TK<n>-REPORT.md` | [Mẫu, mục 1](../templates/README.md) |
| `ROADMAP.md` | Tổng hợp trạng thái và điểm vào của chương trình | Gốc thư mục hồ sơ chương trình | — | [Mẫu, mục 1](../templates/README.md) |

## 4. Ánh xạ với luật nền

| Tên | Cách tra | Nguồn luật |
|---|---|---|
| PLAN · CHANGESET | `PLAN.md` ghi kế hoạch. Bản thay đổi là diff và commit, REPORT tóm tắt phần đã đổi | [Mẫu, mục 1](../templates/README.md) |
| VERIFICATION · HANDOFF | Trong agile, PROGRESS và REPORT giữ bằng chứng, REPORT giữ cách dùng và cách hoàn tác, phần Trả của `HANDOFF.md` dùng khi bàn giao ra ngoài phiên. Ngoài agile có thể dùng `VERIFICATION.md` và `HANDOFF.md` | [Mẫu, mục 1](../templates/README.md) |
| `SUMMARY.md` · `NOTES.md` · `BRIEF-<x>.md` | Quy ước loại các tên này khỏi bộ hồ sơ. Dùng mục tương ứng của hồ sơ hoặc mẫu `BRIEF.md` dành cho lời giao | [Mẫu, mục 1](../templates/README.md) |
| `REVIEW.md` · `evidence/PLAN-REVIEW-<vai>.md` | `REVIEW.md` ghi review cấp kho. File trong `evidence/` ghi review PLAN riêng của sprint | [Review kho](../REVIEW.md), [Mẫu, mục 1](../templates/README.md) |

## 5. Khái niệm quy trình và cổng

| Tên | Khoá hoặc tên tiếng Anh | Nghĩa | Nguồn luật |
|---|---|---|---|
| Làm thẳng | Direct action | Việc có 1–2 thao tác rõ hoặc người dùng cho bỏ sprint. Lời trả lời giữ bằng chứng mới chạy | [Cỡ việc, mục 1](../method/sizing.md) |
| Cỡ việc | `size` | Mức quyết độ dày tài liệu, cổng và độ sâu kiểm định | [Cỡ việc, mục 1](../method/sizing.md) |
| Sprint | Sprint | Một mục tiêu đã định hình, một thư mục hồ sơ | [Cỡ việc, mục 3](../method/sizing.md) |
| Chương trình | Program | Một mục tiêu cần từ hai sprint, điều phối qua ROADMAP | [Cỡ việc, mục 3](../method/sizing.md) |
| Lát | Slice | Một sprint con, có mục tiêu, cỡ và hồ sơ riêng | [Cỡ việc, mục 3](../method/sizing.md) |
| Tiếp nhận | Intake | Một lượt trao đổi gom mục tiêu, câu hỏi, bậc và đề xuất có mở sprint | [Quy trình, mục 2](../method/process.md) |
| Cổng 1 | `gate_1` | Duyệt kế hoạch trước khi thực thi, với hình thức theo cỡ | [Quy trình, mục 3 và 9](../method/process.md) |
| Cổng 2 | `gate_2` | Nghiệm thu sau REPORT và trước các bước ghi thật đã được cấp | [Quy trình, mục 7 và 9](../method/process.md) |
| Duyệt hộ | Recommendation | Vai kiểm định Tier 3–4 đưa ý kiến. Trạng thái cổng chỉ đổi khi có người ký hợp lệ | [Agile, mục 1](../method/agile.md) |
| Duyệt thay | `delegation` | Ký cổng theo lời cấp còn hiệu lực, đúng phạm vi. Việc rất nhỏ dùng Tech Reviewer, các cỡ khác dùng Gate Delegate | [Agile, mục 3](../method/agile.md), [Cỡ việc, mục 1](../method/sizing.md) |
| Phiên điều phối | Orchestrator session | Nhận việc từ người dùng, giao phiên con, giữ sổ phiên và tổng hợp báo cáo | [Agile, mục 6](../method/agile.md) |
| Phiên con | Child session | Phiên phụ hoặc subagent nhận một việc theo vai và được ghi vào sổ phiên | [Agile, mục 6](../method/agile.md) |
| Hàng chờ người | `chờ người` | Các vướng mắc trong PROGRESS cần người dùng quyết, được gom lại trong báo cuối | [Agile, mục 1 và 7](../method/agile.md) |
| Trạng thái agile | `agile` · `mode` · `always` | Công tắc và chế độ quyết quy trình có chạy trong phiên hay không | [Agile, mục 2 và 5.2](../method/agile.md) |
| Tiếp nối | Continuation | Chỗ bắt đầu đọc, trạng thái hiện tại, việc kế và điều cần tránh lặp | [Mẫu, mục 4](../templates/README.md) |
| Kế thừa | Inheritance | Quyết định, liên kết hoặc dữ kiện còn hiệu lực từ sprint trước, ghi ở Bối cảnh của SPEC | [Mẫu, mục 4](../templates/README.md) |
| Nguồn sự thật | Source of truth | SPEC quyết phạm vi, PLAN quyết cách làm, PROGRESS ghi tình trạng, REPORT ghi kết quả đóng và Git ghi thay đổi đã đẩy hoặc gộp | [Mẫu PROGRESS](../templates/sprint/PROGRESS.md) |
| Môi trường thực thi | Execution environment | Thư mục ghi được, giới hạn và bước cần ra ngoài vùng cho phép của người thực thi | [Mẫu, mục 4](../templates/README.md), [Phần kèm, mục 1](../method/doc-addons.md) |
| Sau Cổng 2 | After Gate 2 | Mục PLAN ghi bước ghi thật, bên đang dùng và điểm lùi khi áp dụng | [Mẫu, mục 4](../templates/README.md), [Phần kèm, mục 1](../method/doc-addons.md) |
| Dấu hiệu · phần kèm | Signal · add-on | Điều quan sát được và phần hồ sơ mà điều đó đòi hỏi | [Phần kèm, mục 1–3](../method/doc-addons.md) |
| Vùng rủi ro | `risk_tags` | Nhãn của phần việc nhạy cảm, buộc `risk: high` và cỡ lớn | [Cỡ việc, mục 2](../method/sizing.md) |

## 6. Sáu dấu hiệu và phần kèm

| Tên máy đọc | Thấy gì | Phần kèm bắt buộc | Nguồn luật |
|---|---|---|---|
| `external-source` | Dùng hoặc nâng thứ ngoài dự án | `ANALYSIS.md` và kết quả quét an toàn | [Phần kèm, mục 1](../method/doc-addons.md) |
| `measured-metric` | Tiêu chí thành công có số đo trên máy | Môi trường đo, bằng chứng chạy đúng mã và đối chứng khi cần (`evidence/CLAIMS.md`) | [Phần kèm, mục 1](../method/doc-addons.md) |
| `other-executor` | Phiên hoặc agent hãng khác thực thi | Ô Môi trường thực thi trong PLAN và `HANDOFF.md` | [Phần kèm, mục 1](../method/doc-addons.md) |
| `live-consumer` | Tiến trình, lịch hoặc phiên đang nạp trực tiếp thứ sắp sửa | Danh sách bên đang dùng và mục Sau Cổng 2 có điểm lùi | [Phần kèm, mục 1](../method/doc-addons.md) |
| `dirty-tree` | Thay đổi chưa commit trùng file sắp sửa | Một câu hỏi chốt (`CQ`) về cách xử lý | [Phần kèm, mục 1 và 3](../method/doc-addons.md) |
| `delegated-research` | Dùng số liệu hoặc kết luận từ agent tra cứu khác | Ghi nguồn và thêm dòng đính chính khi số sai | [Phần kèm, mục 1](../method/doc-addons.md) |

## 7. Vai, tier và agent

| Tier mặc định | Vai | Nguồn luật |
|---|---|---|
| Tier 1 | Thực thi · Researcher tìm và trích nguồn | [Tier, mục 1](../tiers/README.md) |
| Tier 2 | Thực thi · Implementer làm theo PLAN, QA kiểm theo kịch bản | [Tier, mục 1](../tiers/README.md) |
| Tier 3 | Thực thi · Analyst điều phối, Architect thiết kế. Kiểm định · Tech Reviewer soát kỹ thuật | [Tier, mục 1](../tiers/README.md) |
| Tier 4 | Kiểm định · Business Reviewer soát nghiệp vụ, Gate Delegate ký cổng khi được cấp quyền. Tư vấn · Advisor phản biện kế hoạch | [Tier, mục 1](../tiers/README.md) |
| Tier 5 | Dành riêng cho người | [Tier, mục 1](../tiers/README.md) |

Chín vai agent thuộc ba nhóm. Mười bốn agent công cụ dùng tier của vai được phục vụ. Ba agent còn lại đảm nhiệm vai sprint có tên. Bốn thẻ chuyên đề và `dual-review` phục vụ Tech Reviewer. Tra cách đọc nhãn cũ theo vai ở bảng quy đổi. [Thẻ vai](../roles/README.md), [Tier, mục 1](../tiers/README.md#1-quy-đổi-tier-theo-vai)

| Agent | Vai phục vụ hoặc đảm nhiệm | Tier mặc định | Nguồn luật |
|---|---|---|---|
| `advisor` | Advisor | Tier 4 | [Thẻ vai](../roles/advisor/advisor.md) |
| `build-fixer` | Implementer | Tier 2 | [Danh mục vai](../tiers/role-catalog.json) |
| `business-reviewer` | Business Reviewer | Tier 4 | [Thẻ vai](../roles/verifier/business-reviewer.md) |
| `code-explorer` | Analyst hoặc Architect | Tier 3 | [Danh mục agent](agents.md) |
| `code-reviewer` | Tech Reviewer | Tier 3 | [Danh mục vai](../tiers/role-catalog.json) |
| `comment-analyzer` | Tech Reviewer | Tier 3 | [Danh mục vai](../tiers/role-catalog.json) |
| `database-reviewer` | Tech Reviewer | Tier 3 | [Danh mục vai](../tiers/role-catalog.json) |
| `fastapi-reviewer` | Tech Reviewer | Tier 3 | [Danh mục vai](../tiers/role-catalog.json) |
| `gate-delegate` | Gate Delegate | Tier 4 | [Thẻ vai](../roles/verifier/gate-delegate.md) |
| `python-reviewer` | Tech Reviewer | Tier 3 | [Danh mục vai](../tiers/role-catalog.json) |
| `rag-pipeline-reviewer` | Tech Reviewer | Tier 3 | [Danh mục vai](../tiers/role-catalog.json) |
| `react-reviewer` | Tech Reviewer | Tier 3 | [Danh mục vai](../tiers/role-catalog.json) |
| `rust-reviewer` | Tech Reviewer | Tier 3 | [Danh mục vai](../tiers/role-catalog.json) |
| `security-reviewer` | Tech Reviewer | Tier 3 | [Danh mục vai](../tiers/role-catalog.json) |
| `silent-failure-hunter` | Tech Reviewer | Tier 3 | [Danh mục vai](../tiers/role-catalog.json) |
| `test-analyzer` | Tech Reviewer | Tier 3 | [Danh mục vai](../tiers/role-catalog.json) |
| `typescript-reviewer` | Tech Reviewer | Tier 3 | [Danh mục vai](../tiers/role-catalog.json) |

## 8. Mã định danh

Bảng mã hồ sơ gồm **câu chuyện người dùng, yêu cầu, tiêu chí, câu hỏi, việc, rủi ro, quyết định, vướng mắc, kết quả kiểm, phát hiện, bài học và việc để lại**. Các hàng cuối ghi mã sổ gốc, tham chiếu tài liệu và mã sản phẩm.

| Thuộc | Mã | Nghĩa | Nguồn luật |
|---|---|---|---|
| SPEC | `US` | Câu chuyện người dùng | [Chuẩn mã, mục 2](../skills/id-convention/SKILL.md) |
| SPEC | `FR` | Yêu cầu chức năng, ví dụ `FR3.2` cho kịch bản thứ hai của `FR3` | [Chuẩn mã, mục 2](../skills/id-convention/SKILL.md) |
| SPEC | `SC` | Tiêu chí thành công đo được | [Chuẩn mã, mục 2](../skills/id-convention/SKILL.md) |
| SPEC | `CQ` | Câu hỏi cần làm rõ ở Cổng 1 | [Chuẩn mã, mục 2](../skills/id-convention/SKILL.md) |
| PLAN | `TK` | Việc, ví dụ `TK2.3` là việc con thứ ba của `TK2` | [Chuẩn mã, mục 2](../skills/id-convention/SKILL.md) |
| PLAN | `RK` | Rủi ro | [Chuẩn mã, mục 2](../skills/id-convention/SKILL.md) |
| PLAN | `DN` | Quyết định cần người dùng | [Chuẩn mã, mục 2](../skills/id-convention/SKILL.md) |
| PROGRESS | `BR` | Vướng mắc buộc dừng theo bốn điều kiện hoặc do cạn hạn mức tier | [Chuẩn mã, mục 2](../skills/id-convention/SKILL.md) |
| REPORT | `VR` | Kết quả một phép kiểm | [Chuẩn mã, mục 2](../skills/id-convention/SKILL.md) |
| REPORT | `RF` | Phát hiện có mức của reviewer | [Chuẩn mã, mục 2](../skills/id-convention/SKILL.md) |
| REPORT | `LN` | Bài học | [Chuẩn mã, mục 2](../skills/id-convention/SKILL.md) |
| REPORT | `CO` | Việc để lại, gồm phát hiện Nên sửa đã hoãn | [Chuẩn mã, mục 2](../skills/id-convention/SKILL.md) |
| Sổ gốc | `RQ-` · `FS-` · `SPR-` | Yêu cầu, spec sống và sprint. Số tăng dần và giữ nguyên khi bỏ | [Chuẩn mã, mục 2 và 4](../skills/id-convention/SKILL.md) |
| Kiến trúc | `ADR-0004` | Số của bản ghi quyết định kiến trúc | [Kỹ năng ADR](../skills/adr/SKILL.md) |
| Nhắc chéo | `FS-007/FR3.2` · `SPR-12/TK4` | Ghi sổ hoặc tài liệu gốc trước mã mục. Mã hệ ngoài đi kèm tên và nguồn | [Chuẩn mã, mục 3](../skills/id-convention/SKILL.md) |
| Sản phẩm | `MOD-` · `FE-` · `UC-` · `SCR-` · `FR-` | Mô-đun, tính năng, ca sử dụng, màn hình, hợp đồng chức năng. `FR-47` là mã sản phẩm, `FR3` là mã trong SPEC | [Mở rộng tính năng, mục 3](../method/feature-expansion.md) |

Trong chat, luôn ghi mã kèm tên ngắn, ví dụ `TK4 (giao diện)`. Dùng `TK2.3` cho việc con và tiền tố đã duyệt cho mã hồ sơ. Ghi ưu tiên bằng chữ, giữ số mục đã bỏ và xem quy tắc riêng khi sắp thứ tự việc trước Cổng 1. [Chuẩn mã, mục 3–5](../skills/id-convention/SKILL.md)

## 9. Thang chữ

| Thang | Giá trị trong hồ sơ | Khoá máy đọc nếu có | Nguồn luật |
|---|---|---|---|
| Kết luận | Đạt · Đạt có điều kiện · Không đạt | `pass` · `conditional_pass` · `fail` | [Thang mức, mục 2](../method/severity.md), [Mẫu, mục 3](../templates/README.md) |
| Kết quả phép kiểm | Đạt · Không đạt · Chưa chạy · Không áp dụng (có lý do và người xác nhận) | Bảng `VR` dùng nhãn kết quả; chỉ Đạt là bằng chứng qua phép kiểm | [Bằng chứng, mục 2](../method/evidence.md) |
| Mức phát hiện | Chặn · Phải sửa · Nên sửa · Ghi chú | Mỗi `RF` ghi đúng một mức có bằng chứng | [Thang mức, mục 1](../method/severity.md) |
| Ưu tiên | Bắt buộc · Nên có · Có thì tốt · Không làm đợt này | Viết bằng chữ | [Chuẩn mã, mục 3](../skills/id-convention/SKILL.md) |
| Trạng thái sổ | mới · đang làm · xong · bỏ. Từng sổ có thêm trạng thái theo vòng đời | Xem khoá theo sổ và ánh xạ của khối Đang mở | [Mẫu, mục 3 và 6](../templates/README.md) |

## 10. Tra tên cũ

| Hạng mục | Xem ở đâu | Nguồn luật |
|---|---|---|
| Tên kỹ năng, agent và cách nâng cấp hồ sơ | Tra tên cũ khi đọc hồ sơ lịch sử | [Bảng chuyển đổi](MIGRATION.md) |
| Tên file kèm | Tra tên chuẩn và vị trí cho hồ sơ mới | [Mẫu, mục 1](../templates/README.md) |
| Nhãn tier cũ | Tra theo vai trước khi đọc bản ghi cũ | [Tier, mục 1](../tiers/README.md#1-quy-đổi-tier-theo-vai) |

## 11. Quy trình đích (lộ trình)

| Tên | Ý nghĩa | Nguồn luật |
|---|---|---|
| `RESEARCH.md` (lộ trình) | Một tệp tập hợp nguồn và nhận định, đặt trong thư mục plan của sprint cạnh SPEC và PLAN. | [PROCESS, mục 11](PROCESS.vi.md#documents) |
| `SUMMARY.html` (lộ trình) | Bản tổng kết đọc ngoại tuyến, sinh sau khi gộp và đẩy thành công theo lời cấp. | [PROCESS, mục 11](PROCESS.vi.md#documents) |
| Autopilot (lộ trình) | Hai mức uỷ quyền, một mức giữ Cổng 2 cho người và một mức giao cả hai cổng cho Tier 4. | [PROCESS, mục 7](PROCESS.vi.md#gates) |
| `isolation` (lộ trình) | Tuỳ chọn cách ly sprint bằng cây làm việc riêng, làn Git do môi trường chủ cung cấp (lộ trình) hoặc cây làm việc dùng chung. | [PROCESS, mục 2](PROCESS.vi.md#concepts) |
| Checklist SPEC (lộ trình) | Danh sách kiểm khi rà đặc tả trước Cổng 1. | [PROCESS, mục 3](PROCESS.vi.md#steps) |
| Đối soát / đối soát mở rộng (lộ trình) | Kiểm chứng cứ và truy vết hai chiều từ câu chuyện đến tiêu chí đo. Rà mở rộng so thêm luật, tệp sàn, hồ sơ đang mở, ca biên và hoàn tác. | [PROCESS, mục 3](PROCESS.vi.md#steps) |
| Khoá test bằng biên nhận (lộ trình) | Ghi lệnh, lỗi khi test đỏ, mã băm và người soát. Đối chiếu lại mã băm khi test xanh. | [PROCESS, mục 3](PROCESS.vi.md#steps) |
| Luật hội tụ (lộ trình) | Quay lại thực thi khi yêu cầu còn thiếu kết quả kiểm Đạt, tối đa ba vòng sửa mỗi lượt giao. | [PROCESS, mục 3](PROCESS.vi.md#steps) |
| Bộ skill gốc và nhánh (lộ trình) | Skill gốc agile định tuyến đến 12 nhánh theo quy trình hoặc chuyên môn. | [PROCESS, mục 12](PROCESS.vi.md#skills) |

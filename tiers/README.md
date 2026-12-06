# Tier

> **Kết luận:** giao việc theo vai và tier mặc định trong bảng dưới đây, từ Tier 1 đến Tier 5. Số lớn hơn yêu cầu
> năng lực cao hơn. Bảng ánh xạ tier sang model nằm ngoài repo và được tra lúc giao việc. Ghi model thực tế vào
> PROGRESS. Cạn hạn mức thì dừng phần việc đó, ghi `BR` và báo. Người dùng quyết khi có đề xuất gọi chéo hãng.

## 1. Quy đổi tier theo vai

Bảng theo vai dưới đây thắng khi quy đổi. `legacy_alias` trong [role-catalog.json](role-catalog.json)
chỉ dùng để đọc dữ liệu hồ sơ cũ. Cột nhãn cũ áp dụng cho hồ sơ thiếu `tier_scale`.

| Vai, thẻ hoặc agent | Tier mặc định | Nhãn cũ | Chọn model |
|---|---|---|---|
| Researcher | Tier 1 | `T3` | Nhanh, chi phí thấp |
| Implementer | Tier 2 | `T2` | Nhanh, chi phí thấp |
| QA | Tier 2 | `T3` | Nhanh, chi phí thấp |
| `build-fixer` | Tier 2 | `T2` | Nhanh, chi phí thấp |
| Analyst | Tier 3 | `T1` | Suy luận mạnh |
| Architect | Tier 3 | `T1` | Suy luận mạnh |
| Tech Reviewer | Tier 3 | `T1` | Suy luận mạnh |
| `dual-review` | Tier 3 | `T1` | Suy luận mạnh |
| `backend-specialist` | Tier 3 | `T1` | Suy luận mạnh |
| `data-specialist` | Tier 3 | `T1` | Suy luận mạnh |
| `frontend-specialist` | Tier 3 | `T1` | Suy luận mạnh |
| `security-specialist` | Tier 3 | `T1` | Suy luận mạnh |
| `code-explorer` | Tier 3 | `T1` | Suy luận mạnh |
| `code-reviewer` | Tier 3 | `T1` | Suy luận mạnh |
| `comment-analyzer` | Tier 3 | `T1` | Suy luận mạnh |
| `database-reviewer` | Tier 3 | `T1` | Suy luận mạnh |
| `fastapi-reviewer` | Tier 3 | `T1` | Suy luận mạnh |
| `python-reviewer` | Tier 3 | `T1` | Suy luận mạnh |
| `rag-pipeline-reviewer` | Tier 3 | `T1` | Suy luận mạnh |
| `react-reviewer` | Tier 3 | `T1` | Suy luận mạnh |
| `rust-reviewer` | Tier 3 | `T1` | Suy luận mạnh |
| `security-reviewer` | Tier 3 | `T1` | Suy luận mạnh |
| `silent-failure-hunter` | Tier 3 | `T1` | Suy luận mạnh |
| `test-analyzer` | Tier 3 | `T1` | Suy luận mạnh |
| `typescript-reviewer` | Tier 3 | `T1` | Suy luận mạnh |
| Business Reviewer | Tier 4 | `T1` | Suy luận mạnh nhất |
| Gate Delegate | Tier 4 | `T1` | Suy luận mạnh nhất |
| Advisor | Tier 4 | `T1` | Suy luận mạnh nhất |
| `business-reviewer` | Tier 4 | `T1` | Suy luận mạnh nhất |
| `gate-delegate` | Tier 4 | `T1` | Suy luận mạnh nhất |
| `advisor` | Tier 4 | `T1` | Suy luận mạnh nhất |
| Người dùng | Tier 5 | — | Chỉ người dùng đặt |

Trên Antigravity, Tier 1–2 dùng model có hậu tố mức thấp hoặc vừa. Tier 3 dùng model suy luận mạnh với
chi phí thấp hơn model Tier 4 của cùng nền tảng.

Khi giao việc, tra mã model của vai ở `ROLE-MATRIX.md` cạnh bảng `AGENT_AGILE_TIERS`. Nếu bảng thiếu
`roles.<vai>`, lấy ô tier của vai. Nếu ô model lệch tiêu chí trong bảng quy đổi, ghi lý do trong `sources`
và Analyst ghi `note` `model: <lý do>` khi giao. Chỉ định khác tier do người dùng quyết và được ghi vào `note`.
Nâng effort trong tier theo độ khó. Mức 4 dùng khi cỡ lớn, rủi ro cao hoặc đầu bài mơ hồ.
Phiên chính điều phối các phiên phụ dùng model do người dùng chọn.

Chọn vai theo việc cần làm. Researcher tìm và trích nguồn, Implementer viết theo PLAN, QA kiểm theo kịch bản.
Tier 3 dùng cho phân tích, thiết kế hoặc kiểm định kỹ thuật. Tier 4 dùng cho kiểm định nghiệp vụ, ký cổng hoặc
tư vấn. Phân vân giữa hai tier trong dải của vai thì chọn tier cao hơn và ghi lý do.

## 2. Hợp đồng điểm cắm `AGENT_AGILE_TIERS`

- **Giá trị:** đường dẫn tuyệt đối tới một file JSON bảng tier → model. File nằm **ngoài** repo, do môi
  trường dùng repo quản lý. Repo không bao giờ chứa tên model thật.
- **Hình dạng:** như [`tiers.example.json`](tiers.example.json) với `schema: 3` hiện hành, `tier_scale: 2` và `tiers`.
  Mỗi tier có `purpose` và `models` ánh xạ tên harness → mã model. Các trường tuỳ chọn gồm `effort_scale.<harness>` (năm khoá
  `"1"`…`"5"` → nhãn native hoặc `null`), `fallback.<harness>: "clamp_to_max"`, `tiers.<T>.effort` và
  `roles.<vai>.{tier, models, effort}`; effort luôn là số 1–5 hoặc `{<harness>: số}` ([thang](../method/effort-scale.md)).
  Mỗi field phân giải riêng: chỉ định của người dùng → `roles.<vai>` → `tiers.<tier>` → "Effort mặc định" của thẻ vai;
  model không có mặc định. `roles.<vai>.tier` phải bằng tier của thẻ. Trình đọc vẫn hỗ trợ schema `1` và `2`. Hình người đọc được:
  [`ROLE-MATRIX.example.md`](ROLE-MATRIX.example.md).
- **Khi thiếu biến, file không tồn tại hoặc đọc lỗi:** công cụ báo **Chưa chạy** cho phần cần bảng tier,
  không đoán model, không lấy giá trị mặc định (`init` cảnh báo ngay khi dựng sprint). Agent giao việc dùng
  **chỉ định tier → model người dùng đã nêu trong chat** — một nguồn hợp lệ ngang bảng: ghi nguyên văn vào
  nhật ký PROGRESS dòng `Phán quyết:` và phần tử `"note"` trong `roles`. Chưa có cả bảng lẫn chỉ định → hỏi
  **ở Cổng 1**, kèm khuyến nghị (`method/process.md` mục 3) — không hỏi lẻ, không đoán tên model.
- **Khi thiếu một harness hay một tier trong bảng:** báo Chưa chạy cho đúng ô đó; không tự hạ sang tier
  khác. Môi trường chưa chốt model cho Tier 1–2 thì người dùng chỉ định tier thay thế **từng lượt** (mục 4).

## 3. Giao việc: luôn ghi model

Routing/effort dùng [method/task-routing.md](../method/task-routing.md). Tier mặc định của vai, tier tra
bảng, requested model và human override là các field riêng. Default effort medium (thuộc
`method/task-routing.md`, bản candidate, chưa hiệu lực; mức hiệu lực là sàn ở thẻ vai +
`method/effort-scale.md`) áp coordinator cho routed assignment;
native support phải verified, actual unknown không lấy requested thay. Notice trước
dispatch/model/effort/criteria/handoff; không ghi model ID môi trường vào policy phân phối.
Mức effort theo [method/effort-scale.md](../method/effort-scale.md): sàn ở thẻ vai, nâng theo độ khó; chỉ định của người dùng thắng.

KHI giao một `TK` cho subagent hoặc phiên khác THÌ Analyst:

1. Đọc tier của vai trong PLAN (`TK` ghi vai + tier).
2. Tra bảng tier → model theo harness đang dùng.
3. Ghi vào PROGRESS, cột "Vai · tier · model": `Implementer · Tier 2 · <model-id> · 3 (high)`; nhãn agent vào `roles`
   của frontmatter (`implementer: [2, agent-e]`).
4. Ghi model vào brief của subagent chỉ khi harness cần tham số; không ghi tên model vào SPEC/PLAN.

Thiếu bước 3 là phát hiện mức **Phải sửa** khi kiểm PROGRESS: không có model thì không so được kết quả
giữa các lượt và không truy được lỗi do model.

## 4. Người dùng chỉ định đè

KHI người dùng chỉ định một model khác tier mặc định cho một lượt (ví dụ model Tier 2 làm Architect, hoặc model
Tier 3 làm QA vì chưa có model Tier 2) THÌ làm theo và ghi phần tử thứ ba `"note"` trong `roles`:

```
architect: [3, agent-b, "owner assigned a Tier 2 model for this run"]
```

Chỉ định đè có hiệu lực trong **scope người dùng đã nói**, có thể một lượt, một vai hoặc cả task; ghi
quote/source/scope và expiry nếu có. Chỉ định mới nhất trong scope thắng từng field. Model-only không
đổi effort; effort-only không đổi model. Hết scope quay về baseline; agent không tự kéo dài hoặc tự
thu hẹp chỉ định cả task thành một lượt. Capability/quyền/risk và reviewer không bị override.

## 5. Cạn hạn mức: dừng, không tự hạ tier

KHI model của một tier báo hết hạn mức, bị giới hạn tốc độ kéo dài, hoặc không gọi được THÌ:

1. Dừng phần việc của tier đó (việc của tier khác vẫn chạy nếu độc lập).
2. Ghi `BR` vào PROGRESS: tier nào, model nào, lỗi gì, việc nào đang chờ.
3. Báo người dùng với lựa chọn: chờ hạn mức · chỉ định đè sang model khác (mục 4) · dừng và bàn giao phần
   đã đạt.

**Không** tự chuyển sang tier thấp hơn, không tự đổi hãng. Lý do: tier thấp hơn làm việc của tier cao
cho ra sản phẩm trông xong mà không ai biết nó được làm bằng năng lực nào — đó là tự chấm trá hình.

## 6. Gọi chéo hãng: chỉ tư vấn

KHI agent thấy một vai nên dùng model của hãng khác (ví dụ reviewer khác hãng với người làm để có góc nhìn
độc lập) THÌ **tư vấn**, không tự chạy:

```
Tư vấn gọi chéo: <vai> → <hãng/tier> — vì <lý do một câu> — chi phí <ước lượng, hoặc "chưa đo">.
Cần người dùng gật; đi qua cầu gọi chéo của môi trường.
```

Người dùng gật thì gọi qua **cầu gọi chéo do lớp riêng cung cấp** (điểm cắm trong `hosts/`), ghi model
và hãng vào PROGRESS như mục 3. Không có cầu thì ghi "cần người duyệt" và làm phần còn lại.

## 7. Bảng tra nhanh

| Tình huống | Làm gì |
|---|---|
| Không có bảng tier | Dùng chỉ định tier → model trong chat (ghi nguyên văn vào `Phán quyết:`); chưa có thì hỏi ở Cổng 1 kèm khuyến nghị; không đoán |
| Vai cần tier chưa có model | Người dùng chỉ định đè từng lượt + `"note"` |
| Cạn hạn mức | Dừng tier đó, `BR`, báo; không hạ tier |
| Muốn hãng khác | Tư vấn một lần; người dùng quyết |
| Giao việc | Ghi vai · tier · model vào PROGRESS, nhãn agent vào `roles` |
| Chọn model cho một vai | Tra tier của vai trên nền tảng đó theo mục 1. Khi chủ sản phẩm chỉ định model khác tier, ghi `note` |
| Phân vân tier | Chọn cao hơn, ghi lý do |
| Bảng schema 1 | Vẫn đọc được: effort lấy từ thẻ vai, nhãn theo thang mặc định |
| Vendor không có mức effort cần | Hạ chỉ khi bảng ghi `fallback` (ghi `clamped_by_table`); không có → dừng phần đó, báo |

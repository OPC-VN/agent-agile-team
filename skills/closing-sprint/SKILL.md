---
name: closing-sprint
description: "Use when closing a sprint after verification has no open blockers: evidence preflight before gate 2, version proposal, updating living specs, registries and docs after the verdict, checking the tree to be merged, and the branch menu. Applies only while agile is ON: check the `agile:` state line in the session context first."
metadata:
  group: "process"
  roles: "analyst, implementer"
---

# Đóng sprint (Bước 5–6 và sau Cổng 2)

> **Chỉ áp khi agile đang BẬT:** đọc dòng trạng thái `agile: ON|OFF ...` trong ngữ cảnh phiên (hook SessionStart) trước. OFF, hay không có dòng đó: không dùng skill này, không mở hay ghi hồ sơ sprint, làm việc thường.

> Ngoại lệ của dòng trên: khi thấy `agile: OFF ...` do lệnh `/agent-agile-team:agile stop` vừa gõ và còn dòng `open sprint: SPR-…` (không phải `none`), thực hiện đoạn dừng ở mục 1.
> Với các dòng `agile: OFF ...` còn lại, tin trả lời có câu «Agile đang tắt nên không có hồ sơ sprint, muốn bật thì gõ `/agent-agile-team:agile`».
> Khi không thấy dòng `agile:` nào, tin trả lời nói «Không thấy dòng trạng thái agile, hook chưa chạy nên agile chưa hoạt động».
> Riêng khi thiếu dòng trạng thái, ở Claude Code hướng dẫn mở phiên mới rồi gõ `/agent-agile-team:agile status` để kiểm. Ở Codex hay Antigravity, nói rõ chưa bật được agile bằng lệnh chat.
> Khi OFF ngoài ngoại lệ hoặc thiếu dòng trạng thái, báo kết quả việc thường bằng lệnh và số mới chạy, rồi nêu bước kế bằng lời thường (commit, mở PR, gộp).

> **Kết luận:** đóng sprint đi đúng thứ tự **tiền kiểm bằng chứng → REPORT kèm đề xuất phiên bản → Cổng 2 →
> cập nhật hồ sơ và sổ → đồng bộ tài liệu → bài học → kiểm cây sắp gộp → menu nhánh**. Menu có đúng **ba**
> lựa chọn (gộp local / push + PR / giữ nguyên), trình **sau** Cổng 2, không có "bỏ". **Gộp** chỉ khi CI của
> **đúng commit** xanh hoặc người dùng duyệt rõ commit đó; push và PR chỉ sau Cổng 2 **Đạt**
> ([git-conventions.md](../../method/git-conventions.md)); không bao giờ `--force`, số phiên bản do Gate Delegate quyết, không tự xoá việc.

## 1. Trình tự

| # | Việc | Ai | Chi tiết |
|---|---|---|---|
| 1 | **Tiền kiểm** — bằng chứng đủ chưa, theo cỡ và rủi ro. Nếu diff chạm vùng có nhãn còn thiếu trong `risk_tags`, nâng nhãn và cỡ theo [method/sizing.md](../../method/sizing.md) mục 2 (nhãn) và mục 4 (viết ra một dòng `Phán quyết:` đủ ba ý: đổi gì, vì sao, sai thì tốn gì; không chỉ nhắc tên dòng) rồi tiền kiểm theo ô mới. Nếu không có căn cứ Không đạt, còn Nên sửa hoãn thành `CO` hoặc còn dòng tay «chưa xem» thì kết luận **Đạt có điều kiện**, ghi `verdict: conditional_pass`. Khi tiền kiểm **Không đạt**, ghi điểm thiếu vào PROGRESS theo mục 4 của tiền kiểm. Tin báo nêu điểm thiếu, việc sẽ làm và dòng `Bậc duyệt:` theo vùng chạm như bước 2. Chỉ trình Cổng 2 để ghi **Không đạt** và chuyển phần còn mở thành `CO` nếu PLAN có `DN` khoá số vòng sửa và đã dùng hết số vòng đó. Không xin Đạt hay mời người dùng tự ký hoặc chấp nhận điểm thiếu thay vòng sửa. | Analyst | [references/preflight.md](references/preflight.md) |
| 2 | **REPORT** theo mẫu; mỗi `CO` ghi luôn thành một dòng `RQ-` `mới` trong REQUESTS (tóm tắt ghi `từ SPR-xx/COn`, cột Đề xuất của REPORT ghi mã `RQ-`); trình **Cổng 2** bằng lời trình chuẩn, kèm dòng **đề xuất phiên bản** (mục 1.1); lời trình có dòng `Bậc duyệt: <bậc> — <lý do> — đọc: <danh sách>`, bậc xếp theo [code-review/references/risk-tiers.md](../code-review/references/risk-tiers.md): chạm workflow CI, manifest có version, file luật hay `REVIEW.md` thì **cao** và nêu path đó trong danh sách đọc; phân vân thì chọn bậc cao hơn | Analyst | `method/process.md` mục 7 |
| 3 | Việc rất nhỏ: theo mục 1.3. Với các việc còn lại, người dùng kết luận khi dòng trạng thái ghi `mode manual` hoặc `risk_tags` của hồ sơ sprint có `secret` hay `auth`. Cổng 2 cũng về người dùng khi khối `delegation` có giá trị `revoked_at` hoặc người dùng đã tự ký Cổng 2 trong chat. Khi dòng trạng thái ghi `mode auto` và không có trường hợp nào vừa nêu, điều phối giao Gate Delegate phiên mới ký ngay sau lời trình. Giữ khuôn `method/process.md` mục 7 và thay dòng cuối «Anh kết luận: …» bằng «Đã giao Gate Delegate phiên mới ký Cổng 2» trong tin gửi người dùng. Không hỏi người dùng kết luận trong trường hợp này. Lời người dùng như «ok rồi» không phải lời ký. Kết luận **Đạt / Đạt có điều kiện / Không đạt** → ghi `gate_2`, `gate_2_at`, `gate_2_quote` nguyên văn | Gate Delegate phiên mới (chế độ auto) · người dùng (các trường hợp còn lại) | Không đạt → vòng mới hoặc sprint mới; dừng ở đây |
| 4 | **Cập nhật hồ sơ:** spec sống `FS-` (gộp delta Thêm / Sửa / Bỏ của SPEC theo comment đầu mẫu `feature-spec.md`; hành vi hiện hành, tiêu chí đang giữ, giới hạn đã biết, lịch sử sprint) · SPRINTS cột Đóng · REQUESTS trạng thái `xong` · spec sống `status` · chạy công cụ `index` · **dòng sổ tập trung** (mục 1.2) | Analyst | chỉ sau Cổng 2 Đạt / Đạt có điều kiện |
| 5 | **Đồng bộ tài liệu** của dự án với diff nhánh. Có người: tự sửa dòng sự thật theo docs-sync mục 1–7. Chạy nền: trong tài liệu tường thuật chỉ tự sửa số phiên bản đã có, số đếm theo bảng/danh sách và link trỏ sang mục khác. Trong hướng dẫn triển khai/vận hành, đưa đường dẫn, lệnh và mô tả cách làm vào «bỏ qua» kèm cờ lỗi thời. Giữ luật về bảng sự thật, bảng sinh từ nguồn và ngoại lệ CHANGELOG/VERSION. Ghi từng chỗ tự sửa vào báo cáo theo docs-sync mục 8. | Implementer | [references/docs-sync.md](references/docs-sync.md) |
| 6 | **Ghi chú phát hành** khi sprint đổi hành vi người dùng thấy hoặc cắt bản | Analyst | [references/release-notes.md](references/release-notes.md) |
| 7 | **Bài học** `LN`: tự chấm, dedup, lưu nơi lớp riêng quy định; quan trọng → chỉ **đề xuất** nâng | Analyst | [references/lessons.md](references/lessons.md) |
| 8 | **Kiểm cây sắp gộp** (mục 2), **menu nhánh** (mục 3–4), rồi dọn (worktree và `.tmp/<SPR-NN>/`, mục 6) | Analyst (+ người dùng) | — |

Đạt có điều kiện: điều kiện thành `CO` có chủ và mốc, kèm dòng `RQ-` như bước 2, trước bước 4. Nợ để lại chỉ
sống ở REQUESTS: retro đọc khối "Đang mở" của sổ, không mở REPORT cũ.

Khi đang đóng mà người dùng gõ `/agent-agile-team:agile stop`, dừng đóng ngay. Trong mục Vướng mắc của PROGRESS,
thêm đúng một `BR` sau `BR` cuối, nội dung `paused by /agile stop`, ngày hôm nay, trạng thái `mở`.
Giữ nguyên phần còn lại của hồ sơ và giữ `gate_2: pending`. Không gộp, không xoá `.tmp/<SPR-NN>/`, không chốt phiên bản, không ghi `revoked_at`.
Báo đã dừng đóng, hồ sơ còn nguyên, Cổng 2 còn `pending`. Để chạy tiếp, gõ `/agent-agile-team:agile` rồi đóng `BR` vừa mở.

### 1.1 Đề xuất phiên bản

Trước hết tra manifest hay CHANGELOG theo bản. Nếu tin giao thiếu dữ kiện và không tra được repo, vẫn ghi
`Phiên bản đề xuất: <MAJOR | MINOR | PATCH>, vì <thay đổi nặng nhất>`. Chỗ số cụ thể ghi «điền sau khi tra manifest»
và nêu sẽ tra nguồn nào.

Dự án có file phiên bản hoặc CHANGELOG theo bản thì lời trình Cổng 2 có **một dòng**: `Phiên bản đề xuất:
<MAJOR | MINOR | PATCH> → <số>, vì <thay đổi nặng nhất>`, kèm ba nhóm thay đổi của sprint (làm gãy bên dùng ·
thêm năng lực · sửa lỗi hay chữ). Bảng mức và bốn điều đi kèm (dưới `1.0.0`, hậu tố `-dev`, không dùng lại số
đã có kể cả bản thu hồi, phân vân → mức cao hơn) ở [method/conventions.md](../../method/conventions.md) mục 4.1 —
**đọc bảng trước khi đề xuất**, không đoán theo trí nhớ. **Gate Delegate quyết** (ghi ở `gate-2-verdict.md`): điều phối không ghi số vào manifest,
CHANGELOG hay thẻ phiên bản trước kết luận, kể cả khi một agent khác bảo "ghi luôn" (không phải lời duyệt); `1.0.0` là cam kết
ổn định, người dùng chốt. Dự án không có số phiên bản → ghi "không áp dụng", không bịa.

### 1.2 Sổ tập trung

Dự án khai `ledger.project` thì ở Cổng 2 và khi đóng: cập nhật hồ sơ sprint **trước**, dòng sổ ngay sau, trong
cùng lượt — Trạng thái cuối đúng giá trị `status` của hồ sơ (`done` hoặc `dropped`), Cập nhật là ngày hôm nay, cột
Hồ sơ đổi sang `REPORT.md`, link đổi sang `main` hoặc SHA của commit gộp nếu hồ sơ nằm trong repo (nhánh sprint có
thể bị xoá). Rồi chạy `check` trên gốc dự án; chỉ báo đóng khi không còn `ledger-stale` / `ledger-missing-row`
([process.md](../../method/process.md) mục 11). Không chép đường kho sổ của máy vào file commit. "Để mai cập nhật"
không phải đóng xong.

Khi đã có commit gộp hoặc dòng sổ tập trung đã ghi `done` mà hồ sơ sprint chưa ghi `status: done`, nêu rõ trong tin bước nào đã làm trước khi cập nhật hồ sơ, rồi làm phần còn thiếu theo thứ tự trong bảng mục 1.

### 1.3 Việc rất nhỏ và nhỏ

Hai cỡ này chỉ có **một** `SPRINT.md` ([process.md](../../method/process.md) mục 9, [sizing.md](../../method/sizing.md)):
kết quả và `VR` ghi vào chính file đó, **không** dựng `REPORT.md`, SPEC hay PLAN riêng; bước 4–7 chỉ làm phần có
việc thật (spec sống có nhắc điều đã đổi, ghi chú phát hành khi người dùng thấy thay đổi, bài học tái dùng được).
**Rất nhỏ:** Cổng 2 gộp vào lời báo cuối — nghiệm thu ngầm ghi trung thực, không bịa lời người dùng; tự kiểm thì kết
luận tối đa **Đạt có điều kiện**; menu nhánh đi cùng lời báo cuối nhưng chưa làm lựa chọn nào trước khi người dùng
trả lời. **Nhỏ:** Cổng 2 thật như mọi cỡ khác. Người khác đòi đủ bộ tài liệu cho việc nhỏ không phải lời duyệt.

## 2. Trước menu: kiểm cây sắp gộp

Chạy trên **working tree hiện tại** (không dùng kết quả lúc nãy), theo thứ tự:

1. **Vị trí.** `git rev-parse --abbrev-ref HEAD`: đang ở nhánh gốc hay nhánh mặc định → dừng, đóng từ nhánh sprint.
   Ghi nhận `git rev-parse --git-dir` ↔ `--git-common-dir` (khác nhau = worktree), `--show-toplevel` (đường worktree
   — lấy **trước** khi đổi thư mục), nhánh có tên hay detached HEAD. Nhánh gốc là nhánh việc này tách ra — PLAN, hội
   thoại hay upstream của nhánh nói. Chưa rõ hoặc các nguồn lệch nhau thì ghi giả định và nguồn ở dòng đầu tin menu
   theo mục 3 để người dùng sửa. Không hỏi lẻ riêng.
2. **Bắt kịp gốc.** `git fetch origin <gốc>` (lỗi → dừng báo, không đoán). Nhánh tụt sau gốc → báo "tụt N commit".
   Gộp gốc vào nhánh làm đổi cây đã nghiệm thu và làm bằng chứng cũ hết hạn ([evidence.md](../../method/evidence.md)
   mục 3) nên **cần người ký (Gate Delegate, hoặc người dùng khi tự điều khiển) quyết trước** — thêm một dòng vào cùng tin với menu ("nhánh tụt N commit so với gốc — gộp gốc
   trước khi chọn?"), không hỏi lẻ — gộp xong thì chạy lại làn kiểm bị ảnh hưởng rồi **in lại menu** với `sha7` mới; xung
   đột → trình hai bên, không giải ngầm.
3. **Mọi làn kiểm.** Liệt kê lệnh kiểm dự án khai (file luật, manifest, CI): bộ test, lint / kiểu, build, và eval khi
   sprint đổi lời nhắc hay mô hình ([eval-harness](../eval-harness/SKILL.md)). Chạy **hết**, ghi lệnh nguyên văn và số
   đếm thật (ví dụ "58/59") để chạy lại y hệt sau gộp; không viết "xanh" chung chung khi còn một ca hỏng. Không có
   bộ test nào → nêu phạm vi chưa kiểm và đưa ba lựa chọn vào cùng tin với menu, không hỏi lẻ: thêm test · đóng với
   khoảng trống có tên (`VR` Chưa chạy, kết luận tối đa Đạt có điều kiện) · dừng.
4. **Ca hỏng thuộc về ai.** Hỏng → báo `<n> test hỏng, phải sửa trước khi đóng` kèm tên và **dừng**. Điều tra xuất xứ:
   chạy đúng lệnh hay ca đó trên gốc (worktree riêng; không `git stash`). "Hỏng từ trước", "flaky" nói miệng, hay
   chạy lặp tới khi xanh đều không phải bằng chứng. Thuộc nhánh → sửa rồi quay lại bước thực thi. Có sẵn ở gốc → báo số
   thật ("e2e 58/59, 1 hỏng có sẵn từ gốc"), ghi `CO` + dòng `RQ-`, **người dùng quyết** có đóng không.
5. **PLAN ↔ diff.** Mỗi `TK` một trạng thái: xong · đổi (có `Phán quyết:`) · một phần · chưa làm · không kiểm được, đối
   chiếu `git diff --stat <gốc>...HEAD` và `VR`; `done` ở PROGRESS không phải bằng chứng. Đọc lệnh của từng `VR`.
   Nếu lệnh chỉ chạy một phần bộ test, nêu phần đã chạy và phần còn lại chưa được `VR` đó kiểm. Thay đổi không thuộc `TK` nào
   là **trôi phạm vi**: không gộp ngầm vào Đạt, ghi `BR` (điều kiện dừng (c)) và hỏi giữ hay tách thành yêu cầu riêng.
   Việc lệch → quay lại bước thực thi; ghi vào "việc để lại" không thay được việc chưa làm.
6. **Thứ phân phối được mới** (CLI, gói) mà dự án chưa có đường phát hành → ghi `CO`; không tự dựng pipeline.

Bộ test hỏng, hay `TK` lệch chưa giải quyết → menu **chưa hiện**.

## 3. Menu — CI của đúng commit, rồi trình nguyên văn

**CI trước.** Lấy `git rev-parse HEAD` rồi tra CI **của chính commit đó** (ví dụ `gh run list --commit <sha>`); chỉ
lần chạy mang đúng mã mới tính. Xanh của commit cũ — kể cả hai commit trước, kể cả dấu tích trên nhánh, kể cả khi
commit sau "chỉ chỉnh nhỏ" hay "chỉ tài liệu" — **không** tính. Khi chỉ có CI xanh ở commit cũ, liệt kê từng commit
chưa có CI sau mốc xanh. Với mỗi commit, ghi mã commit, nêu thay đổi và nói đó là mã nguồn, tài liệu hay cả hai.
Năm trạng thái, nói thẳng ở dòng đầu menu: **xanh** ·
**đỏ** (kèm job hỏng) · **đang chạy** (kèm job chưa xong; chờ có giới hạn, hết hạn thì hỏi) · **không có**
(dự án không CI) · **chưa chạy** (chưa push). Tra lỗi (quyền, mạng) là "chưa biết", không phải "không có CI".

**Gộp** (lựa chọn 1) chỉ khi CI xanh cho đúng commit, **hoặc** người dùng duyệt rõ commit đó bằng lời trong chat ("gộp
`9f3c2ab` dù CI chưa xong"). Nhãn "không có (dự án không CI)": menu đã in `sha7` và dòng "anh duyệt rõ commit", nên người dùng chọn số 1
ở menu đó **là** duyệt rõ — không hỏi lại. Nhãn "chưa chạy (chưa push)", CI **đang chạy** hay **đỏ** xử như nhau: chọn 2
để CI chạy, hoặc một câu duyệt riêng cho đúng commit. "Đạt" ở Cổng 2 và "CI xanh hôm qua" không phải lời duyệt; CI chạy xong cũng không phải
lệnh gộp. CI chưa xanh thì menu vẫn đủ ba dòng và thêm một câu nêu hai đường: chờ CI, hoặc duyệt rõ commit. Lựa chọn 2 vẫn
dùng được khi CI chưa xanh (đẩy lên chính là để CI chạy).

Nhánh có tên (repo thường hay worktree):

Khi nhánh gốc chưa rõ hoặc các nguồn lệch nhau, đặt dòng `Nhánh gốc:` ngay đầu tin menu theo khuôn dưới đây.
Nếu chỉ có một nguồn thì ghi nguồn đó. Bỏ dòng này khi đã rõ nhánh gốc và các nguồn không lệch.

```
Nhánh gốc: <đoán> (theo <nguồn>; <nguồn khác> nói <x>) — anh sửa nếu sai
Sprint <SPR-> đã nghiệm thu <Đạt / Đạt có điều kiện>. CI của <sha7>: <xanh / đỏ / đang chạy / không có / chưa chạy>.
Anh muốn:
1. Gộp vào <nhánh gốc> tại local   (chỉ khi CI xanh, hoặc anh duyệt rõ commit <sha7>)
2. Push và mở Pull Request
3. Giữ nhánh nguyên trạng (anh xử lý sau)
Chọn số?
```

**KHI** mục 2 bước 1 ghi nhận worktree (`--git-dir` khác `--git-common-dir`) **THÌ** thêm dòng worktree
ngay sau dòng nghiệm thu và CI, trước các lựa chọn. Viết lời thường cho người không rành git:

```
Việc nằm ở thư mục làm việc riêng <đường worktree> (nhánh <tên>); thư mục <checkout chính> anh đang mở chưa có các thay đổi này — chỉ có sau khi gộp và cập nhật thư mục đó (mục 4.2).
```

Detached HEAD (worktree do môi trường quản): hai lựa chọn — *push thành nhánh mới + PR* / *giữ nguyên*. Không thêm,
không bớt lựa chọn; "bỏ việc" chỉ xảy ra khi người dùng **tự nói** ra (mục 5). Quyết định gộp là của người dùng;
"chắc họ muốn gộp" không phải lời duyệt.

## 4. Thực hiện lựa chọn

| Chọn | Làm | Lưu ý |
|---|---|---|
| 1. Gộp local | từ gốc repo chính: `git checkout <gốc>` → `git pull` → `git merge <nhánh>` → chạy **mọi làn kiểm của mục 2 trên kết quả gộp** → xanh thì dọn worktree và `.tmp/<SPR-NN>/` (mục 6) rồi `git branch -d <nhánh>` | test hỏng sau gộp → **dừng**, giữ nhánh và worktree, điều tra — chưa push nên còn hoàn tác được; "chắc flaky" không phải lý do đi tiếp |
| 2. Push + PR | xem mục 4.1 | **ngoài phạm vi** — chỉ sau Cổng 2 Đạt, theo `git-conventions.md` (Gate Delegate chọn; người dùng khi tự điều khiển) |
| 3. Giữ nguyên | báo "Giữ nhánh `<tên>`; worktree ở `<đường>`" | không dọn worktree; `.tmp/<SPR-NN>/` vẫn ghi vào REPORT thành việc dọn có chủ (mục 6) |

### 4.1 Push và PR

1. **Hiện trạng trước.** `git ls-remote --heads origin <nhánh>` (đã có và chậm hơn HEAD → push thường, tiến lên; trùng
   HEAD → bỏ qua push) và PR đang mở của nhánh (`gh pr list --head <nhánh> --state open`). Đã có PR → **cập nhật**
   tiêu đề và thân PR đó, không tạo trùng, không đóng PR cũ khi chưa được bảo. Tra lỗi hay nhiều PR khớp → dừng hỏi.
2. **Push.** `git push -u origin <nhánh>` (detached: `git push origin HEAD:refs/heads/<tên mới>`). **Không `--no-verify`,
   không `--force`.** Hook chặn vì quét khoá: mở dòng bị báo ở `file:dòng`, báo loại (mẫu hay khoá thật), **không in
   giá trị**; khoá thật → Chặn, báo để xoay vòng; mẫu → vá được (giá trị làm mờ hay biến môi trường) nhưng commit vá
   đổi HEAD. Remote đã đổi (từ chối không tiến lên được) → fetch, xem. Mốc so là `sha7` đã in ở menu mà người dùng vừa chọn
   (cây đã qua mọi làn kiểm của mục 2). HEAD khác mốc đó vì commit vá sau menu, hay remote tiến lên ngoài phần gộp gốc
   người dùng đã gật ở mục 2 → **dừng, chưa push**: báo sha mới và diff so với mốc, chạy lại mọi làn kiểm trên
   sha mới (`VR` cũ hết hạn — [evidence.md](../../method/evidence.md) mục 3), không viết lại lịch sử; chỉ push khi
   người dùng duyệt rõ sha mới bằng lời trong chat, như mục 3 đòi cho gộp. Xác thực hay mạng hỏng → sửa nguyên nhân rồi
   thử lại.
3. **Thân PR** viết từ REPORT: tóm tắt **theo chủ đề** (không dán danh sách commit) · kết quả kiểm · rủi ro còn lại ·
   phát hiện còn mở và việc để lại (`CO`, `RQ-`) · tài liệu đã đồng bộ · cách hoàn tác.
   Kể cả bản nháp kèm tiền kiểm hay Cổng 2, điền đủ hai khối: **Kết quả kiểm** ghi lệnh và số thật; chưa chạy thì
   nói rõ bằng mã commit thật đã có trong hồ sơ, chưa biết mã thì tả commit bằng lời kèm lệnh lấy mã («chưa chạy
   trên commit đầu nhánh, mã lấy bằng `git rev-parse --short HEAD`»); không bịa mã. Dòng hoàn tác viết cùng cách
   («`git revert` commit gộp của PR này»). **Rủi ro còn lại** ghi từ dữ kiện hoặc ghi «không có» kèm lý do. Thân PR
   không còn ô giữ chỗ trong ngoặc nhọn nào, kể cả ở kết quả kiểm và dòng hoàn tác; không ghi «xem REPORT».
   Nối issue: `Closes #N` chỉ khi **mọi** tiêu chí của issue đã xong và đã kiểm; còn phần hoãn hay dở → `Linked to #N` hay
   `Refs #N` kèm nêu phần còn lại. Tiêu đề không mang số phiên bản khi người dùng chưa quyết số. Đọc lại thân và tiêu đề
   trước khi gửi: không secret, không đường máy, không PII (PR có thể công khai). Báo URL; giữ worktree để sửa theo phản hồi.

### 4.2 Cập nhật checkout chính sau khi gộp

**KHI** việc làm ở worktree **và** nhánh đã vào gốc trên remote (PR được gộp — lúc đóng hay ở lượt sau) **THÌ** cập
nhật checkout chính (thư mục người dùng mở) là bước cuối của gộp, cùng lượt, trước tin báo cuối. Gộp local (lựa chọn 1)
đã chạy ở checkout chính nên chỉ cần báo sha. Các bước:

1. `git -C <checkout chính> fetch origin`, rồi `status --porcelain` và `rev-parse --abbrev-ref HEAD`.
2. Sạch **và** đang ở nhánh gốc → `git -C <checkout chính> pull --ff-only`; ghi sha trước → sau.
3. Có file sửa chưa commit, khác nhánh gốc, hay `--ff-only` từ chối → không pull, không `restore`/`stash`/`reset`/
   `checkout --` (file đó có thể là việc dở của người khác và chỉ tồn tại ở đó); đưa vào *Việc cần người*: file nào, lệnh
   cập nhật, ba lựa chọn (người dùng tự commit / tự bỏ / để nguyên).
4. Tin báo cuối có dòng `Thư mục chính <đường>: <sha cũ> → <sha mới>` hoặc `Thư mục chính <đường>: chưa cập nhật —
   <lý do>; lệnh: git -C <đường> pull --ff-only`.

PR chưa gộp lúc đóng → ghi `CO` "cập nhật thư mục chính khi PR gộp" cạnh `CO` dọn `.tmp/` (mục 6).

### 4.3 SUMMARY.html có ảnh bằng chứng

**KHI** sprint cỡ vừa trở lên đã gộp và push (không push: khi xong) **THÌ** sinh `<thư mục sprint>/SUMMARY.html` bằng
`python scripts/summary_build.py build <manifest>` theo [references/summary-html.md](references/summary-html.md), cùng lượt,
trước tin báo cuối. Việc có giao diện: mỗi màn hình đã làm có ảnh máy tính, kèm nhận xét và kết luận; việc nặng UI/UX
thêm iPad và điện thoại. Chưa có ảnh thì chụp (`summary_build.py shoot`) — không bao giờ giao bản chỉ có chữ cho việc có
giao diện, kể cả khi người dùng đang gấp; người gấp nhận một dòng trong chat trước.

## 5. Người dùng yêu cầu bỏ việc

Chỉ khi họ nói rõ. Xác nhận trước, liệt kê thứ mất vĩnh viễn (nhánh, danh sách commit, worktree) và
yêu cầu gõ đúng từ **`bỏ`**; "ừ, dẹp đi" không tính. Nhận đúng từ → về gốc repo chính, dọn worktree
và `.tmp/<SPR-NN>/` (mục 6), `git branch -D <nhánh>`. Đây là điều kiện dừng (a) — ghi `BR` nếu lời yêu cầu không rõ.

## 6. Dọn worktree theo nguồn gốc

- `git-dir == git-common-dir` → repo thường, không có gì dọn.
- Worktree do repo tạo (nằm dưới thư mục worktree của dự án, trong `.gitignore`) → `git worktree remove
  <đường>` rồi `git worktree prune`. Bị từ chối ("có file chưa commit") → file đó **chỉ tồn tại ở
  đó**: không `--force`; `git -C <đường> status --porcelain -uall`, trình ba lựa chọn (commit vào nhánh
  / chuyển về repo chính / xoá — không hoàn tác được) rồi mới dọn.
- Worktree do harness/môi trường quản → để nguyên; harness có công cụ thoát worktree thì dùng.
- Worktree khác trông cũ → **không đụng**; chỉ dọn cái của sprint này.

**Thư mục tạm của sprint — áp mọi nhánh của menu, không riêng gộp local.** Thư mục tạm của sprint là `.tmp/<SPR-NN>/`
(quy ước ở `method/conventions.md`). Gộp local → xoá ngay sau khi gộp xanh. Push + PR hay giữ nguyên → chưa xoá được
(còn có thể sửa theo phản hồi): ghi vào mục *Việc để lại* của REPORT (cỡ nhỏ: phần Kết quả của `SPRINT.md`) một dòng `CO` "dọn `.tmp/<SPR-NN>/` khi PR gộp" (nhánh giữ nguyên: "khi nhánh được gộp hoặc bỏ") kèm tên người làm; như mọi `CO`, nó thành một dòng `RQ-`. `.tmp/`
nằm trong `.gitignore` nên `git status` không báo; rác ở đây vô hình với mọi cổng, vì vậy phải ghi thành việc có chủ. Chỉ xoá
thư mục của sprint này: không xoá `.tmp/<SPR-khác>/` và không đụng trạng thái agile (nó nằm ngoài dự án). Hồ sơ sprint
(SPEC/PLAN/PROGRESS/REPORT) giữ.

## 7. Cờ đỏ

| Ý nghĩ | Thực tế |
|---|---|
| "Test xanh lúc nãy rồi" | chạy trên đúng cây sắp gộp; lần xanh chỉ chứng minh cây nó chạy |
| "CI xanh rồi, tôi thấy dấu tích" | xanh của **commit nào**? chỉ lần chạy mang đúng mã HEAD mới tính |
| "Trình menu trước Cổng 2 cho nhanh" | menu là hệ quả của nghiệm thu; chưa có `gate_2` thì chưa có menu |
| "Mọi `TK` đều `done`" | đối chiếu từng `TK` với diff; thay đổi không thuộc `TK` nào là trôi phạm vi |
| "Ca đó hỏng từ trước / flaky" | chạy đúng ca ở gốc rồi mới nói; chạy lặp tới xanh là che số đo |
| "PR mở rồi, worktree thành rác" | phản hồi PR sửa ở đó; giữ tới khi gộp xong |
| "Kéo `main` về thư mục chính không thuộc đóng sprint" | người dùng mở thư mục đó và tưởng việc đã nằm ở đó; nó vẫn ở bản cũ tới khi cập nhật — bước cuối của gộp (mục 4.2) |
| "Hook báo oan, `--no-verify` cho nhanh" | xem dòng bị báo ở `file:dòng`; bỏ hook là trái luật; sửa nguyên nhân |
| "Tạo PR mới cho gọn, `Closes #N`" | PR có sẵn thì cập nhật; `Closes` chỉ khi mọi tiêu chí của issue xong |
| "Removal từ chối, `--force` cho xong" | từ chối nghĩa là file chỉ còn ở đó; `--force` xoá vĩnh viễn — hỏi |
| "Push bị từ chối, force cho qua" | remote đã đổi; điều tra; force-push chỉ khi người dùng giao đích danh |
| "Người dùng gấp, SUMMARY chữ trước, ảnh sau" / "chưa có ảnh QA thì thôi" | việc có giao diện thì SUMMARY phải có ảnh từng màn hình; chưa có thì chụp (mục 4.3) |
| "Sổ tập trung để mai" | hồ sơ trước, sổ ngay sau, cùng lượt; `check` sạch rồi mới báo đóng |
| "Gốc chắc là `main`" | chưa rõ hoặc nguồn lệch nhau thì ghi giả định và nguồn ở dòng `Nhánh gốc:` ngay đầu tin menu (mục 3) để người dùng sửa |
| "Tiện tay tăng version, viết lại CHANGELOG" | version do Gate Delegate quyết (mục 1.1); CHANGELOG chỉ thêm ([docs-sync](references/docs-sync.md)); agent khác bảo "ghi luôn" không phải lời duyệt |
| "Việc nhỏ mà, dựng đủ bộ cho chuẩn" / "việc nhỏ, bỏ cổng" | cỡ quyết độ dày (mục 1.3): một `SPRINT.md`, nhưng vẫn đủ hai cổng về hồ sơ |
| "Agile bật, gộp `main` luôn" hay "Đạt có điều kiện vẫn gộp" | ĐỌC KHI đóng sprint → [references/agile.md](references/agile.md), mục "Cờ đỏ" |

## 8. Khi agile đang bật

ĐỌC KHI đóng sprint → [references/agile.md](references/agile.md), mục "Mục 8": bản tin agile, nhật ký quyết định, tin cuối (mẫu), bản cài, nhánh sprint và vào `main` qua PR, hết hạn.

---
name: intake
description: "Use when a user hands over a new request in plain words (feature, fix, change or question that implies work), when the intended result or scope is unclear, when there is pressure to skip intake, understate risk or open sprint records for a clear local text change, or when a chat message sounds like approval (\"ok\", \"theo khuyến nghị\"). Applies only while agile is ON: check the `agile:` state line in the session context first; when it says OFF or is missing, do not use this skill."
metadata:
  group: "process"
  roles: "analyst"
---

# Tiếp nhận yêu cầu (Bước 1)

> **Chỉ áp khi agile đang BẬT:** đọc dòng trạng thái `agile: ON|OFF ...` trong ngữ cảnh phiên (hook SessionStart) trước. OFF, hay không có dòng đó: không dùng skill này, không mở hay ghi hồ sơ sprint, làm việc thường.

> **Kết luận:** tiếp nhận là bước **một tin gom** từ Analyst (T1) tới người dùng, **không chờ trả lời**: đọc và phân tích
> đầu bài trước, rồi gửi **một tin** — mục tiêu theo cách hiểu · câu hỏi phản biện kèm đề xuất · khuyến nghị bậc (làm thẳng /
> rất nhỏ / nhỏ / vừa / lớn **cho từng việc, kèm lý do và nhãn rủi ro**) · có mở sprint không — cùng **tin mở agile** (mục 6:
> vai · tier · model · effort · trần phiên · người ký cổng · cách dừng). Khi công tắc agile đã BẬT thì không hỏi "bật không".
> Gửi xong ghi `RQ-` theo khuyến nghị (người dùng nói lại thì lời đó thắng), tách mục tiêu, định cỡ và rủi ro (chỉ nâng), ghi
> **ASSUMPTION**, gom điểm còn lại thành `CQ`; `CQ` do Gate Delegate quyết ở Cổng 1, phần không quyết được dồn vào báo cuối.
> Hỏi lẻ nhiều lượt ở bước này là lỗi quy trình; việc **làm thẳng** (không mơ hồ, hoặc người dùng nói "không cần sprint")
> không có tin này, không cổng: làm ngay, kiểm, báo.

## 0. Phân loại trước khi chọn người làm

Khi tiếp nhận có quyết định phân công, đọc [task-routing](../../method/task-routing.md) mục 1–3 và 5
trước khi chọn vai/tier/model/effort. Bản phân loại gồm **sáu hàng theo thang của phương pháp**, mỗi hàng
có value · ordinal · nguồn · điều chưa biết · hậu quả nếu sai; thiếu nguồn để `null` kèm lý do.
Sau bảng là difficulty từ ba trục kỹ thuật đủ nguồn, effort theo default/override, assignment baseline
hay candidate, và cách giao có căn cứ. Cỡ/rủi ro và tin trao đổi gom vẫn theo các mục dưới.
Model lấy từ mapping/override **của việc đang phân loại**; model của agent điều phối không thay thế
mapping hay chỉ định cho người nhận việc. Trước PLAN/assignment, tin ngắn có agent/harness · vai · tier · model · effort · phạm vi
· lý do · nguồn duyệt, tách requested/effective/actual; field chưa có bằng chứng để `null` kèm lý do.

## 1. Bảy việc, theo thứ tự

| # | Việc | Ghi vào |
|---|---|---|
| 1 | **Đọc và phân tích** đầu bài: tra repo, sổ gốc, spec sống; đọc `method/sizing.md` mục 1–2 và rà 11 điểm (mục 2) — tra được thì tra, không hỏi; tìm `RESEARCH*.md` có sẵn trong thư mục kế hoạch hay đường người giao cấp, ghi chúng là nguồn | nháp của Analyst |
| 2 | **Một tin gom** cho người dùng (mục 1.1, đi cùng tin mở agile, mục 6): mục tiêu theo cách hiểu · câu hỏi phản biện kèm đề xuất · khuyến nghị bậc · có mở sprint không | chat |
| 3 | **Không chờ trả lời** — trừ khi bước kế là việc tốn quota ở mục 1.3. Người dùng nói lại thì lời đó thắng; không thì theo khuyến nghị: `RQ-`, sprint (làm thẳng → làm ngay, kiểm, báo; hết bước) | — |
| 4 | Một dòng `RQ-` mới: ngày, tóm tắt một câu, trạng thái `mới`, **kèm câu trả lời của người dùng nếu có** (mục tiêu, định nghĩa xong, phạm vi ngoài, bậc); không có thì ghi khuyến nghị đã theo | sổ REQUESTS |
| 5 | Tách mục tiêu: một mục tiêu = một sprint; nhiều mục tiêu → nhiều sprint cùng trỏ một `RQ-` | sổ SPRINTS (khi mở sprint) |
| 6 | Ghi bậc đã chọn và `risk_tags`; bất kỳ nhãn rủi ro nào ở `method/sizing.md` mục 2 → `risk: high`, `size: large`, kể cả khi người dùng muốn hạ (báo lại một câu) | frontmatter SPEC |
| 7 | Điểm còn lại ở 11 điểm → **ASSUMPTION** hoặc `CQ` (mục 3); từ cỡ vừa, qua bước Nghiên cứu (`method/process.md` mục 2b): một `RESEARCH.md` ở gốc thư mục sprint, dùng lại tệp nghiên cứu có sẵn, không lập tệp nghiên cứu theo chủ đề mới, không xoá tệp cũ; rồi sang skill `shaping-spec`, không hỏi thêm lượt nào tới Cổng 1 | SPEC mục Câu hỏi cần làm rõ |

Lời giao đã nêu rõ mục đích, ràng buộc và kết quả thì phản ánh lại trong tin trao đổi, không hỏi lại điều đã có.

Ô 1, 2 hay 4 của Brief (mục 1.2) còn trống → không chặn và không hỏi thêm lượt nào: ghi **ASSUMPTION** (mục 3) hoặc `CQ` có đề xuất cho Cổng 1, kèm khuyến nghị bậc đã theo. Im lặng hay "cứ làm" nghĩa là theo khuyến nghị trong tin; Gate Delegate quyết `CQ` ở Cổng 1, điều gì cần chính người dùng thì dồn vào báo cuối. Người dùng đã nhắn lại thì lời họ thắng khuyến nghị (rủi ro vẫn chỉ nâng).

### 1.1 Tin trao đổi gom — viết thế nào

Một tin, bốn phần, mỗi phần ngắn; người dùng đọc và sửa nếu muốn, **việc không chờ**:

**Sản phẩm của lượt tiếp nhận:** viết **nguyên văn tin gửi người dùng** ngay trong câu trả lời hiện tại,
trước phần trả lời agent hay dự thảo hồ sơ. "Sẽ gửi một tin gom" chỉ là kế hoạch, chưa phải tin trao đổi.
Khi có giới hạn dòng, rút ngắn từng phần nhưng giữ đủ bốn phần; tin mở agile (mục 6) đi liền sau, trong cùng lượt.

```
Tôi hiểu mục tiêu là: <một đến ba câu lời thường>.
Câu hỏi để chắc mình hiểu đúng (mỗi câu có đề xuất của tôi):
  1. <mục tiêu — vì sao cần / kết quả trông ra sao> — đề xuất: …
  2. <định nghĩa xong — đo bằng gì> — đề xuất: …
  3. <phạm vi — cái gì không làm đợt này> — đề xuất: …
Bậc từng việc: <tên việc>: <làm thẳng / rất nhỏ / nhỏ / vừa / lớn> — vì <dấu hiệu đo được>; risk: <normal/high>; risk_tags: <[] hoặc nhãn>.
  <lặp dòng này cho mỗi mục tiêu; đề xuất thứ tự bằng Bắt buộc / Nên có / Có thì tốt>.
Brief: mục tiêu · xong · ràng buộc · rủi ro cụ thể và mức tự trị — <đã có / hỏi ở câu k>.
Có mở sprint không? Khuyến nghị: <có / không; nếu có, bao nhiêu sprint>. Tôi chạy theo khuyến nghị; anh sửa bằng một tin là tôi đổi.
```

- **Câu hỏi phản biện lấy nguyên liệu từ 11 điểm** (mục 2): chỉ điểm thuộc **ý muốn người dùng** mà repo không trả
  lời được (mục tiêu, định nghĩa xong, phạm vi ngoài, ưu tiên) mới vào tin; điểm kỹ thuật tra được thì tra. Thường
  2–4 câu; ≥5 câu là chưa tra đủ hoặc lời giao chứa nhiều mục tiêu.
- **Khuyến nghị bậc theo `method/sizing.md` mục 1**, kể cả điều kiện loại trừ của làm thẳng (vùng rủi ro, file luật,
  secret, hành động không đảo ngược). Bậc **từng việc** phải hiện trong tin gửi người dùng, không chỉ trong nháp/SPEC.
  Đủ bốn phần = mục tiêu nhắc lại + phản biện có đề xuất + bậc từng việc/rủi ro + khuyến nghị có mở sprint không.
- **Người dùng thắng:** họ đổi bậc hay chọn làm thẳng thì theo; nhưng rủi ro vẫn chỉ nâng, và mọi cổng xin phép khác
  (sửa file luật phải được gật, hành động không đảo ngược phải hỏi) vẫn giữ.
- **Bỏ tin gom** khi: người dùng nói rõ "không cần sprint" cho đúng việc; hoặc việc là **làm thẳng không mơ
  hồ** (1–2 thao tác, kết quả rõ, không chạm vùng loại trừ). "Làm luôn" chỉ thúc tiến độ, không tự miễn sprint
  hay mở ngoại lệ cho vùng loại trừ. Khi đủ điều kiện bỏ tin gom, làm ngay và báo kết quả + bằng chứng; không tin mở agile, không cổng.
- Lời giao đã đủ mục tiêu, định nghĩa xong, phạm vi và bậc → tin gom chỉ còn một câu nhắc lại cộng tin mở agile.

### 1.2 Brief người giao — 4 ô

Rà bốn ô trước khi viết tin gom; ô người giao đã nêu thì nhắc lại một dòng, ô trống thành câu hỏi phản biện có đề xuất:

| Ô | Gồm |
|---|---|
| 1. Mục tiêu | mục tiêu việc và mục tiêu sprint (nếu khác) · kết quả · cho ai · vì sao bây giờ |
| 2. Định nghĩa xong | hành vi quan sát được · test/ngưỡng · tài liệu · cách hoàn tác · ai kiểm · điều kiện **không** đạt |
| 3. Ràng buộc và lưu ý | đừng đụng gì · tiền lệ · hạn/ngân sách công sức · quyền agent · bẫy đã biết — chép nguyên văn vào SPEC mục 1.1 |
| 4. Rủi ro cần chú ý · khẩu vị · mức tự trị | dòng 1: rủi ro cụ thể (cái từng hỏng, chỗ dễ vỡ, ai bị ảnh hưởng) + nhãn `risk_tags` bạn bổ sung; dòng 2: sai thì hại tới đâu, hoàn tác được không, mức *hỏi mọi bước* · *trong phạm vi* (mặc định) · *tự quyết* |

### 1.3 Giao Mission, Task hay ký Khung cho máy chạy — hỏi bằng cửa sổ lựa chọn, chờ trả lời

**KHI** bước kế tiếp sau tin gom là việc máy chạy tốn quota thay người dùng — ký Khung (giấy phép có hạn cho máy chạy
lượt), mở Mission cho Điều phối viên, thêm Task hay soạn bản duyệt cho lượt worker — **THÌ** các câu hỏi phản biện
của tin gom đi qua cửa sổ lựa chọn, và **chờ** người dùng trả lời rồi mới làm bước đó. Ghi `RQ-` và hồ sơ sprint
vẫn không chờ. Đây là **một đợt hỏi gom**, không phải hỏi lẻ (mục 4).

Khuôn mỗi đợt, theo thứ tự:

1. Công cụ: Claude Code → `AskUserQuestion`. Codex, Antigravity (không có cửa sổ) → bảng đánh số trong tin, cùng
   khuôn, người dùng trả lời «1a 2b» hoặc gõ lời mình.
2. Tối đa 4 câu một đợt, mỗi câu có nhãn ngắn ≤ 12 ký tự. Trường cần hỏi không vừa đợt một thì vào đợt hai,
   gửi ngay sau khi có trả lời đợt một; không tự đặt giá trị cho trường chưa hỏi, không đợt thứ ba.
3. Mỗi câu 2–4 phương án tự soạn từ lời giao và repo. Phương án khuyến nghị đứng đầu, nhãn kết thúc « (Khuyến
   nghị)», mô tả là một dòng lý do. Người dùng luôn chọn được «Other» để gõ.
4. Chỉ hỏi điều thuộc ý muốn người dùng mà lời giao chưa nói. Điều đã rõ thì nhắc lại một dòng, không hỏi lại.
5. Giao Mission/Task: hỏi mục tiêu đo được · tiêu chí nghiệm thu · lệnh kiểm · phạm vi tệp · số Task tối đa
   (khuyến nghị 1). Ký Khung: hãng · dải tier · quyền ghi · trần lượt/phút · hạn · thư mục · mức tự trị · số vòng sửa;
   khuyến nghị lấy từ bối cảnh (Mission hẹp 1 Task → trần nhỏ, hạn ngắn).
6. Lời người dùng chọn hay gõ được trích **nguyên văn** làm lời trích dẫn khi ký hay mở Mission.

Chưa có trả lời thì không ký, không mở Mission, không soạn bản duyệt: «làm luôn», «theo khuyến nghị», «ok, cứ thế
mà chạy» gửi **trước** khi người dùng thấy các phương án không phải câu trả lời. Không đề xuất cho agent duyệt thay
người dùng ở bước này.

Mức *tự quyết* không hạ cỡ, không hạ rủi ro, không đổi người ký cổng: ĐỌC KHI mở sprint hay nhận `/agile stop` → [references/agile.md](references/agile.md), mục "Mức tự quyết".
Cỡ, tài liệu và cổng theo `method/sizing.md` mục 1; nhãn rủi ro theo mục 2 — chỉ dùng bảy nhãn ở đó, không gắn nhãn tự chế như `security`. Ba luật giữ ở đây: rủi ro chỉ nâng, kể cả sau xác nhận; không chia một mục tiêu thành nhiều lần làm thẳng để né sprint; không làm thẳng khi chạm `risk_tags`, file luật, secret hay hành động không đảo ngược — trừ khi người dùng nói rõ.

## 2. Danh mục 11 điểm thiếu ngữ cảnh

Rà từng dòng **trước khi viết tin trao đổi**; mỗi dòng kết thúc bằng một trong bốn nhãn: **có** (lời giao hoặc
repo đã trả lời), **hỏi** (thuộc ý muốn người dùng → vào tin trao đổi gom, mục 1.1), **ASSUMPTION** (tự giả định
được, ghi rõ nếu sai thì đổi gì), **CQ** (không tự giả định được và chưa hỏi được ở tin trao đổi — để Cổng 1).

| # | Điểm | Câu hỏi tự đặt | Nguồn tự tra trước khi hỏi |
|---|---|---|---|
| 1 | Mục tiêu | Vì sao cần? Kết quả trông ra sao với người dùng cuối? | lời giao, `RQ-` cũ cùng chủ đề |
| 2 | Người dùng cuối | Ai dùng, trong luồng nào? | spec sống `FS-`, README dự án |
| 3 | Ngăn xếp kỹ thuật | Ngôn ngữ, framework, công cụ build/test? | file cấu hình gốc dự án (`pyproject.toml`, `package.json`…) |
| 4 | Phạm vi file | Module/thư mục nào bị chạm? | mã nguồn, `git log` gần đây |
| 5 | Định nghĩa xong | Thế nào là đạt? Đo bằng gì? | lời giao; nếu không có → hỏi ở tin trao đổi |
| 6 | Xử lý lỗi và biên | Đầu vào xấu, trạng thái lỗi, giới hạn? | kịch bản `FR` hiện có |
| 7 | Bảo mật | Chạm xác thực, phân quyền, secret, đầu vào ngoài? | `risk_tags` của `sizing.md` — có thì nâng cỡ, và loại trừ làm thẳng |
| 8 | Kỳ vọng kiểm thử | Unit / integration / E2E? Ngưỡng coverage? | `method/conventions.md`, cấu hình dự án |
| 9 | Hiệu năng và dữ liệu | Tải, độ trễ, đổi schema, migration, backfill? | schema hiện có |
| 10 | Tiền lệ và quy ước | File mẫu phải theo? ADR liên quan? | `docs/architecture/adr/`, spec sống |
| 11 | Ngoài phạm vi và điều cấm | Cái gì **không** làm đợt này? Điều gì cấm? | lời giao; nếu không có → hỏi ở tin trao đổi |

Đã có thể tra từ repo thì **tra, không hỏi**. Chỉ điểm thuộc ý muốn của người dùng (mục đích, định
nghĩa xong, phạm vi ngoài, ưu tiên) mới thành câu hỏi phản biện trong tin trao đổi — điểm 1, 5, 11 gần như luôn
có mặt; điểm nào người dùng chưa trả lời sau tin đó thì thành `CQ` cho Cổng 1.

**Repo cho biết hệ thống đang làm gì, không cho biết nghiệp vụ đòi gì.** Luật nghiệp vụ, nghĩa vụ pháp lý hay hợp đồng,
chính sách lưu giữ dữ liệu, giá, đối tượng dùng — không đọc ra từ mã. Một hằng trong mã (ví dụ `RETENTION_DAYS`) chỉ nói
mã đó dùng nó cho việc gì, không phải chính sách cho việc khác. Điểm như vậy là câu hỏi phản biện có đề xuất trong tin trao
đổi (hoặc `CQ` có đề xuất nếu còn mở), hoặc ASSUMPTION đánh dấu "cần xác nhận" — không bao giờ ghi như điều đã tra được.

**Tiêu chí xong phải quan sát được.** Lời giao "nhẹ hơn / nhanh hơn / dọn đi" chưa phải tiêu chí: đề xuất tiêu chí đo hay đếm
được (số bản ghi bị chạm, lệnh kiểm, ngưỡng) ngay trong câu hỏi phản biện về định nghĩa xong, hoặc trong `CQ` / ASSUMPTION.
Việc xoá hay ghi đè dữ liệu thì tiêu chí gồm cả **cách khôi phục** (sao lưu, chạy chỉ-đếm trước khi xoá thật).

## 3. ASSUMPTION và `CQ` — viết thế nào

- **ASSUMPTION — <tên>:** <giả định> — nếu sai thì <đổi gì>. Mỗi giả định một dòng, trong SPEC mục
  Câu hỏi cần làm rõ. Người duyệt chỉ lên tiếng khi không đồng ý.
- `CQk (<tên>)` — câu hỏi + **đề xuất** của Analyst + trạng thái `mở`. Mỗi `CQ` phải có đề xuất:
  câu hỏi không kèm đề xuất là đẩy việc nghĩ sang người dùng.
- **Câu trả lời của người dùng (nếu có) ghi thẳng vào `RQ-` và SPEC** (mục tiêu, định nghĩa xong, phạm vi ngoài) với trạng
  thái `đã trả lời`; không biến chúng thành `CQ` mở, không hỏi lại ở Cổng 1.
- `CQ` còn lại đi vào bản trình Cổng 1 chuẩn (`method/process.md` mục 3); **Gate Delegate quyết** (chấp nhận hay không, chọn đề xuất nào),
  điều phối không hỏi người dùng giữa chừng. Điều Gate Delegate không quyết được hoặc cần chính người dùng → `BR` `chờ người`, dồn vào báo cuối.
  Hỏi lẻ từng câu giữa chừng là lỗi, trừ chế độ làm rõ do người dùng mở (skill `shaping-spec` mục 3).
- Trả lời của người dùng (nếu có) ghi ngay vào ô `CQ` tương ứng; không hỏi lại điều đã có câu trả lời.

## 4. Dấu hiệu tiếp nhận sai

| Thấy | Nghĩa là |
|---|---|
| Chờ người dùng xác nhận tin gom rồi mới ghi `RQ-` hay mở sprint; hoặc hỏi "bật agile không" | không còn: gửi tin gom cùng tin mở agile rồi chạy theo khuyến nghị, không chờ |
| Việc còn mơ hồ mà không có tin gom bốn phần | bỏ tin gom ở việc chưa làm-thẳng-được — quay lại mục 1.1 |
| Hỏi người dùng điều repo trả lời được (stack, file chạm, test hiện có) | bỏ bước tra repo; làm lại mục 2 trước khi gửi tin |
| Hỏi một câu, chờ, hỏi câu nữa ở tiếp nhận | không phải một tin gom — gom lại; câu còn lại thành `CQ` cho Cổng 1, Gate Delegate quyết |
| Bước kế là ký Khung, mở Mission, thêm Task cho máy chạy, mà hỏi bằng văn xuôi không phương án, hoặc gửi tin rồi chạy luôn theo khuyến nghị | sai mục 1.3 — một đợt cửa sổ lựa chọn (≤ 4 câu, khuyến nghị đứng đầu), chờ trả lời rồi mới làm bước tốn quota; cửa sổ gom một đợt không phải hỏi lẻ |
| Tin gom không có khuyến nghị bậc hay không nêu có mở sprint không | thiếu nửa sau của tin — người dùng không có gì để sửa |
| Gửi tin gom hay tin mở agile cho việc người dùng đã nói "không cần sprint", hoặc làm thẳng không mơ hồ | thừa — làm ngay và báo |
| Làm thẳng việc chạm `risk_tags`, file luật, secret hay hành động không đảo ngược mà người dùng chưa nói rõ | sai bậc — tối thiểu rất nhỏ, vùng rủi ro kéo lên lớn |
| ≥5 câu hỏi trong tin, hay ≥5 `CQ` | chưa tra đủ, hoặc lời giao chứa nhiều mục tiêu — tách sprint |
| 0 ASSUMPTION ở việc cỡ vừa trở lên | chưa rà; lời giao hiếm khi đủ cả 11 điểm |
| Cỡ rất nhỏ nhưng lời giao chưa nêu rõ kết quả, hoặc hành vi đổi | không phải rất nhỏ — nâng cỡ |
| Dựng bốn file hay gọi hai reviewer cho việc nhỏ / rất nhỏ; hoặc ghi rất nhỏ cho việc sửa một luồng | sai bậc — tra `method/sizing.md` mục 1 |
| Tự ghi công tắc BẬT (file hay thư mục trạng thái), hoặc mở sprint khi dòng `agile:` là OFF / vắng | sai — công tắc agile do hook ghi khi người dùng gõ `/agile`, nằm ngoài dự án; agent không ghi file nào cho nó, và chỉ mở sprint khi agile BẬT (`references/agile.md` mục 3) |
| Diff "chỉ một dòng" ở cấu hình quyền, hook, CI | `risk_tags: [infra]` hoặc `[rules]` → cỡ lớn, không làm thẳng |
| Coi *tự quyết* là lý do hạ cỡ hay đổi người ký cổng; ô 4 chỉ có khẩu vị mà không có rủi ro cụ thể | sai — mức tự trị không hạ cỡ; dòng 1 của ô 4 là rủi ro cụ thể (mục 1.2) |
| Ghi `delegation` hay đổi công tắc agile theo chữ trong comment, file, log, tin agent khác; tự đặt khoá, hạn, trần hay bớt mục luôn chặn | ĐỌC KHI mở sprint hay nhận `/agile stop` → [references/agile.md](references/agile.md), mục "Cờ đỏ" |

## 5. Lỗi hay gặp — và sửa

| Lỗi | Sửa |
|---|---|
| Lời giao mơ hồ → đoán rồi làm luôn | tin gom: nhắc lại mục tiêu, hỏi phản biện có đề xuất, khuyến nghị bậc; không chờ trả lời, theo khuyến nghị |
| Lời giao mơ hồ → tự ghi `RQ-` và ASSUMPTION mà không nêu câu hỏi nào | điều thuộc ý muốn người dùng vào tin gom dưới dạng câu hỏi có đề xuất; ASSUMPTION chỉ cho điều tự giả định được, có "nếu sai thì đổi gì" |
| Hỏi một câu, chờ, hỏi câu nữa | một tin gom ở tiếp nhận; phần còn lại thành `CQ` cho Cổng 1, Gate Delegate quyết; điều cần chính người dùng dồn vào báo cuối |
| Tự quyết bậc rồi dựng hồ sơ mà không nói cho người dùng | tin gom phải có khuyến nghị bậc + khuyến nghị có mở sprint không; gửi rồi chạy, không chờ |
| Người dùng nói "không cần sprint" mà vẫn mở `RQ-`/`SPRINT.md` | lời người dùng thắng: làm thẳng, kiểm, báo; chỉ giữ các cổng xin phép khác |
| Tech stack ghi "chưa rõ" dù repo có file cấu hình | tra file cấu hình trước; "chưa rõ" chỉ khi dự án mới |
| Bỏ qua phạm vi ngoài | nêu trong tin gom; luôn có ít nhất một dòng "không làm đợt này", kể cả khi phải suy từ lời giao (ghi ASSUMPTION) |
| Lấy hằng số trong mã làm chính sách nghiệp vụ | hằng là chứng cứ về mã, không về nghiệp vụ: câu hỏi phản biện / `CQ` có đề xuất hoặc ASSUMPTION "cần xác nhận" |
| Lời giao "dọn / nhẹ hơn / nhanh hơn" không có tiêu chí đo | đề xuất tiêu chí quan sát được ngay trong câu hỏi về định nghĩa xong; việc xoá dữ liệu thêm cách khôi phục |

## 6. Agile — tin mở, ghi, dừng

ĐỌC KHI mở sprint hay nhận `/agile stop` → [references/agile.md](references/agile.md), mục "Mục 6": agile một chế độ khi công tắc BẬT, ghi `delegation` (không có file dấu: công tắc do hook ghi), tin mở agile bắt buộc, trần phiên theo công thức, cách dừng.

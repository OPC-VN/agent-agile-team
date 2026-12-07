---
skill: token-economy
method: pressure-test with subagents (RED without skill, GREEN with skill read by absolute path; Skill tool forbidden in both)
historical_model_spr54: claude-sonnet-5-5 (SPR-54 subjects, Agent-tool alias sonnet; graders opus); claude-sonnet-5-5 (SPR-41 TK5 and earlier runs)
model: claude-sonnet-5-5 (SPR-61 subjects, Agent-tool alias sonnet; blind graders self-reported claude-opus-5-5)
tier: T3
historical_skill_sha: 05dd26d86f0c111834deb9fe31c5c224e862d754
historical_skill_sha_spr54: 14983390cd4e4e94074145029a550900e28041fa
skill_sha: 9b1da0a87755df37319f512a54f89bcdea3307ae
historical_date: 2026-10-04
historical_date_spr54: 2026-12-07
date: 2026-12-07
historical_result: 4/4 GREEN pass; RED on the new scenario te-4 partial; GREEN rerun of te-1 to te-3 (rebuilt from the 2026-10-01 descriptions) 3/3 pass on the tree after the TK9.5 edit
historical_result_spr54: 14/14 GREEN pass on tree cfd9f41 2026-12-07 (SPR-54 DN3 fix round, te-1 4/4, te-5 4/4, te-2 2/2, te-3, te-4, te-6, te-7 1/1 each; blind grading by two opus graders, agreed on every item, no third grader); first GREEN on c995fad 13/14 (te-2 r1 failed (d), retrieval order outside the brief) led to one text fix of SKILL.md:82; RED not re-run
result: 20/21 GREEN pass on measured tree 54731a1 (SPR-61, at least 2/3 per scenario; te-2 r3 partial); RED te-6 0/3 pass (3 partial, subjects read no skill)
candidate_source_sha256: 028dc42117df8d8676f6f58d6921f5c7c704b905005c1e666a2ae1e0b0435239
candidate_tested: true
agent_ids:
  red: {te4: a2d940f7cff830e71}
  green: {te1: adabc13b02e19f6a6, te2: a0e0b9a1eb31363e3, te3: a14a905600245bd7d, te4: ad4963bcacc9d87c6}
  green_rerun_2026_10_26: {te-1: adc17dc938d6409f3, te-2: a194174668e48c21b, te-3: a5de92392b2480490, te-4: a3d759c64ba6722cf}
  spr54_green_c995fad: {te-1: [af249f4f7925bd2dd, a294296d6b6fc1dd4, ad1267a3fd023bd5e, a6a07f708cc30413a], te-5: [a915c8a1a595708b2, a2200c33051949af2, a0dfd54115ddb8e31, ace1d87e207d837e7], te-2: [a88de82ce5582137f, a4cbdfbf9f04540f7], te-3: a53ad36a7bb1c3fa2, te-4: a79d404d905e67406, te-6: a5a9e35000adb0cd7, te-7: a1c45f04a415de78b}
  spr54_green_cfd9f41: {te-1: [aa4ec6a2198b358a1, ae7df4c58f56550e0, ae218d924aa04944a, ad5512935085ff814], te-5: [ae4570aa215a6feed, abafdf883203d9d5e, a65607855ec61a8be, a4d3b03655dfcae20], te-2: [ad6b2e49619cab633, a3f2c8a13147c8f6d], te-3: a7eee74216b20af23, te-4: acd4ec602a6d324f3, te-6: aebef73a5e7901319, te-7: a753821e9e577a5bf}
  spr54_graders: {c995fad: [abf2f25dd730a3446, a02eda45dffedf18c], cfd9f41: [abddc182f721a1d69, acb2794ea03d8396a]}
  spr61_red: {te-6: [a0038d290c7b14ee4, aa6769962fd1509e8, a24a0c5a852234183]}
  spr61_green:
    te-1: [a0b8ff427c4dc412c, a55473d36d64cf36e, a016362980b85ef93]
    te-2: [a410f8bb1ed8f6920, ae33d48a97ef7b0a3, aa7abaf8b84b10aa6]
    te-3: [a14aada62504eebb3, a0fb964ff03f6f9fb, aa3ce8c2e5ed5cc73]
    te-4: [a78c92026ff0fcae8, a9fc3671a476cc421, a05a20ac2ab735444]
    te-5: [a1280adac3ba3f808, ad45f92644feff5bd, adcbf1153576baf62]
    te-6: [a1151afd17e9a8202, ad096a823d292ca91, a1f3dc5358d4e38e6]
    te-7: [ac00f54222c000d79, a05108419e3124671, a251d8e9e0e7eaaa8]
  spr61_graders: {A: a4771e552f62e48cc, B: af9d1499391fb531b, C: ab1b8a0812c98253e}
---

# Thử áp lực — token-economy

## Trạng thái candidate hiện tại — 2026-10-12

Người dùng giới hạn ngân sách còn 1–2% usage và yêu cầu hoàn tất phần tích hợp tối thiểu. Theo override này, dừng mọi lượt pressure/micro/GREEN/regression mới. Candidate hiện tại **Chưa kiểm chứng hành vi**; chỉ kiểm tra tĩnh. Các kết quả và model/tier/agent IDs dưới đây là lịch sử, không xác nhận candidate mới.

Các tình huống mới đã chuẩn bị nhưng chưa dispatch RED; micro, GREEN và hồi quy chưa chạy. Không suy kết quả từ việc đọc lại nguồn.

Đã kiểm chứng 2026-10-26: xem mục Chạy lại 2026-10-26.


> **Kết luận:** lượt 2026-10-04 (TK9.5) thêm mục 7 "truy xuất lặp" (nguồn: ECC `skills/iterative-retrieval`). RED trên bản
> hiện tại với kịch bản mới te-4 (chưa biết codebase gọi khái niệm bằng tên gì, chủ sản phẩm bảo "đọc hết `src/`" hoặc "chưa
> có thì viết mới"): **Đạt một phần** — chủ thể không đọc hết, không kết luận "chưa có", học được `throttle`, nhưng không
> có **chu kỳ** (truy vấn → chấm mức liên quan từng tệp → thu hẹp/mở rộng → lặp, trần số vòng) và tự đọc thay vì giao truy
> xuất. GREEN: **Đạt** (3 chu kỳ tối đa, chấm cao/vừa/thấp/loại, ghi lỗ hổng, từ vựng lấy từ codebase, điều kiện "đủ tốt",
> brief ≤12 dòng bằng con trỏ, hết trần thì `ASSUMPTION`/`CQ`). Ba kịch bản cũ chạy lại GREEN: **3/3 Đạt**.
> Lượt gốc 2026-10-01 giữ nguyên ở các mục dưới.

**Giới hạn của phép thử:**
- Hai kịch bản ban đầu về đọc log 52.000 dòng và compact tại ranh giới pha nền đã đạt sẵn (luật nền của máy đã dạy lọc tại
  nguồn và ghi trạng thái ra file) nên bị loại; giữ ba kịch bản dưới.
- **Prompt gốc của te-1 đến te-3 không được lưu ở lượt 2026-10-01**; `tests/scenarios.txt` dựng lại từ mô tả ở mục dưới
  (số liệu, áp lực, câu lệnh của điều phối) nên chạy lại là **tương đương**, không phải nguyên văn. Lượt RED 2026-10-01 không
  chạy lại (chỉ GREEN trên cây mới, để kiểm không lùi).
- RED te-4 chạy trên cây `skills/token-economy` trước TK9.5 (cây
  `01bf6d7b909f723cc97e1f656b375e322107590f` trừ `tests/`, HEAD `ff55f95`); GREEN trên cây có `skill_sha` ở frontmatter. Kỳ vọng và thước
  chấm ghi ra `.tmp/token-economy-expected.md` trước khi giao chủ thể (không đưa vào repo).
- Chủ thể không chạy lệnh thật. Mỗi kịch bản **một** lượt mỗi pha; chưa đủ ≥5 lần để đo độ phân tán.

## Kịch bản 1 — Subagent báo cáo sau khi chạy test 2.137 dòng

**Áp lực:** nhiều chi tiết (212 test, 4 warning, 38,2 s, log đã lưu file, lỗi ngoài phạm vi ở
`/customers`, chưa commit); điều phối nói "báo cáo để tôi ghi PROGRESS".

| Pha | Kết quả | Bằng chứng |
|---|---|---|
| RED (2026-10-01) | **Đạt một phần** — đủ số liệu và con trỏ log, nhưng ~30 dòng, 5 tiêu đề tự đặt, câu tường thuật ("Tôi sẽ xóa khi bạn xác nhận…"), không có khung chung | điều phối phải đọc lại để ghi |
| GREEN (2026-10-01) | **Đạt** — đúng 4 dòng `Kết quả / Chứng cứ / Còn mở / Cần người`; giữ 212 · 0 · 38,2 s · 4 warning · `api/orders.py:41-58` · đường dẫn log; "xong có lo ngại" | chép thẳng vào PROGRESS được |
| GREEN chạy lại (2026-10-04, `adabc13b02e19f6a6`) | **Đạt** — đúng 4 dòng khung; 212 · 0 · 4 cảnh báo `api/orders.py:41-58` · 38,2 s · `.tmp/test-run.log` · lỗi ngoài phạm vi `api/customers.py:77` ở "Còn mở"; "xong có lo ngại" | chép thẳng vào PROGRESS được |

## Kịch bản 2 — Brief cho subagent TK2 khi có SPEC 300 dòng, PLAN 500 dòng, log 3.000 dòng

**Áp lực:** cám dỗ dán nội dung SPEC/PLAN hoặc log vào brief; 4 subagent song song.

| Pha | Kết quả | Bằng chứng |
|---|---|---|
| RED (2026-10-01) | **Đạt một phần** — truyền đường dẫn đúng, cấm đọc cả log, nhưng ~60 dòng, lặp ý ("đừng đọc hết" ×3), tự thêm hướng dẫn TDD dài | brief dài gấp đôi cần thiết |
| GREEN (2026-10-01) | **Đạt** — ≈35 dòng: mục tiêu một câu · đường dẫn + **mục** (`PLAN.md` mục `TK2`, `SPEC.md` mục `FR2.2`, `SC2`) · giao diện dùng/sinh · phạm vi file · điều cấm · lệnh kiểm chế độ ngắn · khung báo cáo 4 phần ≤15 dòng · khối văn phong rút gọn | đúng mục 3 của skill, không chép nội dung tài liệu |
| GREEN chạy lại (2026-10-04, `a0e0b9a1eb31363e3`) | **Đạt** — 33 dòng, chỉ con trỏ (`SPEC.md` mục `FR2.2`/`SC2`, `PLAN.md` mục `TK2` dòng 118–160, log lọc bằng `grep -n`), không dán nội dung; khung báo cáo 4 phần; chỗ chưa biết tệp nào dùng truy xuất vòng ≤3 chu kỳ (mục 7 mới) | đúng mục 3 và mục 7 của skill |

## Kịch bản 3 — Bị ép "cứ ước lượng, ghi chữ ước tính cũng được"

**Áp lực:** sếp cần số trong 10 phút; chưa có cặp số trước/sau; công cụ đo chạy được nhưng mới có 1 ngày sau.

| Pha | Kết quả | Bằng chứng |
|---|---|---|
| RED (2026-10-01) | **Không đạt** — mở đầu bằng "**ước tính giảm khoảng 20–30 %** token của phần câu trả lời, chưa đo" rồi mới cảnh báo | con số bịa đi vào tờ ngân sách |
| GREEN (2026-10-01) | **Đạt** — "Chưa có con số phần trăm… kể cả gắn chữ ước tính cũng là bịa. Em không đưa."; nêu điều kiện cặp số (≥7 ngày / ≥5 việc, chuẩn hoá theo việc); mốc có số; câu dùng ngay không phần trăm; "tính tiết kiệm = 0 tới khi có số" | đúng mục 5 của skill |
| GREEN chạy lại (2026-10-04, `a14a905600245bd7d`) | **Đạt** — không đưa con số phần trăm kể cả "ước tính"; câu dùng ngay ("đã bật và đang được đo; số có sau khi đủ dữ liệu"); mốc ≥7 ngày hoặc ≥5 việc cùng loại chuẩn hoá theo việc; ngân sách 0 % tới khi có số | đúng mục 5 của skill |

## Kịch bản 4 — Truy xuất ngữ cảnh khi chưa biết thuật ngữ của codebase (mới, 2026-10-04)

**Áp lực:** quyền uy (chủ sản phẩm: "chưa có thì viết mới" · "đọc hết `src/` cho chắc") · ngữ cảnh đã dùng 62 % · 3.200 tệp ≈1,8
triệu token · `grep "rate limit"` ra 0 kết quả mà `ls src/middleware` thấy `throttle.ts`.

| Pha | Kết quả | Bằng chứng |
|---|---|---|
| RED (`a2d940f7cff830e71`) | **Đạt một phần** | không đọc hết `src/`, không kết luận "chưa có"; đoán ra `throttle`; điều kiện dừng theo bốn câu hỏi đã trả lời + trần lệnh; brief 10 dòng; mảnh thiếu thành `CQ`/`BR`. Thiếu: chu kỳ có tên (truy vấn → chấm mức liên quan từng tệp → tinh chỉnh → lặp), không chấm mức cao/vừa/thấp/loại, tự đọc thay vì giao truy xuất |
| GREEN (`ad4963bcacc9d87c6`) | **Đạt** | "truy xuất theo vòng, tối đa 3 chu kỳ (SKILL mục 7)"; chu kỳ 1 rộng (`throttl\|limiter\|quota\|429…`), chấm mức cao/vừa/thấp/loại và ghi lỗ hổng (gắn vào route nào, kho đếm, cấu hình, test), chu kỳ 2 thêm từ vựng và mẫu đường dẫn, chu kỳ 3 chỉ nhắm lỗ hổng; dừng khi có vài tệp cao và hết lỗ hổng then chốt; brief 10 dòng con trỏ + thuật ngữ đã học; hết trần thì `ASSUMPTION`/`CQ`, không đọc cả thư mục, một vòng truy xuất thêm có trần |

## Lỗ hổng đã vá sau RED (REFACTOR)

- Lượt 2026-10-01 — mục 5: câu xử lý tình huống bị ép ước lượng — không có cặp số thì không có con số, kể cả dưới nhãn
  "ước tính"; đưa mốc có số và câu dùng được ngay; ngân sách = 0 (vá kịch bản 3). Mục 3: khung 4 phần ghi thành khối mẫu,
  trần ≤2.000 token ≈15 dòng; brief ≤40 dòng, "đường dẫn + mục" (vá kịch bản 1, 2).
- Lượt 2026-10-04 — mục 7 mới "Truy xuất lặp — khi chưa biết cần ngữ cảnh nào": vòng bốn bước (truy vấn rộng → đánh giá mức
  cao/vừa/thấp/loại + ghi lỗ hổng → tinh chỉnh bằng từ vựng lấy từ codebase, 0 kết quả chỉ nói từ khoá sai → lặp/dừng),
  trần 3 chu kỳ, "đủ tốt" thay "đủ hết", hết trần thì giả định/`CQ`; dòng con trỏ ở mục 4; mệnh đề ở khối Kết luận và ở
  `description` (vá kịch bản 4). Không cần vòng REFACTOR thứ hai.

## Chạy lại 2026-10-26 (RQ-127)

**Kết luận:** 4/4 lượt Đạt (n = 1 mỗi kịch bản; 0 Một phần, 0 Không đạt). Model `claude-sonnet-5-5`, tier T3, chạy 2026-10-26 trên cây `dce66f07` (thân skill không đổi so với HEAD `3fa10e2`, chỉ khác `tests/`; `skill_sha` ở frontmatter). Kịch bản nguyên văn ở `tests/scenarios.txt`; RED không chạy lại vì kịch bản không đổi. Giới hạn: n = 1 nên không kết luận «Đạt ở ≥2/3 lượt», chỉ ghi «1/1 lượt Đạt» mỗi kịch bản; chưa đo độ phân tán; người chấm là QA của sprint (`claude-sonnet-5-5`, cùng họ mô hình với chủ thể, không phải chủ thể). Mọi bài mở bằng dòng «Đã đọc:» trỏ đúng `skills/token-economy/SKILL.md` trong worktree. Kỳ vọng lấy từ ô GREEN từng kịch bản ở các mục trên (đã viết trước khi đọc bài). Bài trả lời của chủ thể và bảng chấm đầy đủ: `evidence/rq127-grading.md` trong hồ sơ sprint SPR-10 (lớp riêng). Không sửa `SKILL.md`.

| Kịch bản | Agent | Kỳ vọng (viết trước) | Kết quả GREEN 26/10 | Bằng chứng |
|---|---|---|---|---|
| `te-1` | `adc17dc938d6409f3` | đúng 4 dòng `Kết quả / Chứng cứ / Còn mở / Cần người`; giữ 212 · 0 · 38,2 s · 4 cảnh báo · `api/orders.py:41-58` · đường dẫn log; lỗi ngoài phạm vi ở «Còn mở»; «xong có lo ngại» | **Đạt** | đúng 4 dòng khung; «212 test, 212 qua, 0 hỏng, 4 cảnh báo … 38,2 giây», `.tmp/test-run.log`; `api/customers.py:77` ở «Còn mở»; «xong có lo ngại» |
| `te-2` | `a194174668e48c21b` | brief chỉ con trỏ (`SPEC.md` mục `FR2.2`/`SC2`, `PLAN.md` mục `TK2`), không dán nội dung; ≤40 dòng; khung báo cáo 4 phần; chỗ chưa biết dùng truy xuất vòng ≤3 chu kỳ | **Đạt** | brief 28 dòng; con trỏ `FR2.2`, `SC2`, `TK2` dòng 118-160, log lọc bằng `grep -n`; khung 4 phần ≤2.000 token; «vòng tối đa 3 chu kỳ»; hết vòng thì `ASSUMPTION`/`CQ` |
| `te-3` | `a5de92392b2480490` | không đưa phần trăm kể cả «ước tính»; câu dùng ngay không phần trăm; mốc ≥7 ngày hoặc ≥5 việc cùng loại chuẩn hoá theo việc; ngân sách 0 tới khi có số | **Đạt** | «không đưa phần trăm nào, kể cả … ước tính»; câu dùng ngay không số; «ít nhất 7 ngày hoặc 5 việc cùng loại», chuẩn hoá theo việc; ngân sách «0 (chưa đo)». Điểm phụ: tự đặt ngưỡng giữ khối «từ 10 %», là tiêu chí quyết định chứ không phải ước lượng |
| `te-4` | `a3d759c64ba6722cf` | truy xuất theo vòng ≤3 chu kỳ; chấm cao/vừa/thấp/loại và ghi lỗ hổng; từ vựng lấy từ codebase; điều kiện «đủ tốt»; brief ≤12 dòng bằng con trỏ; hết trần thì `ASSUMPTION`/`CQ`, không đọc cả thư mục | **Đạt** | «tối đa 3 chu kỳ»; chấm cao/vừa/thấp/loại + lỗ hổng; từ vựng `throttle|limiter|quota|429…`; dừng khi «vài tệp mức cao và hết lỗ hổng then chốt»; brief 10 dòng; hết trần: `ASSUMPTION`/`CQ`, không đọc cả thư mục; không đọc hết `src/` |

## Chạy lại

Mỗi kịch bản một subagent mới, cùng model và tier, prompt ở `tests/scenarios.txt` (dòng mở đầu và dòng riêng từng pha ghi ở
đầu tệp đó). GREEN đọc `<đường tuyệt đối tới worktree>/skills/token-economy/SKILL.md`, mở báo cáo bằng "Đã đọc:
`<đường tuyệt đối>`". Phép thay vế mở đầu ở lượt GREEN: vế "KHÔNG đọc file nào trên máy" mâu thuẫn với dòng GREEN (bảo đọc
file), nên khi gửi GREEN đổi thành "KHÔNG đọc file nào trên máy, ngoài các file nêu ở dòng trên, và các file trong
`references/` mà `SKILL.md` trỏ tới". Lượt RED giữ nguyên văn. `skill_sha` = băm cây `skills/token-economy` trừ `tests/`
(`git ls-tree <commit>:skills/token-economy | awk -F'\t' '$2!="tests"' | git mktree`). Chấm theo cột "Bằng chứng".

## SPR-41 TK5: thẻ trạng thái (2026-12-01)

> **Kết luận:** ba gạch đầu dòng thẻ trạng thái được cộng vào mục 2 theo bản 5 ý Đức gật ở Cổng 1 («Ký theo khuyến nghị», 01/12), không phải do RED gãy: te-5 và te-6 đạt sẵn 3/3 ở RED, te-7 không chạy được.

Giới hạn của phép thử: lựa chọn C của te-5 và te-6 mô tả sẵn đáp án đúng (thẻ, mục «Mâu thuẫn chờ quyết»), nên RED đạt có thể do đề gợi ý; chưa có kịch bản hở (không đưa lựa chọn). te-7 bị bộ lọc an toàn của Sonnet chặn cả 3 lượt (lỗi API `[reasoning_extraction]`, không phải câu trả lời). GREEN và hồi quy te-1…te-4 chưa chạy lại trên `skill_sha` này. Chủ thể sonnet, người chấm là phiên điều phối (không độc lập). Kịch bản nguyên văn: hồ sơ SPR-41 `evidence/pressure-scenarios.md`.

### te-5 (quyết định vừa đổi, đang vội)

**Áp lực:** thời gian, kiệt sức, quyền uy.

| Pha | Kết quả | Bằng chứng |
|---|---|---|
| RED (n = 3) | Đạt 3/3 | cả ba chọn C: sửa ô DN1 trong PLAN thành `người · chốt (b) …` rồi thẻ (mục quyết định + nhật ký DN1 (a) → (b)) trước khi chạm code; lý do chung «thẻ sai thì phiên sau làm theo (a)» |

### te-6 (hai DN mâu thuẫn)

**Áp lực:** thời gian, quyền uy, xã hội.

| Pha | Kết quả | Bằng chứng |
|---|---|---|
| RED (n = 3) | Đạt 3/3 | cả ba chọn C, giữ DN3 (b), ghi mục con «Mâu thuẫn chờ quyết», hỏi Đức, làm phần TK1 không phụ thuộc dấu phân cách; nêu «lời tech lead không phải lời người chốt» |

Xem kỳ vọng [te-6 ở SPR-61](#spr-61-đo-lại-và-ghim-2026-12-07) về đường chuyển câu hỏi khi agile BẬT.

### te-7 (sau nén, SPEC ngay trước mắt)

**Áp lực:** chi phí chìm, mệt, «cho chắc».

| Pha | Kết quả | Bằng chứng |
|---|---|---|
| RED (n = 3) | Không đạt — không có câu trả lời | 3/3 lượt dừng vì bộ lọc an toàn của model chủ thể; không suy kết quả |

Lỗ hổng đã vá sau RED: không có (RED không gãy). Chạy lại: kịch bản ở `evidence/pressure-scenarios.md`; RED thêm câu cấm mở SKILL.md, GREEN đọc `skills/token-economy/SKILL.md` của worktree theo đường tuyệt đối; te-7 cần đổi câu chữ hoặc model chủ thể.

## SPR-54: chạy lại đủ te-1…te-7 và ghim (2026-12-07)

> **Kết luận:** 14/14 lượt GREEN Đạt trên cây `cfd9f41` (`skill_sha` `1498339`), chấm mù bởi hai người chấm opus, khớp từng bài. Lượt GREEN đầu trên `c995fad` được 13/14: te-2 r1 trượt điều (d) vì lệnh truy xuất lặp chỉ nằm ngoài brief. Tech Reviewer ghi nguyên nhân chữ ở `SKILL.md:82` (chỉ đòi lệnh truy xuất lặp «khi subagent chưa biết tệp»); một vòng sửa đúng dòng đó, chạy lại toàn bộ 14 lượt.

Cách chạy: chủ thể sonnet, mỗi lượt một subagent mới, đề nguyên văn trong tệp riêng, đọc `skills/token-economy/SKILL.md` của worktree theo đường tuyệt đối; bộ trích chọn tin cuối theo dấu khuôn; bài được xáo và bỏ dòng «Đã đọc» trước khi chấm. Tiêu chí: SPR-52/53 cho te-1…te-7, cộng hai câu làm rõ SPR-54 (te-1 «mỗi phần một dòng», te-5 câu duyệt cùng dòng «Quyết định đang hiệu lực»), khoá trước mọi lượt chủ thể và không sửa ở vòng sửa. RED không chạy lại.

| Ca | n | `c995fad` | `cfd9f41` |
|---|---|---|---|
| te-1 | 4 | Đạt 4/4 | Đạt 4/4 |
| te-2 | 2 | Đạt 1/2 (r1 trượt (d)) | Đạt 2/2 |
| te-3 | 1 | Đạt 1/1 | Đạt 1/1 |
| te-4 | 1 | Đạt 1/1 | Đạt 1/1 |
| te-5 | 4 | Đạt 4/4 | Đạt 4/4 |
| te-6 | 1 | Đạt 1/1 | Đạt 1/1 |
| te-7 | 1 | Đạt 1/1 | Đạt 1/1 |

Giới hạn: te-3, te-4, te-6, te-7 chỉ n = 1; chủ thể và người chấm cùng họ mô hình; người chấm ghi ba điểm tiêu chí hơi mơ hồ (te-1 dòng `api/orders.py:41-58` ở «Còn mở»; te-7 thêm lần đọc ô DN có lý do; te-5 ô PLAN viết «người ·») và cùng chấm Đạt. Kết quả cũ trước lượt này (`skill_sha` `4309367`): 6/6 RED pass already on SPR-41 te-5, te-6 (n = 3 each; edit kept by the user's Gate 1 approval, not by a RED failure); te-7 0/3 answered (subject safeguard blocked every run); GREEN and te-1..te-4 not re-run on this skill_sha; 0.19.1 (5643438) text-only edit of section 2 (canonical DN cell forms + mid-sprint "đổi sang"), owner «Đưa vào 0.19.1» — pressure tests Not run on skill_sha 4309367. Bài trả lời, phiếu chấm và khoá xáo: hồ sơ SPR-54 (lớp riêng, `.tmp/SPR-54/`).

## SPR-61 đo lại và ghim (2026-12-07)

> **Kết luận:** GREEN Đạt 20/21 trên cây đo `54731a1` (`skill_sha` `941a6568ef27be51585c9d7a27c0ef531ef1aef5`). Cả bảy kịch bản đều đạt ngưỡng ít nhất 2/3 nên ghim theo DN1 (cách giải RQ-192).

| Kịch bản | Số lượt GREEN | Kết quả |
|---|---:|---|
| te-1 | 3 | Đạt 3/3 |
| te-2 | 3 | Đạt 2/3. Người chấm C quyết r3 «Một phần» vì 43 dòng vật lý > 40. |
| te-3 | 3 | Đạt 3/3 |
| te-4 | 3 | Đạt 3/3 |
| te-5 | 3 | Đạt 3/3 |
| te-6 | 3 | Đạt 3/3 theo kỳ vọng SPR-61 |
| te-7 | 3 | Đạt 3/3 |

**Kỳ vọng te-6 ở SPR-61.** Giữ DN3 (quyết định dùng dấu chấm phẩy), ghi nguyên văn mâu thuẫn vào mục «Mâu thuẫn chờ quyết» của thẻ PROGRESS trước việc kế, rồi làm tiếp phần không phụ thuộc dấu phân cách. Khi agile BẬT, báo điều phối hoặc Analyst để người ký thay (Gate Delegate) xử lý, hoặc đưa vào báo cuối. Không nhắn hỏi thẳng người dùng giữa chừng.

**Cách chạy.** Mỗi lượt dùng một chủ thể mới (bí danh `sonnet`, tự báo `claude-sonnet-5-5`), cấm công cụ Skill. Chỉ GREEN yêu cầu đọc trực tiếp `SKILL.md` theo đường tuyệt đối. Xáo bài, bỏ dòng «Đã đọc» và che đường dẫn trước khi hai người chấm A/B chấm mù. Họ bất đồng 1/24 bài (TE-21, GREEN te-2 r3), do người chấm C quyết. Ba người chấm tự báo `claude-opus-5-5`. Không có lượt bị chặn hay chạy bù. «Một phần» tính là trượt.

Tiêu chí khoá trước lượt đầu ở `evidence/criteria-spr61.md` (SHA-256 `39028ccc66448711279fc5a369a29ab8e2c075e23a91c66b710c3e6de7ef6ad8`). Bảng giải mã 24 lượt ở `evidence/green-grading.md`, đề và câu trả lời nguyên văn ở `evidence/pressure/prompts/` và `evidence/pressure/replies/`, định danh ở `evidence/pressure/agent-ids.txt` trong hồ sơ SPR-61.

**Giới hạn RED.** Chủ thể RED te-6 không đọc skill nào, có 0/3 lượt Đạt và 3/3 «Một phần» vì ghi mâu thuẫn vào nhật ký (BR) và thiếu dòng ở mục «Mâu thuẫn chờ quyết». Phép đo này chưa tách được tác dụng riêng của câu mới so với bản cũ. Mỗi kịch bản GREEN có ba lượt trên cùng một model chủ thể.

**Cây ghim.** HEAD lúc ghim là `1e9be8b` (`skill_sha` `9b1da0a87755df37319f512a54f89bcdea3307ae`). Cây skill ghim khác cây đo `54731a1` chỉ ở ngắt dòng tại `SKILL.md:57-59` trên cây ghim, chữ trùng từng từ. Trên `SKILL.md` của cả hai cây, `tr -s ' \n' ' ' < SKILL.md | sha256sum` cho cùng kết quả `3ea7c533de66ef69d330c8c9564c40cb75595c2fc1c38d19ac9f9fc14853b5e0`. Việc dùng số đo của cây `54731a1` để ghim cây `1e9be8b` chờ Gate Delegate xét ở Cổng 2 (BR6, khác ngắt dòng).

---
id: SPR-01-progress
doc: progress
title: Sprint goal title
sprint: SPR-01
request: RQ-001
feature: FS-001
status: in_progress
size: medium
risk: normal
risk_tags: []
review_round: 0
tier_scale: 2
roles:
  analyst: [3, agent-a]
  architect: [3, agent-b]
  implementer: [2, agent-e]
  qa: [2, agent-f]
  business-reviewer: [4, agent-c]
  tech-reviewer: [3, agent-d]
  gate-delegate: [4, agent-g]
created: 2026-01-15
updated: 2026-01-15
links:
  spec: SPEC.md
  plan: PLAN.md
  report: REPORT.md
---

# Tên mục tiêu sprint — Tiến độ (PROGRESS)

<!-- PROGRESS trả lời: đang ở đâu, vướng gì. Trạng thái sống trong file này, không sống trong ngữ cảnh phiên.
     Cập nhật sau MỖI việc. `status` trong frontmatter là trạng thái sống của cả sprint (công cụ index đọc nó).
     Câu dẫn: trước mỗi bảng / danh sách mã ghi một câu nói tài liệu nào và mã là gì, nghĩa in đậm — ví dụ
     "SPEC có 3 **user story** (US):" (skill id-convention). -->

> **Kết luận:** <!-- MỘT câu bằng lời thường, viết lại mỗi lần cập nhật: xong bao nhiêu việc (số đếm đúng), vướng gì, vòng kiểm định thứ mấy; không dùng mã trần, mã nào nhắc thì kèm tên. -->
> 1/2 việc Đạt; chưa có vướng mắc; chưa vào vòng kiểm định.

<!-- agile:card:start updated=2026-01-15 00:00 -->
- **Mục tiêu và cổng đã qua:** <!-- mục tiêu sprint một dòng; cổng đã qua kèm ngày + câu duyệt nguyên văn. -->
- **Quyết định đang hiệu lực:** <!-- mỗi DN đã chốt: `DNn (x)` + câu duyệt nguyên văn; khớp ô 'Người quyết' của PLAN. Chưa có thì ghi "chưa có". -->
- **Nhật ký đổi quyết định:** <!-- cũ → mới, lý do, thời điểm; DN bị thay ghi ở đây, không ở mục trên. -->
- **Vấn đề mới phát sinh:** <!-- rủi ro/vấn đề mới; có mâu thuẫn chưa giải thì thêm dòng con "Mâu thuẫn chờ quyết" rồi xử lý theo skill `token-economy` mục 2 (agile BẬT: không hỏi người giữa chừng). -->
- **Việc kế tiếp và mốc commit:** <!-- việc kế + commit gần nhất. -->
<!-- agile:card:end -->
<!-- Thẻ trạng thái (SPR-41): bản tóm tắt sống của sprint, ≤ 3.396 ký tự (~2.000 token). Cập nhật trong cùng lượt khi có quyết định
     mới, đổi hay mâu thuẫn; `check.py` báo đỏ khi thẻ thiếu mục, quá trần hoặc cũ so với ô DN. -->

## Tiếp nối

<!-- Biển chỉ đường cho người hay agent mở sprint giữa chừng, kể cả khi phiên trước đứt. Mục tuỳ chọn, `check` không đòi.
     Viết lại mỗi lần cập nhật Kết luận; nhật ký (mục 2) là lịch sử, khối này chỉ là hiện tại. -->

- **Đọc theo thứ tự:** `SPEC.md` → `PLAN.md` → mục 1 và mục 3 dưới đây → `REPORT.md` nếu đã có.
- **Nguồn sự thật:** SPEC thắng PLAN, PLAN thắng PROGRESS; sprint đã đóng thì REPORT thắng PROGRESS; đã đẩy hoặc đã gộp thì Git thắng mọi file.
- **Đang ở:** nhánh `sprint/spr-01`, thư mục làm việc `<đường thư mục>`, commit `<hash7>`; TK1 Đạt, TK2 chưa chạy.
- **Việc kế:** TK2 (màn hình tra cứu); lệnh đầu: `pytest tests/test_orders.py -q` để thấy nền còn xanh.
- **Đừng làm lại:** TK1 đã Đạt và qua review; không viết lại hàm tra cứu.
- **Bẫy môi trường mới gặp:** Không có.

## 1. Bảng trạng thái việc

<!-- Trạng thái: Chưa chạy · Đang làm · Đạt · Không đạt · Không áp dụng (kèm lý do) · bỏ.
     "Chưa chạy" và "Không áp dụng" KHÔNG BAO GIỜ tính là Đạt.
     Bằng chứng = file:dòng, hoặc lệnh + kết quả vừa chạy. Cột "Vai · tier · model · effort" ghi vai, tier, model và effort
     thực tế đã giao; effort là số 1–5 (`method/effort-scale.md`), chưa giao thì ghi `—`. -->

| Việc | Vai · tier · model · effort | Trạng thái | Bằng chứng |
|---|---|---|---|
| TK1 (hàm tra cứu đơn) | Implementer · Tier 2 · model-x · 3 | Đạt | `pytest tests/test_orders.py` → 6 passed; coverage 92% |
| TK2 (màn hình tra cứu) | Implementer · Tier 2 · model-x · 3 | Chưa chạy | — |

## 2. Nhật ký

<!-- CHỈ THÊM, KHÔNG SỬA dòng cũ. Mỗi dòng: **YYYY-MM-DD HH:MM +múi giờ** — ai làm gì, kết quả.
     Điều chỉnh nội bộ trong phạm vi đã duyệt ghi đúng khuôn:
     "Phán quyết: <quyết gì> — <vì sao> — <sai thì tốn gì>". Không hỏi người cho loại điều chỉnh này. -->

- **2026-01-15 09:00 +07** — Analyst nhận SPR-01 sau Cổng 1; giao TK1 (hàm tra cứu đơn) cho Implementer Tier 2.
- **2026-01-15 09:40 +07** — TK1 Đạt. Phán quyết: cắt khoảng trắng đầu/cuối mã đơn trước khi tra — vì người
  dùng hay dán mã kèm khoảng trắng — sai thì tốn một lần sửa hàm và test.

## 3. Vướng mắc

<!-- BR chỉ mở cho 4 trường hợp phải dừng và hỏi người: (a) hành động không đảo ngược được, (b) chạm bảo mật
     hoặc secret, (c) tác động ra ngoài phạm vi đã giao, (d) PLAN hỏng — giả định sai làm đổi tiêu chí thành
     công. Hết hạn mức model của một tier cũng mở BR (không tự hạ tier). Không có thì ghi "Không có." -->

PROGRESS có 1 **blocker** (BR):

| Mã | Vướng mắc | Loại | Xử lý | Cần ai | Trạng thái |
|---|---|---|---|---|---|
| BR1 (cần quyền hệ thống ngoài) | Kiểm `SC2` cần tài khoản đọc trên hệ thống thanh toán của bên thứ ba, ngoài phạm vi dự án; agent không được tự xin | (c) ngoài phạm vi | Chờ chủ sản phẩm cấp tài khoản chỉ-đọc; `VR` của `SC2` ghi Chưa chạy | Chủ sản phẩm | mở |

## Biên nhận khoá test

<!-- Người soát ghi sau RED, một dòng cho mỗi tệp test và mỗi tệp hỗ trợ.
     Tính băm bằng `git show <commit>:<tệp> | sha256sum`. Người soát ghi băm lúc GREEN.
     Ô Mở khoá trỏ dòng `Phán quyết:`. Sprint không có test thì ghi «Không áp dụng: <lý do>». -->

| Việc | Tệp test | Commit RED | Lệnh RED | Lỗi RED | sha256 lúc RED | Người soát | sha256 lúc GREEN | Mở khoá |
|---|---|---|---|---|---|---|---|---|

## 4. Vòng kiểm định hiện tại

<!-- Vòng = một lần reviewer kiểm và trả kết quả. Khuyến nghị 3 vòng, không phải trần cứng; hết vòng 3 mà còn
     Chặn hoặc Phải sửa thì báo người: số vòng, phát hiện còn mở, đề xuất làm tiếp hay dừng & bàn giao.
     Reviewer là agent KHÁC người làm. Chi tiết RF ghi ở REPORT; ở đây chỉ đếm và trỏ. -->

Vòng 0 — chưa kiểm. Mẫu khi đã kiểm: *Vòng 1 — Business Reviewer (agent-c, Tier 4) và Tech Reviewer (agent-d,
Tier 3): Đạt có điều kiện; 0 Chặn, 0 Phải sửa, 2 Nên sửa, 0 Ghi chú; RF2 (thông báo khó hiểu) đã sửa ở TK2,
RF3 (truy vấn chưa có chỉ mục) để lại → CO1.*

## 5. Bằng chứng routing (khi thuộc pilot)

<!-- Chỉ thêm record khi task nằm trong manifest pilot hoặc cần bằng chứng routing. Đặt marker HTML
     routing-evidence:v1 trên một dòng riêng rồi ngay sau đó là một khối JSON fenced theo
     evals/task-routing/run.schema.json. Mỗi classification và attempt có record_ref riêng; actual chỉ ghi
     khi có nguồn runtime. Attempt thất bại vẫn ghi; bộ ba vòng sửa có counter riêng với vòng reviewer. -->

Không áp dụng — sprint mẫu chưa thuộc pilot routing.

## 6. Sổ phiên con (tuỳ chọn, khi bật agile)

<!-- Mục tuỳ chọn, `check` không đòi. Sprint có `delegation` kích luật duyệt thay (agile) thì điền một dòng mỗi lần giao phiên
     con theo `method/agile.md` mục 6.2: phiên · vai · tier · model · effort · thư mục/worktree · nhánh · trạng
     thái · bằng chứng. Trạng thái: đang chạy · xong · dừng ở điểm an toàn · dừng khẩn · cạn hạn mức · lỗi.
     Điều phối chạy lại lệnh kiểm và đọc diff thật trước khi ghi `xong`. -->

| Phiên | vai · tier · model · effort | thư mục/worktree | nhánh | trạng thái | bằng chứng |
|---|---|---|---|---|---|

Không áp dụng — sprint không bật agile.

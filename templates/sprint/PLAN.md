---
id: SPR-01-plan
doc: plan
title: Sprint goal title
sprint: SPR-01
request: RQ-001
feature: FS-001
status: draft
size: medium
risk: normal
risk_tags: []
tier_scale: 2
gate_1: pending
gate_1_at: null
gate_1_quote: null
roles:
  architect: [3, agent-b]
  tech-reviewer: [3, agent-d]
  gate-delegate: [4, agent-g]
created: 2026-01-15
updated: 2026-01-15
links:
  spec: SPEC.md
  progress: PROGRESS.md
  report: REPORT.md
---

# Tên mục tiêu sprint — Kế hoạch (PLAN)

<!-- PLAN trả lời: làm thế nào, ai làm, kiểm ra sao. Mọi TK trỏ ít nhất một FR hoặc SC của SPEC.
     Nhắc chéo trong cùng sprint: `TK2 → FR1.1`; sang tài liệu khác: `FS-001/FR1.1`.
     Câu dẫn: trước mỗi bảng / danh sách mã ghi một câu nói tài liệu nào và mã là gì, nghĩa in đậm — ví dụ
     "SPEC có 3 **user story** (US):" (skill id-convention). -->

> **Kết luận:** <!-- MỘT câu: cách làm chính + số việc + điều cần người quyết (nếu có). Một câu cho người đọc nắm ý chính; mục tóm tắt bên dưới là cho người không chuyên. -->
> Thêm một điểm tra cứu đơn hàng chỉ-đọc qua 2 việc; không có quyết định nào cần người ngoài Cổng 1.

## Tóm tắt cho người không chuyên

<!-- 3–5 câu cho người không chuyên: việc gì · vì sao · ảnh hưởng · rủi ro · cần anh làm/quyết gì; mã kèm tên, viết tắt có nghĩa ở lần đầu. -->

## Mục tiêu

<!-- Ba dòng nhãn bắt buộc (luật plan-goal-block): mục tiêu sprint; kết quả và khi nào xong — trỏ SC; rủi ro cụ thể — trỏ RK. -->

- **Mục tiêu sprint:** Cho nhân viên bán hàng tra trạng thái đơn trong một bước.
- **Kết quả mong muốn / xong khi:** SC1 (tra nhanh) của SPEC đạt.
- **Rủi ro cần chú ý:** mã đơn cũ lẫn chữ hoa và chữ thường làm tra hụt — RK1 (tra hụt do hoa thường).

## Kiến trúc

<!-- Thành phần nào đổi, luồng dữ liệu, hợp đồng giữa các phần. Quyết định kiến trúc lâu dài → ADR riêng
     theo đường dẫn ADR của cấu hình dự án, ở đây chỉ trỏ tới. -->

- Thêm hàm tra cứu ở lớp dịch vụ; giao diện gọi hàm đó; không đổi lược đồ dữ liệu.

## Ràng buộc chung

<!-- Luật áp cho MỌI việc trong plan: quyết định đã chốt, giới hạn kỹ thuật, điều cấm. Chép nguyên, không
     diễn giải lại. Implementer đọc mục này trước mọi TK.
     Gồm nguyên văn mục 1.1 của SPEC; ô Môi trường thực thi dưới đây nói nơi và cách chạy. -->

- Chỉ đọc dữ liệu đơn; không thêm thao tác ghi.
- Coverage dòng ≥80% cho code mới và code được sửa (hoặc ngưỡng của cấu hình dự án).
- Nếu sprint tham gia pilot routing: khóa manifest áp dụng, policy/criteria version và nguồn sáu trục trước
  dispatch. Quyết định của chủ về model hoặc effort được ghi theo từng field và scope; thiếu bằng chứng thì
  để unknown có lý do, không gán 0 hay tự suy actual.
- **Môi trường thực thi:** <!-- điền cho mọi sprint từ cỡ vừa; cỡ nhỏ ghi một dòng. Không nhắc tên công cụ của một nền tảng -->
  - Thư mục hoặc repo được ghi: `orders/`, `tests/` (kể cả repo hồ sơ khác repo mã, nếu có).
  - Thứ không được đụng: lược đồ dữ liệu, thư mục `deploy/`, file cấu hình môi trường thật.
  - Bước ngoài sandbox (mạng · thiết bị · máy thật) và ai chạy: Không có.
  - Người thực thi có nạp bộ skill này không: có; nếu không nạp, brief phải chép khối kiểm cố định.
  - Bẫy shell và hệ điều hành: Không có. <!-- ví dụ: dấu nháy kép bị hỏng khi qua một vỏ lệnh; hệ file không phân biệt hoa thường -->
  - Lệnh chứng minh chạy đúng mã: `git rev-parse HEAD`, rồi `python -c "import orders; print(orders.__file__)"` in đường dưới thư mục làm việc.

## File luật và file sàn cứng sẽ chạm

<!-- Bảng (file, ★ = sàn cứng · vùng/dòng · sửa gì và ảnh hưởng · việc `TK`) cho mọi file luật hoặc file sàn cứng (`method/agile.md`, `hooks/hooks.json`, guard của hook…) PLAN sẽ sửa. Có file sàn cứng thì cổng đi **người**, không duyệt thay (luật `gate-route-floor`). Không chạm thì ghi "Không có." -->

Không có.

## Trọng tâm review

<!-- TỐI ĐA 5 điểm dễ hỏng mà chưa việc nào kiểm trực tiếp — reviewer soi kỹ nhất ở đây. -->

1. **Lộ dữ liệu khi mã sai:** thông báo lỗi không được tiết lộ đơn nào tồn tại.

## Việc

<!-- Mỗi TK đủ 11 ô (skill writing-plan mục 4): tiêu đề trỏ FR/SC · Vai (+ tier, effort) · Đầu vào · File · Giao diện · hành vi từng nhánh · chữ dự thảo · Bước · Cách kiểm · commit · Hoàn tác + bằng chứng; hai việc mẫu dưới viết rút gọn.
     Số TK = thứ tự làm: Đầu vào chỉ trỏ TK số nhỏ hơn (luật task-order); việc độc lập ghi "chạy cùng được với TKk".
     Trước Cổng 1 được đánh số lại; sau Cổng 1 việc chèn viết TKn.m, việc bỏ giữ mã, ghi trạng thái bỏ. -->

PLAN có 2 **task** (TK):

### TK1 — Hàm tra cứu đơn (→ FR1.1, FR1.2)

- **Vai:** Implementer · Tier 2 thực thi; QA · Tier 2 vặt & kiểm thử chạy test.
- **Đầu vào:** SPEC mục 3. **Đầu ra:** hàm tra cứu + test.
- **Giao diện (interfaces):** `find_order(code: str) -> OrderStatus | None`; trả `None` khi không tìm thấy.
- **Cách kiểm:** `pytest tests/test_orders.py` xanh; coverage dòng ≥80%.
- **Cổng:** nội bộ.
- **Hoàn tác:** `git revert` commit của việc.

### TK2 — Màn hình tra cứu (→ FR1.1, SC1)

- **Vai:** Implementer · Tier 2 thực thi.
- **Đầu vào:** TK1 (hàm tra cứu đơn). **Đầu ra:** màn hình + test giao diện.
- **Giao diện (interfaces):** ô nhập mã đơn → gọi `find_order` → hiện trạng thái hoặc "không tìm thấy".
- **Cách kiểm:** kịch bản FR1.1, FR1.2 chạy trên trình duyệt; ảnh chụp làm bằng chứng.
- **Cổng:** nội bộ.
- **Hoàn tác:** `git revert`.

## Sau Cổng 2

<!-- Mục tuỳ chọn, `check` không đòi: chỉ giữ khi sprint có bước ghi thật sau Cổng 2 (đẩy nhánh, di chuyển dữ liệu, đổi cấu hình
     đang chạy, cài bản). Không có dấu hiệu đó thì xoá cả mục. -->

- **Điều kiện vào:** Cổng 2 Đạt; cây làm việc sạch; sao lưu đã có.
- **Điểm lùi:** commit hoặc nhánh sao lưu `backup/<ngày-giờ>` tạo trước bước ghi thật.
- **Phải dừng khi:** lệnh ghi thoát khác 0, hoặc đầu ra khác bản chạy thử.
- **Bước ghi thật và mã thoát:** `<lệnh>` → mã thoát 0 mong đợi.
- **Smoke sau ghi:** `<lệnh kiểm nhanh>` → kết quả mong đợi.
- **Lùi, và phần không lùi được:** `<lệnh lùi>`; không lùi được: `<việc đã ra ngoài>`.

## Rủi ro

<!-- Mức theo thang chung: Chặn / Phải sửa / Nên sửa / Ghi chú. Rủi ro mức Chặn hoặc Phải sửa phải nêu ở Cổng 1. -->

PLAN có 1 **risk** (RK):

| Mã | Rủi ro | Mức | Giảm thiểu |
|---|---|---|---|
| RK1 (tra hụt do hoa thường) | Dữ liệu cũ lẫn mã đơn chữ hoa và chữ thường nên tra hụt | Nên sửa | Chuẩn hoá mã về chữ hoa trước khi tra |

## Quyết định cần người

<!-- Chỉ những điểm làm đổi đáng kể kết quả. Mỗi DN có lựa chọn, khuyến nghị kèm lý do và **người quyết**: `người` (đổi mục tiêu/phạm vi/tiêu chí, không đảo ngược, tốn tiền hoặc ra ngoài, chạm sàn cứng/secret/xác thực) · `cổng` · `Analyst` (kỹ thuật, đảo ngược được, trong phạm vi đã duyệt, ghi `Phán quyết:`). Không có thì ghi "Không có."
     Ô 'Người quyết · trạng thái' ghi theo dạng chuẩn: `người · mở` · `người · chốt (b) 2026-01-16 «câu duyệt nguyên văn»` ·
     `người · thay bởi DN2`; đổi giữa sprint: `người · đổi sang (c) <ngày> «câu duyệt»`. Ô máy không đọc được chỉ bị báo
     Nên sửa (`card-decision-format`). Chốt, đổi hay thay thì cập nhật thẻ trạng thái đầu PROGRESS trong cùng lượt. -->

PLAN có 1 **decision** (DN) cần người dùng quyết:

| Mã | Câu hỏi | Lựa chọn | Khuyến nghị | Người quyết · trạng thái |
|---|---|---|---|---|
| DN1 (chỉ mục mã đơn) | Thêm chỉ mục cho cột mã đơn ngay sprint này? | (a) có · (b) để sprint sau | (b) — bảng còn nhỏ, chưa cần | người · mở |

## Ước lượng

<!-- Đơn vị: phiên agent (một lượt làm liên tục tới khi compact hoặc bàn giao) và số lần cần hỏi người. -->

| Việc | Phiên agent | Lần hỏi người |
|---|---|---|
| TK1 (hàm tra cứu đơn) | 1 | 0 |
| TK2 (màn hình tra cứu) | 1 | 0 |

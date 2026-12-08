---
id: SPR-01-spec
doc: spec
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
  analyst: [3, agent-a]
  business-reviewer: [4, agent-c]
  gate-delegate: [4, agent-g]
created: 2026-01-15
updated: 2026-01-15
links:
  research: RESEARCH.md
  plan: PLAN.md
  progress: PROGRESS.md
  report: REPORT.md
---

# Tên mục tiêu sprint — Đặc tả (SPEC)

<!-- SPEC trả lời: làm cái gì, cho ai, thế nào là xong. KHÔNG viết cách làm — đó là việc của PLAN.
     Mọi mã xuất hiện lần đầu trong một đoạn phải kèm tên ngắn: `FR2 (xuất báo cáo)`.
     Mức ưu tiên viết bằng chữ: Bắt buộc / Nên có / Có thì tốt / Không làm đợt này.
     Câu dẫn: trước mỗi bảng / danh sách mã ghi một câu nói tài liệu nào và mã là gì, nghĩa in đậm — ví dụ
     "SPEC có 3 **user story** (US):" (skill id-convention). -->

> **Kết luận:** <!-- MỘT câu: sprint làm gì, cho ai, xong khi nào. Một câu cho người đọc nắm ý chính; mục tóm tắt bên dưới là cho người không chuyên. -->
> Sprint SPR-01 cho người dùng tra trạng thái đơn hàng trong một bước; xong khi SC1 (tra nhanh) đạt.

## Tóm tắt cho người không chuyên

<!-- 3–5 câu cho người không chuyên: việc gì · vì sao · ảnh hưởng · rủi ro · cần anh làm/quyết gì; mã kèm tên, viết tắt có nghĩa ở lần đầu. -->

## 1. Bối cảnh

<!-- Vì sao cần làm. 3–6 gạch đầu dòng; số liệu phải có nguồn. Trỏ yêu cầu gốc RQ-NNN và tính năng FS-NNN.
     Việc sửa lỗi, cổng kiểm, hiệu năng: ghi số đo TRƯỚC sprint kèm lệnh đo — đó là bằng chứng gốc để VR so sau. -->

- Yêu cầu gốc: RQ-001 (tra trạng thái đơn hàng). Tính năng chạm tới: FS-001 (tra cứu đơn hàng).
- Hiện trạng: <!-- điều đang sai hoặc đang thiếu, kèm số đo trước sprint + lệnh đo nếu có -->
- **Kế thừa:** Không có. <!-- sprint trước cùng RQ/FS (trỏ REPORT của nó) · quyết định còn hiệu lực · bài học (LN) · nợ mang sang (RQ-NNN); không có thì ghi "Không có." -->

### 1.1 Ràng buộc và lưu ý do người giao

<!-- Chép nguyên văn ô 3 của Brief; PLAN chép mục này vào Ràng buộc chung. -->

- Không sửa dữ liệu đơn; chỉ đọc.
- Theo khuôn màn hình tra cứu đang có.

### 1.2 Rủi ro cần chú ý và khẩu vị / mức tự trị

<!-- Ô 4 của Brief: dòng rủi ro cụ thể trước, rồi khẩu vị và mức tự trị. Rủi ro chỉ nâng cỡ. -->

- Rủi ro cụ thể: thông báo lỗi có thể lộ đơn khác tồn tại.
- Mức tự trị: trong phạm vi.

## 2. Câu chuyện người dùng

<!-- Mỗi dòng: "Là <ai>, tôi <muốn gì>, để <được gì>". Mã US + tên ngắn trong ngoặc. -->

SPEC có 1 **user story** (US):

| Mã | Câu chuyện | Ưu tiên |
|---|---|---|
| US1 (tra trạng thái nhanh) | Là nhân viên bán hàng, tôi xem trạng thái đơn bằng mã đơn, để trả lời khách ngay | Bắt buộc |

## 3. Yêu cầu chức năng

<!-- Mỗi FR trỏ ít nhất một US. Một FR một hành vi: nhiều phản ứng khác nhau thì tách thành nhiều FR. Mỗi kịch bản
     là một FRx.y viết dạng KHI … THÌ …; kịch bản là thứ đem đi kiểm.
     Delta so với spec sống: FR đổi hành vi đang có ghi "(sửa FS-001/FR1.2)", FR bỏ hành vi đang có ghi
     "(bỏ FS-001/FR1.2)" ở cuối dòng; FR không ghi gì là Thêm. Bước 5 gộp vào spec sống theo đúng delta này.
     FR mức Nên có, hoặc phụ thuộc một CQ còn mở, có thêm một kịch bản KHI trượt THÌ giữ gì, ghi gì (ví dụ: KHI CQ1 chưa
     có câu trả lời THÌ giữ hành vi hiện tại và ghi VR là Chưa chạy), để FR phụ không làm kẹt cả sprint. -->

SPEC có 1 **functional requirement** (FR); mỗi kịch bản KHI … THÌ … là một mã con:

### FR1 — Tra đơn theo mã (→ US1)

- **FR1.1 (mã đúng):** KHI người dùng nhập mã đơn tồn tại THÌ hệ thống hiện trạng thái hiện tại và thời điểm cập nhật.
- **FR1.2 (mã sai):** KHI mã đơn không tồn tại THÌ hệ thống báo "không tìm thấy" và không lộ dữ liệu đơn khác.

## 4. Tiêu chí thành công

<!-- Mỗi SC đo được: cột Cách đo ghi lệnh hoặc thao tác chạy được; Ngưỡng là số hoặc điều kiện đạt; Môi trường đo là máy,
     phiên bản, dữ liệu, quyền cần có; Khi không đo được ghi ai đo và khi nào, hoặc "Chưa chạy" kèm rủi ro RK
     (không bao giờ ghi Đạt). REPORT sẽ có đúng một hoặc nhiều VR cho mỗi SC. -->

SPEC có 1 **success criterion** (SC):

| Mã | Tiêu chí | Cách đo | Ngưỡng | Môi trường đo | Khi không đo được |
|---|---|---|---|---|---|
| SC1 (tra nhanh) | 100% kịch bản FR1 chạy đúng | `pytest tests/test_orders.py -q` | 0 test hỏng, 0 bỏ qua | máy phát triển, Python 3.12, dữ liệu mẫu | Ghi "Chưa chạy" kèm RK; người có dữ liệu thật đo sau |

## Checklist soát SPEC

<!-- Analyst đánh [x] trước Cổng 1. Dòng không áp dụng ghi «Không áp dụng: <lý do>».
     Việc cỡ nhỏ hoặc rất nhỏ bỏ mục này. -->

- [ ] Mỗi US có ít nhất một FR trỏ tới.
- [ ] Mỗi FR có ít nhất một kịch bản KHI … THÌ ….
- [ ] Mỗi SC có cách đo chạy được, ngưỡng và môi trường đo.
- [ ] Mỗi FR có SC hoặc VR dự kiến đo.
- [ ] Nhận định «chưa biết» của RESEARCH đã thành CQ hoặc ASSUMPTION, và mỗi FR ghi số nhận định.
- [ ] Mỗi CQ có người quyết.
- [ ] Ngoài phạm vi đã ghi.
- [ ] FR không tả cách làm.

## 5. Ngoài phạm vi

<!-- Những gì KHÔNG làm trong sprint này, để reviewer không đòi thêm. Không có thì ghi "Không có." -->

- Sửa trạng thái đơn (chỉ tra cứu).

## 6. Câu hỏi cần làm rõ

<!-- Gom MỌI điểm chưa rõ vào đây để hỏi một lần ở Cổng 1, không hỏi lẻ. Không có thì ghi "Không có." Mỗi CQ ghi người quyết: `người` · `cổng` · `Analyst`.
     Giả định đang dùng ghi dưới nhãn **ASSUMPTION** để người duyệt chỉ cần lên tiếng nếu không đồng ý. -->

SPEC có 1 **clarification question** (CQ) cần người dùng trả lời ở Cổng 1:

| Mã | Câu hỏi | Đề xuất | Hệ quả cho thực thi | Người quyết · trạng thái |
|---|---|---|---|---|
| CQ1 (phạm vi người xem) | Khách hàng có được tự tra không, hay chỉ nhân viên? | Chỉ nhân viên trong sprint này | Chưa có câu trả lời thì làm theo đề xuất; đổi sang khách tự tra thì thêm đăng nhập, ngoài sprint này | người · mở |

- **ASSUMPTION — nguồn dữ liệu:** trạng thái đơn đọc từ hệ thống hiện có, không tạo kho mới.

## 7. Đổi hợp đồng / giao diện

<!-- Thứ bên khác đang dùng: API, sự kiện, schema dữ liệu, tham số CLI, định dạng file. Bắt buộc khi cỡ lớn
     hoặc risk_tags có public_api; cỡ khác xoá mục. Bắt buộc mà không đổi gì thì ghi "Không có.". Mỗi dòng:
     thay đổi · Thêm / Sửa / Bỏ · payload hoặc chữ ký trước → sau · bên dùng bị ảnh hưởng (có bằng chứng: grep
     bên gọi, client sinh, log truy cập) · tương thích ngược? · lộ trình deprecate (phiên bản mới hoặc giai
     đoạn chuyển + ngày bỏ).
     Thay đổi phá vỡ (bỏ/đổi tên trường, đổi kiểu, đổi URL, đổi cách xác thực) cần lộ trình deprecate và ADR —
     xem skill api-design, adr. -->

| Thay đổi | Kiểu | Trước → sau | Bên dùng bị ảnh hưởng | Tương thích ngược | Lộ trình deprecate |
|---|---|---|---|---|---|
| Endpoint tra trạng thái đơn | Thêm | — → `GET /orders/{code}/status` trả `{status, updated_at}` | Màn hình bán hàng (bên gọi mới) | Có — chỉ thêm | Không cần |

## 8. Truy vết

<!-- Nên có từ cỡ vừa trở lên: mỗi US có FR và SC tương ứng. Cỡ nhỏ được bỏ mục này. -->

| Câu chuyện | Yêu cầu | Tiêu chí |
|---|---|---|
| US1 (tra trạng thái nhanh) | FR1 | SC1 |

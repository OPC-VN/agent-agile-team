# SUMMARY.html — báo cáo đọc cho người, có ảnh bằng chứng

ĐỌC KHI: sprint cỡ vừa trở lên đã gộp và push (không push thì khi xong) và tới bước sinh `SUMMARY.html`
(SKILL.md mục 4.3). Cỡ rất nhỏ và nhỏ không sinh: lời báo cuối trong chat là đủ.

## 1. Tệp là gì

Một tệp `<thư mục sprint>/SUMMARY.html` tự chứa: đọc được khi không có mạng, mở trên điện thoại hay iPad qua thẻ file. Ảnh
nhúng thẳng trong tệp; bấm ảnh mở xem toàn màn hình (← → chuyển ảnh, Esc đóng, nút 100 % xem đúng cỡ). Chữ gom từ
PLAN, PROGRESS, REPORT, HANDOFF và `LN`: không thêm số hay sự kiện nào ngoài các tệp đó; số chưa đo ghi «chưa đo».

Thứ tự mục cố định: (1) một câu kết luận · (2) tính năng đã làm và ý nghĩa · (3) cách dùng · (4) khác gì so với trước
· (5) bảng việc kèm trạng thái · **(5b) bằng chứng hình ảnh** · (6) việc còn mở, cần người quyết · (7) bài học ·
(8) link tới tệp gốc.

## 2. Mục 5b gồm gì

| Việc của sprint | Ảnh bắt buộc |
|---|---|
| Có giao diện (trang web, app, màn hình Desktop, báo cáo hiển thị) | mỗi màn hình đã làm hay đã sửa: một ảnh **máy tính 1280×800** |
| SPEC ghi nặng UI/UX, hay người dùng chính xem trên iPad hoặc điện thoại | thêm **iPad 768×1024** và **điện thoại 375×812** cho mỗi màn hình |
| Không có giao diện (script, luật, sổ, thư viện) | không ảnh; `ui: false` kèm `no_ui_reason` nói việc gì |

Mỗi màn hình kèm: tên, mã `FR`, **nhận xét** (thấy gì trong ảnh, so với SPEC) và **kết luận** một trong bốn: `Đạt` ·
`Lệch` · `Đạt có điều kiện` · `Chưa chạy`. Nhận xét viết sau khi mở xem ảnh, không viết từ trí nhớ hay từ REPORT. Cỡ bắt buộc
không chụp được thì ghi `missing_reason` (vì sao, ai chụp sau); ảnh lộ lỗi thì kết luận `Lệch`, ghi thành `CO` ở mục 6.

## 3. Các bước

1. **Lấy ảnh.** Đã có ảnh từ skill `web-qa` (`qa/<ngày>/screenshots/`) đúng cây vừa gộp → dùng lại, không chụp lại.
   Chưa có → chạy app trên cây vừa gộp rồi chụp:
   `python scripts/summary_build.py shoot --url <URL> --name <tên-màn> --out-dir .tmp/<SPR-NN>/summary --viewports desktop,ipad,mobile`
   (thêm `--full-page` khi trang dài; mặc định chờ `load`, trang tải dữ liệu chậm thì `--wait networkidle`, trừ app giữ kết nối mở). Cần thao tác mới tới màn hình (đăng nhập, mở hộp thoại) → chụp bằng `web-qa`.
2. **Xem từng ảnh** rồi viết nhận xét và kết luận.
3. **Viết manifest** `.tmp/<SPR-NN>/summary/summary.json` theo khuôn mục 4; mục 1–5 vào `sections.before`, mục
   6–8 vào `sections.after` (HTML ngắn: `<h2>`, `<p>`, `<table>`).
4. **Dựng:** `python scripts/summary_build.py build .tmp/<SPR-NN>/summary/summary.json --out <thư mục sprint>/SUMMARY.html`.
   Script dừng (mã 1, không ghi tệp) khi thiếu nhận xét, thiếu cỡ mà không có lý do, ảnh mất, kết luận lạ, hay có thứ tải từ mạng:
   sửa manifest, không sửa script hay hạ điều kiện.
5. **Mở tệp trong trình duyệt** một lần: ảnh hiện, bấm một ảnh mở toàn màn hình, Esc đóng. Rồi gửi bằng thẻ file
   (nền tảng không có thẻ file: đường dẫn tuyệt đối).
6. **Ghi vào git** chỉ `SUMMARY.html`, một commit riêng (`docs: SUMMARY.html SPR-NN`). Hồ sơ sprint nằm ở repo hồ sơ riêng
   → commit ở đó như mọi tài liệu sprint. Hồ sơ nằm trong repo mã → commit lên nhánh gốc sau lần push của mục 4.1; đẩy
   commit này là một lượt push mới, theo đúng mục 4.1 (người dùng duyệt sha mới); chưa được duyệt thì để chưa đẩy và ghi `CO`.
   Ảnh gốc và manifest ở `.tmp/<SPR-NN>/summary/` không commit (ảnh đã nhúng trong tệp), dọn cùng `.tmp/<SPR-NN>/` (SKILL.md mục 6).

## 4. Khuôn manifest

```json
{
  "title": "SPR-NN — <tên sprint>",
  "meta": "Gộp <sha7> vào main · <ngày>",
  "verdict": "<một câu kết luận, lấy từ REPORT>",
  "ui": true,
  "ui_heavy": true,
  "sections": {"before": "<h2>2. Tính năng đã làm</h2>...", "after": "<h2>6. Việc còn mở</h2>..."},
  "screens": [
    {"id": "dashboard", "title": "Trang tổng quan", "fr": "FR1.1", "verdict": "Lệch",
     "note": "Bảng đủ cột; trên điện thoại nút Xuất bị che một nửa bởi thanh dưới.",
     "shots": [
       {"file": "dashboard-desktop.jpg", "viewport": "desktop", "size": "1280×800", "caption": "toàn trang"},
       {"file": "dashboard-ipad.jpg", "viewport": "ipad", "size": "768×1024", "caption": "bảng cuộn ngang"},
       {"file": "dashboard-mobile.jpg", "viewport": "mobile", "size": "375×812", "caption": "nút Xuất bị che"}
     ]}
  ],
  "not_captured": ["Safari trên iPad thật: chỉ giả lập cỡ màn hình trong Chromium"]
}
```

Đường `file` tính từ thư mục chứa manifest. Cỡ: `desktop` · `ipad` · `mobile`. Ảnh JPEG chất lượng 80 (lệnh `shoot` đã đặt);
ảnh PNG từ `web-qa` nhúng được nguyên.

## 5. Lý lẽ ↔ sự thật

| Lý lẽ | Sự thật |
|---|---|
| "Người dùng đang gấp, gửi bản chữ trước, ảnh sau" | bản chữ của việc có giao diện là báo cáo thiếu; báo một dòng trong chat cho người đang gấp, còn SUMMARY đợi đủ ảnh |
| "Test xanh rồi, ảnh không chứng minh thêm gì" | test không thấy nút bị che hay bảng tràn ở màn hình nhỏ; ảnh thấy |
| "Chưa có ảnh từ QA nên không có gì để nhúng" | chụp bằng lệnh `shoot` trên cây vừa gộp; không có ảnh nghĩa là chưa chụp, không phải không cần |
| "Ảnh để trong thư mục `qa/` là đủ, đừng làm tệp nặng" | người đọc trên điện thoại không mở được thư mục máy; nhúng, ảnh JPEG giữ tệp nhẹ |
| "SPEC không nhắc điện thoại nên bỏ cỡ đó" | đúng khi việc không nặng UI/UX; việc nặng UI/UX thì chụp, hoặc ghi `missing_reason` |

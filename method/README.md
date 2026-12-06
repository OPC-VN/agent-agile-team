# method/ — luật chơi

> **Kết luận:** các file dưới đây và thư mục `standards/` là nguồn chuẩn cho mọi skill, thẻ vai và mẫu trong repo; `AGENTS.md`
> là bản rút gọn nạp đầu phiên, khi khác nhau thì file ở đây thắng và `AGENTS.md` phải sửa theo.

| File | Trả lời | Đọc khi |
|---|---|---|
| [task-routing.md](task-routing.md) | Sáu trục, độ khó/effort, field override, topology, ba repair cycles, notice và pilot chưa promoted | Phân công có routing, đổi criteria/model/effort hoặc bàn giao sau sửa |
| [effort-scale.md](effort-scale.md) | Thang effort 1–5, nhãn từng vendor, độ khó 1–5, công thức max(sàn vai, độ khó), hạ theo `fallback` | giao việc, ghi effort vào PROGRESS, đọc bảng tier schema 2 |
| [process.md](process.md) | 6 bước, 2 cổng do Gate Delegate ký mặc định, tin tiếp nhận (không chờ trả lời), phán quyết nội bộ, điều kiện dừng, ba repair cycles có oracle và handoff, thiết kế vòng lặp (mục 6.1), việc nhẹ một file, ghi sổ và bài học | mở sprint, phân vân quyền/handoff, giao agent chạy lặp, ghi sổ tập trung |
| [sizing.md](sizing.md) | bậc làm thẳng (không sprint) + 4 cỡ việc (bảng dấu hiệu đo được → số file → kiểm định → cổng; việc đơn giản đi đường nhẹ), bảng rủi ro → `risk_tags` → chuyên đề, sprint = một mục tiêu, đối chiếu luồng orch ↔ bậc việc ↔ cổng (mục 5) | tiếp nhận yêu cầu, thấy rủi ro mới, gặp quy trình ngoài dùng tên luồng khác |
| [doc-addons.md](doc-addons.md) | việc cần thêm tài liệu gì theo sáu dấu hiệu; co theo cỡ | lập SPEC hoặc PLAN |
| [severity.md](severity.md) | thang Chặn / Phải sửa / Nên sửa / Ghi chú, kết luận Đạt / Đạt có điều kiện / Không đạt, **bảng quy đổi duy nhất** từ 10 thang cũ | gán mức cho `RF`, distill nguồn có thang khác |
| [evidence.md](evidence.md) | một `VR` gồm gì, 4 kết quả, độ tươi, test hồi quy, câu "đỏ", xong ≠ phát hành ≠ nghiệm thu, bằng chứng của reviewer, cổng giao hàng — kiểm cơ học trước Cổng 2 (mục 8) | ghi `VR`, kiểm PROGRESS/REPORT, sắp trình Cổng 2 |
| [review-gate.md](review-gate.md) | cổng review giữa thực thi và Cổng 2: bốn pha (song song theo khía cạnh · gộp theo bằng chứng · kiểm đối kháng · lỗi thì đóng), báo cáo của cổng; nhân đôi theo người cho việc rủi ro cao: [dual-review](../roles/verifier/dual-review.md) | review một diff cỡ vừa trở lên, việc có `risk_tags` `rules` / `secret` / `auth` |
| [conventions.md](conventions.md) | coverage 80 %, đường dẫn mặc định và khoá `.agile.json`, ADR, luật git, quy tắc số phiên bản (mục 4.1), frontmatter | cấu hình dự án, commit, viết ADR, đặt số phiên bản |
| [`agile.md`](agile.md) | chế độ agile tuỳ chọn, mặc định tắt, người gõ `/agile` mới bật (`always` nhớ cho repo, `manual` người ký cổng, `stop` tắt, `status` chỉ xem), tin mở agile, trần phiên theo công thức, khối `delegation` (lời cấp thường trực), bảy việc luôn chặn, trạng thái bật/tắt ở thư mục state của nền tảng, phiên điều phối và sổ phiên con, mẫu brief Gate Delegate, điểm an toàn, nhật ký quyết định, `/agile stop` | mở sprint, điều phối nhiều phiên con, Gate Delegate ký cổng, người dùng muốn dừng |
| [git-conventions.md](git-conventions.md) | nhánh sprint, vào `main` qua PR, tag và commit sao lưu, ba lệnh cấm dạng chữ, bảng hoàn tác 5 ca | trước lệnh git phá việc chưa commit, đóng sprint, hoàn tác |
| [communication.md](communication.md) | hai chế độ trả lời (súc tích mặc định, diễn giải theo `/explain`), link tới file chi tiết, mẫu câu hỏi quyết định có khuyến nghị, tài liệu sprint hai lớp (người / agent) | viết tin tổng hợp từ file, hỏi người chốt, soạn SPEC/PLAN/REPORT, người dùng nói "chưa hiểu" |
| [feature-expansion.md](feature-expansion.md) | dự án có mã sản phẩm: hai không gian mã, đối chiếu tài liệu BA, mã sản phẩm luôn gạch nối, thứ tự lớp, tên phiên, chuỗi tìm hiểu | dự án có mã MOD/FE/UC/màn hình, mở rộng tính năng full-stack |

[standards/](standards/README.md) là chuẩn code chung (`common/`) và theo ngôn ngữ (`python`, `typescript`, `react`, `web`) — luật ngắn, mẫu code và lý do ở skill; Implementer đọc chuẩn của ngôn ngữ đang viết, Tech Reviewer đọc khi review ngôn ngữ đó; **không nạp vào `AGENTS.md`**.

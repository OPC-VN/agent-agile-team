# Trang sơ đồ quy trình — nguồn và cách dựng lại

> **Kết luận:** thư mục này giữ trang sơ đồ quy trình agile (`index.html`), ba sơ đồ quy trình đích bảy bước dạng SVG
> kèm tệp đặc tả để dựng lại, và tệp ghép tab. Quy trình bảy bước, Autopilot và bước Nghiên cứu trong sơ đồ là
> **(lộ trình)**: bản hiện hành vẫn là sáu bước, hai cổng ([PROCESS.vi.md](../PROCESS.vi.md)).

## 1. Tệp trong thư mục

Thư mục `docs/process/` có các tệp sau:

| Tệp | Là gì |
|---|---|
| `index.html` | Trang sơ đồ cho người đọc: nhúng ba SVG, chú thích, bảng so sánh chế độ; mở offline được |
| `diagrams/agile-auto.svg` | Sơ đồ chế độ auto (mặc định) của quy trình đích (lộ trình) |
| `diagrams/agile-manual.svg` | Sơ đồ chế độ manual: người ký cả hai cổng |
| `diagrams/agile-autopilot.svg` | Sơ đồ Autopilot (lộ trình, chưa có lệnh) |
| `diagrams/*.spec.json` | Đặc tả nguồn của từng sơ đồ (loại `workflow`, có làn người và cổng) |
| `diagrams/bundle.json` | Tệp ghép ba sơ đồ và bảng so sánh thành một trang nhiều tab |

Hình minh hoạ các tài liệu sprint nằm ở `../media/doc-*.svg`; hai hình `RESEARCH.md` và `SUMMARY.html` có nhãn
«roadmap» vì hai tệp này chưa có ở bản hiện hành.

Sơ đồ hiện **chỉ có bản tiếng Việt**; trang `index.html` có chú thích song ngữ.

## 2. Công cụ dựng

Sơ đồ dựng bằng plugin [agent-graph-studio](https://github.com/OPC-VN/agent-graph-studio) (bản 0.3.0, commit
`65aa8bc`), skill `diagram-design`, engine Archify, chạy hoàn toàn cục bộ, không gửi gì ra mạng. Repo này chỉ giữ SVG và
đặc tả; trang HTML và ảnh PNG do Graph Studio xuất ra không được commit (dựng lại khi cần).

## 3. Dựng lại

Chạy từ một thư mục làm việc tạm (ví dụ `.tmp/diagrams/`, đã nằm trong `.gitignore`), `GS` là đường tới repo Graph Studio:

```powershell
node $GS/scripts/diagram.cjs build --spec docs/process/diagrams/agile-auto.spec.json --out-dir .tmp/diagrams --name agile-auto --json
node $GS/scripts/diagram.cjs export --spec docs/process/diagrams/agile-auto.spec.json --html .tmp/diagrams/agile-auto.html --format both --json
```

Lặp lại hai lệnh cho `agile-manual` và `agile-autopilot`, rồi ghép tab:

```powershell
Copy-Item docs/process/diagrams/bundle.json .tmp/diagrams/
node $GS/scripts/diagram.cjs bundle --manifest .tmp/diagrams/bundle.json --out-dir .tmp/diagrams --name index --json
```

Mã thoát `3` nghĩa là tệp đích đã có: xoá bản cũ trong thư mục tạm hoặc đổi `--name`. Xong thì chép các SVG mới về
`docs/process/diagrams/`.

## 4. Khi sửa sơ đồ

- Sửa tệp `*.spec.json`, không sửa SVG bằng tay.
- Giữ nhãn «lộ trình» ở phụ đề cho tới khi quy trình bảy bước phát hành.
- Nhãn nút khoảng 26 ký tự trở xuống, tối đa 6 cột (`col` 0–5); chi tiết đưa vào `sublabel`.
- Viết `Tier 1`…`Tier 5`, không viết tắt nhãn tier.

Đọc tiếp: [PROCESS.vi.md](../PROCESS.vi.md) · [README.vi.md của docs](../README.vi.md).

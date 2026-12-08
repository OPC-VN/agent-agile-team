# hosts/orbit/ — mẫu Workflow «Sprint agile» cho Orbit

> **Kết luận:** thư mục này có một mẫu Workflow 14 nút mô tả quy trình sprint agile và một công cụ dựng/kiểm
> ([`scripts/orbit_workflow.py`](../../scripts/orbit_workflow.py)). **Orbit hôm nay chưa chạy cổng**: mẫu dựng và
> kiểm được, nhưng Cổng 1, Cổng 2 và các nhánh Không đạt / Hết vòng chưa được máy giữ thật.

**Chưa bấm «Biên dịch Workflow này» tới khi engine chạy cổng.** Lý do: Orbit chưa dừng ở cổng, nên bản dịch sẽ chạy thẳng
qua Cổng 1 và Cổng 2 như thể đã được duyệt: bước Thi công (sửa mã) và bước Đóng sprint (gộp nhánh) sẽ tự chạy mà không ai
ký, trong khi người xem tưởng có người giữ. Màn Workflow của Orbit chưa có nút nhập JSON; lưu mẫu qua
`POST /api/workflows` của máy chủ Orbit (xem mục 4). Nếu cần thử, chỉ lưu bản nháp và đừng biên dịch.

## 1. Phần Orbit chưa chạy

| Việc | Hôm nay | Đích khi engine chạy |
|---|---|---|
| Nút cổng (`gate1`, `fix_cap`, `gate2`, `hold`) | tên nút ghi «(chưa chạy tự động)»; Orbit chưa dừng chờ người ký | dừng thật, chờ phán quyết cổng |
| Cạnh `fail` và `exhausted` | lược đồ nhận, engine chưa đi theo | cạnh Không đạt quay lại Thi công; hết vòng sửa dừng ở cổng |
| Mỗi nút làm việc | một Task, chạy tuần tự từng nút | giữ nguyên, thêm vòng sửa có trần |
| Trần vòng sửa | giao diện nhận 2, mẫu ghi 3 (Orbit nhận 1 tới 5) — 2 khác 3, chưa có một nguồn duy nhất | một nguồn cho trần; mẫu dùng 3 |
| Cạnh Không đạt về bước `plan` (trả SPEC/PLAN) | **không vẽ được**: lược đồ chỉ cho `fail` về `execute` hoặc cổng | cần Orbit mở rộng; hôm nay trả SPEC/PLAN bằng tay |
| Biên dịch Workflow `agile: true` | không từ chối dù cổng chưa chạy | từ chối khi cổng chưa chạy |
| Loại nút `report`, `lessons` | mượn loại `plan` và `research` | loại riêng |

Nguồn phán quyết của cổng (ai ký, ký ở đâu) để repo Orbit chốt; mẫu không giả định.

## 2. Bảng nối bước agile và nút

| Bước agile | Mã nút | Loại | Vai | Tier | Cạnh ra |
|---|---|---|---|---|---|
| Tiếp nhận | `intake` | research | Claude, sửa được | 3 | `next` → `research` |
| Nghiên cứu | `research` | research | Claude, sửa được | 3 | `next` → `spec_plan` |
| SPEC và PLAN | `spec_plan` | plan | Claude, sửa được | 3 | `next` → `plan_review` |
| Rà SPEC và PLAN | `plan_review` | review | Claude, chỉ đọc | 4 | `pass` → `gate1` |
| Cổng 1 | `gate1` | governor | người ký | — | `pass` → `execute` |
| Thi công | `execute` | execute | Codex, sửa được, `risk` | 2 | `next` → `tech_review` |
| Rà kỹ thuật | `tech_review` | review | Claude, chỉ đọc | 3 | `pass` → `biz_review`; `fail` → `execute`; `exhausted` → `fix_cap` |
| Rà nghiệp vụ | `biz_review` | review | Claude, chỉ đọc | 4 | `pass` → `report`; `fail` → `execute`; `exhausted` → `fix_cap` |
| Hết 3 vòng sửa | `fix_cap` | governor | dừng, báo người | — | `next` → `end` |
| REPORT | `report` | plan | Claude, sửa được | 3 | `next` → `gate2` |
| Cổng 2 | `gate2` | governor | người ký | — | `pass` → `lessons`; `fail` và `exhausted` → `hold` |
| Giữ nhánh | `hold` | governor | Đạt có điều kiện hoặc Không đạt | — | `next` → `end` |
| Đóng sprint (gộp, bài học) | `lessons` | research | Claude, sửa được, `risk` | 3 | `next` → `end` |
| Kết thúc | `end` | end | — | — | — |

Cạnh vào `execute` và `lessons` (có `risk`) chỉ được đến từ một cổng; Orbit ép luật này ở hình vẽ lúc lưu, **chưa** ép lúc
chạy (mục 1). Công cụ coi mọi nút `governor` là cổng, vì không biết nút nào là Cổng 1: thêm một nút `governor` khác trước
`execute` thì công cụ không báo.

## 3. Sprint là Mission, TK là Task

| Khái niệm agile | Hôm nay ở Orbit | Đích |
|---|---|---|
| Sprint | một Workflow, mỗi lần chạy là một lượt | một Mission |
| TK (task trong PLAN) | không có ánh xạ; mỗi nút làm việc là một Task tuần tự | mỗi TK của PLAN một Task |

## 4. Cách dựng và dán

Các lệnh dưới đây chạy từ thư mục gốc của plugin; cho `--out` trỏ ra ngoài plugin để không để tệp dựng lẫn vào repo.

1. Dựng tài liệu từ mẫu, trỏ tới thư mục làm việc và một script kiểm của dự án (đường tương đối so với thư mục đó):

   ```text
   python scripts/orbit_workflow.py render --cwd <thư-mục-làm-việc> --verify <script-kiểm> --out <thư-mục-ngoài-plugin>/sprint-agile.json
   ```

   Thêm `--name` để đặt tên và `--project-id p-<16 ký tự 0-9a-f>` để gắn dự án Orbit. Script kiểm có đuôi `.py`, `.js`,
   `.cjs`, `.mjs` hoặc `.ps1` và phải có thật.
2. Kiểm lại một tài liệu đã sửa tay: `python scripts/orbit_workflow.py check <thư-mục-ngoài-plugin>/sprint-agile.json`
   (thêm `--no-agile` để chỉ kiểm lược đồ). Mỗi phát hiện một dòng `<mã>: <nút hoặc -> <lời>`. Kiểm bản đã dựng, không
   kiểm mẫu thô: mẫu thô còn khuôn `{cwd}` nên luôn báo `workflow_node_field`.
3. Lưu qua `POST /api/workflows` của máy chủ Orbit (mặc định `localhost:7788`). Orbit chỉ nhận lệnh ghi từ người đã đăng
   nhập và đúng trang Orbit, nên `curl` từ cửa sổ lệnh sẽ bị từ chối. Cách đang có: mở trang Orbit, mở công cụ nhà phát triển của
   trình duyệt, thẻ Console, dán nội dung tệp đã dựng vào chỗ `<JSON>` rồi chạy:

   ```text
   fetch("/api/workflows", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(<JSON>)}).then(r => r.json()).then(console.log)
   ```

   Lệnh này chưa được thử thật trên Orbit trong sprint tạo mẫu; lỗi `forbidden` nghĩa là phiên chưa đăng nhập hoặc không có
   quyền ghi. Lưu xong chỉ để nháp, đừng biên dịch (đầu trang). Công cụ **không** thay Orbit: Orbit còn kiểm thêm lúc biên dịch (đường thư
   mục cấm như `.git` hay `.claude`, liên kết, cỡ tệp kiểm chứng) và từ chối chuỗi trông như bí mật; công cụ này không kiểm các
   việc đó. Phần lược đồ chép từ mã Orbit ở commit OpcOS `08b495650`, `schema_version` hỗ trợ là 1; Orbit đổi lược đồ thì bản
   chép có thể trôi, nên test của repo đối chiếu với Orbit thật khi có.

## 5. Ba ca kiểm

Công cụ báo ba mã agile; mỗi mã là một điều mẫu phải giữ và Orbit hôm nay chưa kiểm.

| Mã | Điều phải giữ | Đích khi engine chạy | Kiểm tĩnh hôm nay |
|---|---|---|---|
| `agile-gate1-missing` | mọi đường tới `execute` đi qua một cổng, và cạnh vào `execute` từ cổng là cạnh `pass` | cổng dừng thật rồi mới cho Thi công | `check` báo khi có đường tắt, cạnh `fail` hoặc `next` vào `execute` ngoài cổng |
| `agile-review-loop-missing` | mỗi bước rà sau Thi công có cạnh `fail` về đúng Thi công và `exhausted` về cổng; có bước rà Tier 4; trần vòng sửa ≤ 3 | vòng sửa chạy thật, có trần | `check` báo thiếu cạnh, thiếu bước rà Tier 4 hoặc `max_fix_rounds` lớn hơn 3 |
| `agile-gate2-merge-unguarded` | bước đóng sprint (gộp, bài học) chỉ tới được qua cạnh `pass` của Cổng 2 | Cổng 2 giữ việc gộp | `check` báo khi đóng sprint tới được mà không qua `pass` của Cổng 2, hoặc thiếu Cổng 2 |

## 6. Mã thoát

`render` và `check`: 0 sạch hoặc dựng xong · 1 có phát hiện (chỉ `check`) · 2 lỗi đầu vào (stdout rỗng, lý do ở stderr). Bảng đủ
ở [`scripts/README.md`](../../scripts/README.md).

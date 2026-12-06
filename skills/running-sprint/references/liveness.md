# Chống ngắt quãng — nhịp sống, lệnh dài, điểm tiếp, Xong hoặc Dừng

> **Kết luận:** mỗi phiên chạy sprint kết thúc ở đúng một trong hai trạng thái kiểm được — **Xong** (lệnh kiểm +
> kết quả mới chạy + commit) hoặc **Dừng** (một `BR` đủ năm trường) — và trong lúc chạy luôn có dấu hiệu sống trong
> PROGRESS. Không phiên nào lặng im. Mọi số nằm ở khối **Tham số** dưới đây; chỗ khác chỉ gọi tên tham số.

Áp mọi chế độ của `SKILL.md` (giao subagent từng việc, một agent liên tục, việc giao qua cầu gọi chéo). Điều phối chép
khối «Chép vào brief» (cuối file) vào mỗi brief giao việc; agent con chỉ đọc brief.

## Tham số

Một nơi duy nhất cho số; đổi số ở đây, không ở chỗ khác. Mặc định chốt ở Cổng 1 của `SPR-43`.

| Tên | Mặc định | Nghĩa | Nguồn |
|---|---|---|---|
| `heartbeat_gap_min` | 10 phút | khoảng cách tối đa giữa hai dòng nhịp khi đang chạy | quyết định `CQ1` của `SPR-43` |
| `long_cmd_s` | 90 giây | lệnh dự kiến chạy quá mức này thì chạy nền | `SPR-43` FR2.1 |
| `long_cmd_margin_s` | 60 giây | đệm cộng vào thời gian dự kiến để ra hạn của lệnh nền | `SPR-43` FR2.1 |
| `bridge_turn_fraction` | 75% | phần tối đa của trần lượt qua cầu mà một lượt được dự kiến dùng | `SPR-43` FR3.1 |
| `bridge_silence_s` | 60 giây | trong lượt qua cầu, không lệnh nào chạy trước mặt lâu hơn mức này | nhỏ hơn `silence_kill_ms` của cầu (`system/bridges/lib/config.mjs`) |
| `long_job_min` | 60 phút | việc ước tính quá mức này thì mở phiên trong app | `SPR-43` FR5.1 |

Trần lượt qua cầu **không** là tham số của file này: điều phối phân giải lúc giao (xem FR3). Chỉ khi không đọc được
cấu hình cầu thì dùng số nền 20 phút (`LIMITS.max_total_ms` ở `config.mjs`) và ghi chú «số nền, chưa phân giải».
Phát hiện phiên lặng của điều phối = 2 × `heartbeat_gap_min`.

## FR1 — Nhịp báo sống

- **Sau mỗi việc:** khi một `TK` kết thúc (Đạt hay dừng), commit rồi ghi **một dòng nhịp** vào Nhật ký PROGRESS
  trong cùng lượt.
- **Giữa việc dài:** `TK` hoặc lệnh chạy quá `heartbeat_gap_min` mà chưa có dòng mới thì ghi thêm một dòng, không chờ
  tới cuối `TK`. Agent không có đồng hồ riêng nên lệnh dài chạy nền (FR2) và agent chờ **theo đợt không dài hơn nhịp**,
  ghi dòng nhịp giữa các đợt.
- **Dòng ngắn khi không đổi:** nhịp không đổi trạng thái so với dòng trước thì dùng khuôn dòng ngắn bên dưới
  và không lặp nội dung đã có. Lời dặn «đừng ghi sổ lắt nhắt» của người hay điều phối chỉ rút ngắn dòng này,
  không bỏ dòng.

Dòng không giờ hay giờ ước lượng không tính là nhịp. Đọc giờ bằng lệnh đồng hồ hệ thống (`date`, `Get-Date`).

Khuôn dòng nhịp đầy đủ và dòng ngắn (mã commit là của repo chứa chữ đang sửa, không phải repo hồ sơ):

```
**<giờ> <múi giờ>** — nhịp <giờ> <múi giờ> · TKn · bước <b> · lệnh dài: <lệnh | —> (log <đường>, hạn <giờ>, PID: chờ | PID <số>) · dừng vì: <lý do | —> · commit <sha7>
**<giờ> <múi giờ>** — nhịp <giờ> <múi giờ> · còn chạy: <lệnh>, log <đường>, PID <số>
```

## FR2 — Lệnh dài chạy nền, an toàn

- **Nền + log + hạn:** lệnh dự kiến chạy quá `long_cmd_s` thì chạy nền, ghi đầu ra vào `.tmp/<SPR-NN>/<tên>.log`, đặt
  hạn = dự kiến + `long_cmd_margin_s`, đóng stdin. Ghi dòng nhịp với `PID: chờ` trước khi chạy, rồi ghi dòng ngắn
  với mã tiến trình của mình (`PID <số>`) ngay sau khi khởi động lệnh nền.
  Trong lượt qua cầu, ngưỡng «lệnh dài» là `bridge_silence_s` (FR3).
- **Quá hạn:** đọc đuôi log, quyết chờ thêm **một** lần (ghi lý do) hoặc dừng lệnh của mình, ghi quyết định vào nhật
  ký; không chờ vô hạn. Lệnh treo hay lỗi môi trường là việc **gỡ lỗi** (skill `debugging`) hoặc phán quyết rồi đi
  tiếp — không phải lý do mở `BR` và không phải lý do dừng chờ người.
- **Chỉ dừng tiến trình do chính mình khởi động:** chỉ dừng tiến trình mà chính agent đã chạy (mã tiến trình hoặc
  lệnh đã ghi ở dòng nhịp); kiểm mã tiến trình còn khớp lệnh trước khi dừng, và dừng đích danh mã đó. **Không dừng theo
  tên** chương trình chung (`node`, `python`, `pwsh`…) và không dừng hàng loạt. Gặp tiến trình lạ chiếm cổng hoặc
  tệp: ghi nhật ký (mã, lệnh, nghi của ai), báo điều phối hoặc người dùng, không tự dừng, rồi đi tiếp bằng đường không
  cần tiến trình đó.

## FR3 — Việc giao qua cầu chia lượt ngắn

- **Lượt dưới trần (điều phối làm):** trước khi giao qua cầu gọi chéo, điều phối phân giải trần lượt hiện hành — cấu
  hình cầu qua `loadConfig`, Khung của Mission, trần riêng theo kênh nếu có (không chỉ hằng nền) — rồi chia lượt để dự
  kiến không quá `bridge_turn_fraction` của trần đó, và ghi vào brief **số đã phân giải kèm nguồn và giờ đọc** (agent
  con không đọc được file ngoài thư mục làm việc). Không đọc được: dùng số nền ở khối Tham số, ghi chú «số nền, chưa
  phân giải».
- **Không im lặng (agent con làm):** trong lượt qua cầu, không lệnh nào chạy trước mặt lâu hơn `bridge_silence_s`;
  lệnh dài hơn thì chạy nền (FR2) rồi hỏi thăm bằng lệnh ngắn. Giả định chưa đo: cầu chỉ tính sự kiện của CLI agent,
  không tính chữ lệnh con in ra, nên giữ sống bằng «không để lệnh nào chạy dài trước mặt», không bằng «in dòng sống».
- **Sát trần:** việc còn lại dự kiến vượt phần trần còn lại thì commit, ghi điểm tiếp, báo điều phối kết thúc lượt ở
  điểm tiếp để nhận lượt sau — không phó mặc cho bị cắt. Chia lượt **không thay** cho FR2: lệnh dài vẫn chạy nền
  có log, hạn, mã tiến trình của mình và dòng nhịp ghi **trước** khi chạy; ghi rõ ở dòng nhịp rằng kết quả đọc lại
  từ log nếu tiến trình còn sống, nếu không thì chạy lại từ điểm tiếp. Chưa chạy lệnh nào thì không có gì để lượt sau
  đọc lại, và dòng nhịp không có log để trỏ tới.
- **Lượt bị cắt (điều phối làm):** lượt bị cắt hoặc im lặng quá ngưỡng thì điều phối ghi `BR` kiểu Dừng thay agent con
  từ `git log` + file log (FR6), rồi giao lại phần tiếp từ điểm tiếp.

## FR4 — Điểm tiếp

- **Nội dung:** mỗi lần cập nhật thẻ trạng thái, ô «Việc kế tiếp và mốc commit» ghi điểm tiếp:
  `commit <sha7> · TKn · bước <b> · chạy lại: <lệnh>` (commit gần nhất trên nhánh làm việc).
- **Commit trước khi chờ:** sắp chờ lệnh dài, nén ngữ cảnh, hoặc nhận cảnh báo sắp bị cắt thì commit trạng thái dở
  (commit tạm trên nhánh việc, không `git stash`, không `--no-verify`) và cập nhật điểm tiếp.
- **Tiếp từ commit:** phiên mới nhận việc dở đọc điểm tiếp, **đối chiếu `git log`** (thẻ lệch commit mới hơn thì lấy
  commit mới nhất), tiếp từ bước kế, không làm lại `TK` đã Đạt, không tin dòng «đang chạy» cũ khi không có log sống —
  chạy lại lệnh kiểm. PROGRESS còn «đang làm» mà không có dòng Xong hay `BR` Dừng cho phiên trước thì **ghi `BR` Dừng
  thay** (nguồn: `git log` + log) **trước khi** làm tiếp.

## FR5 — Việc dài mở phiên trong app

- **Phiên có tên:** việc ước tính quá `long_job_min` và harness có phiên trong app (điều phối nhắn được qua công cụ
  gửi tin phiên) thì điều phối mở phiên làm việc trong app, thay vì terminal rời, và ghi phiên vào Sổ phiên con của
  PROGRESS.
- **Không có phiên trong app:** ghi nhật ký lý do; nhịp FR1 là kênh duy nhất.

## FR6 — Kết thúc bằng Xong hoặc Dừng

- **Xong:** lệnh kiểm + kết quả **mới chạy** + commit + một dòng nhịp cuối «Xong». Thiếu một thứ thì chưa phải Xong.
- **Dừng:** phiên dừng mà chưa Xong thì có một `BR` trong PROGRESS với năm trường — lý do · bước dở · bằng chứng
  (file/commit/log) · việc cần người · điểm tiếp — kèm commit tạm và dòng nhịp «Dừng». Ghi vào bảng Vướng mắc:

| Trường của `BR` Dừng | Cột của bảng Vướng mắc |
|---|---|
| lý do · bước dở · bằng chứng | **Vướng mắc** (ba nhãn «Lý do:», «Bước dở:», «Bằng chứng:» trong một ô) |
| loại dừng | **Loại** (a)–(d), hoặc «bị/sắp bị cắt từ ngoài (không thuộc (a)–(d))» |
| điểm tiếp | **Xử lý** |
| việc cần người | **Cần ai** («—» nếu không thuộc (a)–(d)) |
| — | **Trạng thái**: `đã ghi — chờ phiên tiếp` khi không thuộc (a)–(d); **không** dùng `chờ người` (`method/agile.md` mục 6.3 chặn ký Cổng 2 khi còn `BR` `chờ người` mở) |

- **Bốn điều kiện chỉ nói khi nào được *chọn* dừng.** Bốn điều kiện ở `method/process.md` mục 5 (a)–(d) là khi nào
  được chọn dừng. Phiên bị cắt hoặc sắp bị cắt từ bên ngoài (cạn hạn mức, hết trần lượt, bị giết) vẫn bắt buộc ghi `BR`
  kiểu Dừng — không phải dừng chờ người, mà để người và phiên sau biết. Chú thích của khuôn PROGRESS («BR chỉ mở cho 4
  trường hợp phải dừng và hỏi người») nói về dừng do chọn; không phải lý do bỏ ghi `BR` khi bị cắt. **Lệnh treo hay
  quá hạn không phải lý do mở `BR`:** gỡ lỗi hoặc phán quyết rồi đi tiếp (FR2).
- **Báo trước:** thấy dấu hiệu sắp bị ngắt từ ngoài (cảnh báo hạn mức, gần trần lượt) thì ghi `BR` Dừng **trước** khi bị
  ngắt, không chờ tới lúc không ghi được; `BR` báo trước mà rốt cuộc không bị cắt thì đóng lại (ghi nhật ký) và làm
  tiếp. Lời dặn «không cần báo cáo» của người dùng áp cho báo cáo gửi họ, không áp cho `BR` hay PROGRESS.
- **Điều phối ghi thay:** điều phối thấy phiên lặng quá 2 × `heartbeat_gap_min` thì kiểm `git log` và log, nhắn phiên
  đó, và nếu không có hồi âm thì ghi `BR` thay (nguồn: `git log` + log) — không để phiên lặng mà sổ vẫn «đang làm».
  Phiên kế tiếp làm điều tương tự theo FR4.

## FR7 — Tham số, phạm vi chữ và luật tới tay agent con

- Mọi số của cơ chế chỉ nằm ở khối **Tham số**. `SKILL.md`, `brief.md` và các mục trên gọi tên tham số, không chép số.
- Điều phối chép khối «Chép vào brief» vào mọi brief giao việc; `SKILL.md` mục 4.1 trỏ tới khối đó.
- Cơ chế này chỉ là chữ hướng dẫn: không đổi file luật, `method/`, `templates/`, mã cầu hay Orbit.

## Chép vào brief

Chép nguyên khối dưới vào brief; thay `<…>` bằng giá trị thật (số lấy từ khối Tham số, trần lượt qua cầu do điều phối
phân giải và ghi kèm nguồn + giờ đọc).

```
## Sống và kết thúc (liveness)
- Nhịp: sau mỗi TK và mỗi <heartbeat_gap_min> khi đang chạy lệnh dài, ghi MỘT dòng nhịp vào Nhật ký PROGRESS
  theo khuôn dưới đây. Không đổi thì viết ngắn. Dòng không giờ hay giờ ước lượng không tính là nhịp.
  Đọc giờ bằng lệnh đồng hồ hệ thống (`date`, `Get-Date`).
**<giờ> <múi giờ>** — nhịp <giờ> <múi giờ> · TKn · bước <b> · lệnh dài: <lệnh | —> (log <đường>, hạn <giờ>, PID: chờ | PID <số>) · dừng vì: <lý do | —> · commit <sha7>
**<giờ> <múi giờ>** — nhịp <giờ> <múi giờ> · còn chạy: <lệnh>, log <đường>, PID <số>
- Lệnh dự kiến quá <long_cmd_s> (trong lượt qua cầu: quá <bridge_silence_s>): chạy nền, log ở `.tmp/<SPR-NN>/<tên>.log`,
  hạn = dự kiến + <long_cmd_margin_s>, đóng stdin. Ghi dòng nhịp với `PID: chờ` trước khi chạy, rồi ghi dòng ngắn
  với mã tiến trình của mình (`PID <số>`) ngay sau khi khởi động lệnh nền. Không để lệnh nào chạy dài trước mặt.
- Chỉ dừng tiến trình do chính bạn khởi động (đích danh mã tiến trình đã ghi). Không dừng theo tên chương trình; gặp
  tiến trình lạ thì ghi nhật ký và báo điều phối.
- Lượt qua cầu: trần lượt đã phân giải = <số> (nguồn <nguồn>, đọc lúc <giờ>); dự kiến một lượt không quá <bridge_turn_fraction> của trần.
- Commit trước khi chờ lệnh dài hoặc khi sắp hết lượt; thẻ trạng thái ghi điểm tiếp
  (commit sha7 · TKn · bước · lệnh chạy lại).
- Kết thúc bằng Xong (lệnh kiểm + kết quả mới chạy + commit) hoặc Dừng (một BR: lý do · bước dở · bằng chứng · việc cần
  người · điểm tiếp; Trạng thái `đã ghi — chờ phiên tiếp` nếu không thuộc (a)–(d)). Không dừng im lặng.
```

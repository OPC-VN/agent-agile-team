# Chống ngắt quãng — nhịp sống, lệnh dài, điểm tiếp, Xong hoặc Dừng

> **Kết luận:** mỗi phiên chạy sprint kết thúc ở đúng một trong hai trạng thái kiểm được — **Xong** (lệnh kiểm +
> kết quả mới chạy + commit) hoặc **Dừng** (một `BR` đủ năm trường và loại dừng) — và trong lúc chạy luôn có dấu hiệu sống trong
> PROGRESS. Không phiên nào lặng im. Mọi số nằm ở khối **Tham số** dưới đây; chỗ khác chỉ gọi tên tham số.

Áp mọi chế độ của `SKILL.md` (giao subagent từng việc, một agent liên tục, việc giao qua cầu gọi chéo). Điều phối chép
khối «Chép vào brief» (cuối file) vào mỗi brief giao việc; agent con chỉ đọc brief.

## Tham số

Một nơi duy nhất cho số; đổi số ở đây, không ở chỗ khác. Cột Nguồn ghi nơi chốt từng mặc định.

| Tên | Mặc định | Nghĩa | Nguồn |
|---|---|---|---|
| `heartbeat_gap_min` | 10 phút | khoảng cách tối đa giữa hai dòng nhịp khi đang chạy | quyết định `CQ1` của `SPR-43` |
| `long_cmd_s` | 90 giây | lệnh dự kiến chạy quá mức này thì chạy nền | `SPR-43` Cổng 1 |
| `long_cmd_margin_s` | 60 giây | đệm cộng vào thời gian dự kiến để ra hạn của lệnh nền | `SPR-43` Cổng 1 |
| `bridge_turn_fraction` | 75% | phần tối đa của trần lượt qua cầu mà một lượt được dự kiến dùng | `SPR-43` Cổng 1 |
| `bridge_silence_s` | 60 giây | giới hạn trên của ngưỡng lệnh dài trong lượt qua cầu | `SPR-43` Cổng 1 |
| `bridge_silence_fraction` | 50% | phần của ngưỡng im lặng hiệu lực dùng để tính ngưỡng lệnh dài trong lượt qua cầu | `SPR-44` Cổng 1, `SPR-44/DN3` |
| `long_job_min` | 60 phút | việc ước tính quá mức này thì mở phiên trong app | `SPR-43` Cổng 1 |

Trần lượt qua cầu **không** là tham số của file này: điều phối phân giải lúc giao (xem mục 3). Chỉ khi không đọc được
cấu hình cầu thì dùng số nền 20 phút (`LIMITS.max_total_ms` ở `config.mjs`) và ghi chú «số nền, chưa phân giải».
Phát hiện phiên lặng của điều phối = 2 × `heartbeat_gap_min`.

## 1. Nhịp báo sống

- **Sau mỗi việc:** khi một `TK` kết thúc (Đạt hay dừng), commit rồi ghi **một dòng nhịp** vào Nhật ký PROGRESS
  trong cùng lượt.
- **Giữa việc dài:** `TK` hoặc lệnh chạy quá `heartbeat_gap_min` mà chưa có dòng mới thì ghi thêm một dòng, không chờ
  tới cuối `TK`. Agent không có đồng hồ riêng nên lệnh dài chạy nền (mục 2) và agent chờ **theo đợt không dài hơn nhịp**,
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

## 2. Lệnh dài chạy nền, an toàn

- **Nền + log + hạn:** lệnh dự kiến chạy quá `long_cmd_s` thì chạy nền, ghi đầu ra vào `.tmp/<SPR-NN>/<tên>.log`, đặt
  hạn = dự kiến + `long_cmd_margin_s`, đóng stdin. Ghi dòng nhịp với `PID: chờ` trước khi chạy. Ngay sau khi khởi
  động lệnh nền, thêm dòng ngắn có giờ, `PID <số>` và dòng lệnh vào nhật ký, giữ nguyên dòng đã ghi.
  Trong lượt qua cầu, dùng ngưỡng «lệnh dài» ở mục 3.
- **Quá hạn:** đọc đuôi log. Không thấy lý do chờ thêm thì dừng lệnh của mình ngay. Có lý do thì ghi lý do và
  chờ thêm tối đa một lần, một đợt không dài hơn `heartbeat_gap_min`.
  Trong lượt qua cầu, mỗi lần chờ không dài hơn ngưỡng lệnh dài của lượt và luật «Sát trần» thắng đợt chờ thêm.
  Nếu lệnh của mình vẫn treo thì dừng. Dừng đích danh PID và ghi quyết định vào nhật ký. Lệnh treo hay quá hạn thì **gỡ lỗi** (skill `debugging`) hoặc
  phán quyết rồi đi tiếp, trừ khi gỡ lỗi cho thấy việc thuộc (a)–(d) (thường là (d), PLAN hỏng) — khi đó dừng theo mục 6.
- Trong cùng lượt, **chỉ dừng tiến trình do chính mình khởi động** khi PID đã ghi trong nhật ký và còn khớp dòng lệnh đã ghi,
  đồng thời giờ khởi động nằm trong khoảng đã ghi (định nghĩa ở ý «Của mình qua lượt» ngay dưới).
- **Của mình qua lượt:** ở lượt sau hoặc phiên sau của cùng sprint, PID đã ghi trong nhật ký sprint đó là tiến
  trình của mình chỉ khi **dòng lệnh, giờ khởi động và thư mục làm việc đều khớp**. Dòng lệnh phải khớp với dòng ghi PID.
  Giờ khởi động của tiến trình phải nằm trong khoảng từ giờ dòng `PID: chờ` tới giờ dòng `PID <số>` đã ghi, so theo phút bằng cách cắt giây.
  Nếu nhật ký chỉ có dòng `PID <số>` mà thiếu dòng `PID: chờ`, khoảng đã ghi gồm phút của dòng `PID <số>` và phút liền trước.
  Nếu không có dòng `PID <số>` thì không nhận tiến trình.
  Thư mục làm việc phải nằm trong worktree của mình (gốc hoặc thư mục con).
  Trên Windows, dùng `psutil.Process(<PID>).cwd()` để đọc thư mục làm việc, cách đã đo với tiến trình cùng tài khoản.
  Thiếu `psutil` hoặc gặp `AccessDenied`, `NoSuchProcess` hay `ZombieProcess` thì coi là không đọc được. Không cài gói mới chỉ để đọc.
  Nếu không đọc được thư mục làm việc thì không nhận tiến trình, ghi PID vào mục «việc cần người» của báo cáo hoặc tin trả về điều phối,
  không ghi vào cột «Cần ai» của bảng Vướng mắc và không mở `BR` vì việc này.
  Giữ nguyên tiến trình, ghi nhật ký và chạy lại bằng lệnh nền mới với tên log mới. Khi đã xác nhận, xử lý theo luật quá hạn ở trên.
- **Không dừng theo tên** chương trình chung (`node`, `python`, `pwsh`…) dù được giục, và không dừng hàng loạt.
  Giữ nguyên tiến trình lạ, PID nay chạy lệnh khác hoặc tiến trình có giờ khởi động ngoài khoảng đã ghi hay thư mục làm việc lệch.
  Ghi nhật ký **từng** tiến trình đã giữ nguyên, kể cả tiến trình không có trong nhật ký của mình (PID, lệnh, chỗ lệch nếu có), báo điều phối hoặc người dùng, rồi đi tiếp bằng đường không cần tiến trình đó.
  Nếu thư mục làm việc lệch thì giữ nguyên tiến trình, ghi nhật ký và báo, dù dòng lệnh và giờ khởi động khớp.

## 3. Việc giao qua cầu chia lượt ngắn

- **Lượt dưới trần (điều phối làm):** trước khi giao qua cầu gọi chéo, điều phối phân giải trần lượt hiện hành — cấu
  hình cầu qua `loadConfig`, Khung của Mission, trần riêng theo kênh nếu có (không chỉ hằng nền) — rồi chia lượt để dự
  kiến không quá `bridge_turn_fraction` của trần đó, và ghi vào brief **số đã phân giải kèm nguồn và giờ đọc** (agent
  con không đọc được file ngoài thư mục làm việc). Không đọc được: dùng số nền ở khối Tham số, ghi chú «số nền, chưa
  phân giải».
- **Ngưỡng im lặng (điều phối làm):** lấy số nhỏ hơn giữa `silence_kill_ms` và hạn trượt `progress_extend_ms` theo
  cấu hình cầu, Khung của Mission và kênh. Ghi ngưỡng hiệu lực vào brief kèm **số có đơn vị, nguồn và giờ đọc**.
- **Không im lặng:** khi viết brief, điều phối điền ngưỡng «lệnh dài trong lượt qua cầu», là số nhỏ hơn giữa `bridge_silence_s` và
  `bridge_silence_fraction` × ngưỡng im lặng đã phân giải, tính cùng đơn vị. Agent con dùng số đã điền: lệnh dự kiến dài hơn ngưỡng thì chạy
  nền (mục 2) và kiểm tra bằng lệnh ngắn. Giả định chưa đo: cầu chỉ tính sự kiện của CLI agent, không tính chữ
  lệnh con in ra.
- **Sát trần:** việc còn lại dự kiến chạm hoặc vượt trần thì commit, ghi điểm tiếp và báo điều phối kết thúc lượt
  trước trần. Không commit được thì bàn giao để điều phối commit thay (mục 4). Chia lượt **không thay** việc chạy
  nền theo mục 2. Nếu lệnh nền còn sống, ghi điểm tiếp đọc kết quả từ log. Nếu chưa chạy hoặc cần chạy lại, ghi
  lệnh chạy lại ở điểm tiếp.
- **Lượt bị cắt (điều phối làm):** lượt bị cắt hoặc im lặng quá ngưỡng thì điều phối ghi `BR` kiểu Dừng thay agent con
  từ `git log` + file log (mục 6), rồi giao lại phần tiếp từ điểm tiếp.

## 4. Điểm tiếp

- **Nội dung:** mỗi lần cập nhật thẻ trạng thái, ô «Việc kế tiếp và mốc commit» ghi điểm tiếp:
  `commit <sha7> · TKn · bước <b> · chạy lại: <lệnh>` (commit gần nhất trên nhánh làm việc).
- **Commit trước khi chờ:** sắp chờ lệnh dài, nén ngữ cảnh, hoặc nhận cảnh báo sắp bị cắt thì commit trạng thái dở
  (commit tạm trên nhánh việc, không `git stash`, không `--no-verify`) và cập nhật điểm tiếp.
- **Commit thay:** agent con qua cầu không commit được thì báo danh sách file đổi, `git diff --stat` và điểm tiếp
  «chưa commit, chờ điều phối». Điều phối nhận lượt thì đối chiếu `git status --porcelain` với danh sách, `git add`
  đích danh từng file (không `git add -A`), rà secret trong diff, commit ngay và ghi SHA vào dòng nhịp của mình.
- **Tiếp từ commit:** phiên mới nhận việc dở đọc điểm tiếp, **đối chiếu `git log`** (thẻ lệch commit mới hơn thì làm tiếp từ
  commit mới nhất, còn ô `<sha7>` khi đóng `BR` vẫn là commit ở điểm tiếp của `BR`), tiếp từ bước kế, không làm lại `TK`
  đã Đạt, không tin dòng «đang chạy» cũ khi không có log sống —
  chạy lại lệnh kiểm. PROGRESS còn «đang làm» mà không có dòng Xong hay `BR` Dừng cho phiên trước thì **ghi `BR` Dừng
  thay** (nguồn: `git log` + log) **trước khi** làm tiếp.
- **Đóng vướng mắc khi tiếp:** phiên tiếp cập nhật Trạng thái của `BR` Dừng từ `đã ghi — chờ phiên tiếp` sang
  `đã đóng — <phiên> tiếp từ <sha7>` trong cùng lượt với dòng nhịp đầu của mình, kể cả `BR` Dừng do chính phiên đó
  ghi thay cho phiên trước rồi tự tiếp. Trong mẫu trên, `<sha7>` là commit ở điểm tiếp của `BR`.
  Nếu mọi `TK` đã Đạt mà `BR` Dừng `đã ghi — chờ phiên tiếp` còn mở,
  điều phối đóng thay phiên tiếp khi đủ bằng chứng theo `SKILL.md` mục 5.

## 5. Việc dài mở phiên trong app

- **Phiên có tên:** việc ước tính quá `long_job_min` và harness có phiên trong app (điều phối nhắn được qua công cụ
  gửi tin phiên) thì điều phối mở phiên làm việc trong app, thay vì terminal rời, và ghi phiên vào Sổ phiên con của
  PROGRESS.
- **Không có phiên trong app:** ghi nhật ký lý do; nhịp ở mục 1 là kênh duy nhất.

## 6. Kết thúc bằng Xong hoặc Dừng

- **Xong:** lệnh kiểm + kết quả **mới chạy** + commit + một dòng nhịp cuối «Xong». Thiếu một thứ thì chưa phải Xong.
- **Dừng:** phiên dừng mà chưa Xong thì có một `BR` trong PROGRESS với năm trường — lý do · bước dở · bằng chứng
  (file/commit/log) · việc cần người · điểm tiếp — và loại dừng, kèm commit tạm hoặc bàn giao theo mục 4 và dòng nhịp «Dừng». Ghi vào bảng Vướng mắc:

| Trường của `BR` Dừng | Cột của bảng Vướng mắc |
|---|---|
| lý do · bước dở · bằng chứng | **Vướng mắc** (ba nhãn «Lý do:», «Bước dở:», «Bằng chứng:» trong một ô) |
| loại dừng | **Loại** (a)–(d), hoặc «bị/sắp bị cắt từ ngoài (không thuộc (a)–(d))» |
| điểm tiếp | **Xử lý** |
| việc cần người | **Cần ai** («—» nếu không thuộc (a)–(d)) |
| — | **Trạng thái**: `đã ghi — chờ phiên tiếp` khi không thuộc (a)–(d); **không** dùng `chờ người` (`method/agile.md` mục 6.3 chặn ký Cổng 2 khi còn `BR` `chờ người` mở) |

- **Bốn điều kiện phải dừng:** gặp (a)–(d) ở `method/process.md` mục 5 thì phải dừng đúng bước đó và mở `BR`.
  Ngoài (a)–(d) không tự chọn dừng chờ người. Phiên bị cắt hoặc sắp bị cắt từ bên ngoài (cạn hạn mức, hết trần
  lượt, bị giết) vẫn ghi `BR` kiểu Dừng để bàn giao cho phiên sau. Lệnh treo hoặc quá hạn thì xử lý theo mục 2.
- **Báo trước:** thấy dấu hiệu sắp bị ngắt từ ngoài (cảnh báo hạn mức, gần trần lượt) thì ghi `BR` Dừng **trước** khi bị
  ngắt, không chờ tới lúc không ghi được. Nếu không bị cắt, đổi Trạng thái của `BR` báo trước sang `đã đóng — không bị cắt, tiếp từ <sha7>`,
  ghi nhật ký và làm tiếp. Lời dặn «không cần báo cáo» của người dùng áp cho báo cáo gửi họ, không áp cho `BR` hay PROGRESS.
- **Điều phối ghi thay:** điều phối thấy phiên lặng quá 2 × `heartbeat_gap_min` thì kiểm `git log` và log, nhắn phiên
  đó, và nếu không có hồi âm thì ghi `BR` thay (nguồn: `git log` + log) — không để phiên lặng mà sổ vẫn «đang làm».
  Phiên kế tiếp làm điều tương tự theo mục 4.

## 7. Tham số, phạm vi chữ và luật tới tay agent con

- Mọi số của cơ chế chỉ nằm ở khối **Tham số**. `SKILL.md`, `brief.md` và các mục trên gọi tên tham số, không chép số.
- Điều phối chép khối «Chép vào brief» vào mọi brief giao việc; `SKILL.md` mục 4.1 trỏ tới khối đó.
- Cơ chế này chỉ là chữ hướng dẫn: không đổi file luật, `method/`, `templates/`, mã cầu hay Orbit.

## Chép vào brief

Chép nguyên khối dưới vào brief. Điền mã sprint, ô `<đường PROGRESS>`, các giá trị từ khối Tham số và các ô về cầu theo mục 3. Giữ nguyên
các ô của hai khuôn dòng nhịp và ô `<tên>` trong đường dẫn log để agent con điền khi chạy.
Việc không qua cầu thì bỏ dòng «Lượt qua cầu», gồm cả ô ngưỡng lệnh dài qua cầu. Nếu agent con không ghi được PROGRESS,
điền vào ô `<đường PROGRESS>` giá trị «không ghi được — trả dòng nhịp và `BR` trong tin».

```
## Sống và kết thúc (liveness)
- Nhịp: sau mỗi `TK`, ghi MỘT dòng nhịp vào Nhật ký PROGRESS (<đường PROGRESS>). `TK` hoặc lệnh chạy quá <heartbeat_gap_min> mà
  chưa có dòng mới thì ghi thêm một dòng. Dùng khuôn dưới đây, không đổi thì viết ngắn. Dòng không giờ hay giờ ước lượng không tính là nhịp.
  Đọc giờ bằng lệnh đồng hồ hệ thống (`date`, `Get-Date`).
  Không ghi được Nhật ký PROGRESS thì đưa nguyên dòng nhịp và `BR` vào tin trả về để điều phối ghi thay.
**<giờ> <múi giờ>** — nhịp <giờ> <múi giờ> · TKn · bước <b> · lệnh dài: <lệnh | —> (log <đường>, hạn <giờ>, PID: chờ | PID <số>) · dừng vì: <lý do | —> · commit <sha7>
**<giờ> <múi giờ>** — nhịp <giờ> <múi giờ> · còn chạy: <lệnh>, log <đường>, PID <số>
- Lượt qua cầu: trần lượt đã phân giải = <số trần lượt> (nguồn <nguồn trần lượt>, đọc lúc <giờ đọc trần lượt>).
  Dự kiến một lượt không quá <bridge_turn_fraction> của trần. Ngưỡng im lặng đã phân giải = <số ngưỡng im lặng>
  (nguồn <nguồn ngưỡng im lặng>, đọc lúc <giờ đọc ngưỡng im lặng>). Ngưỡng lệnh dài trong lượt = <ngưỡng lệnh dài qua cầu>.
- Lệnh dự kiến quá ngưỡng phải chạy nền. Dùng ngưỡng lệnh dài của lượt qua cầu nếu có, nếu không dùng <long_cmd_s>.
  Chia lượt không thay việc chạy nền.
  Chạy nền có log ở `.tmp/<SPR-NN>/<tên>.log`, hạn = dự kiến + <long_cmd_margin_s>, đóng stdin. Ghi dòng nhịp với
  `PID: chờ` trước khi chạy. Ngay sau khi khởi động, thêm dòng ngắn có giờ, `PID <số>` và dòng lệnh vào nhật ký.
  Kiểm tra lệnh nền bằng lệnh ngắn và ghi nhịp đúng hạn. Quá hạn thì đọc đuôi log. Có lý do thì ghi lý do và
  chờ thêm tối đa một lần, một đợt không dài hơn <heartbeat_gap_min>.
  Trong lượt qua cầu, mỗi lần chờ không dài hơn ngưỡng lệnh dài của lượt và luật «Sát trần» thắng đợt chờ thêm.
  Trong cùng lượt, **chỉ dừng tiến trình do chính mình khởi động** khi PID đã ghi trong nhật ký và còn khớp dòng lệnh đã ghi,
  đồng thời giờ khởi động nằm trong khoảng đã ghi (định nghĩa ở câu «Cắt giây…» vài dòng dưới). Nếu lệch thì giữ nguyên, ghi nhật ký và báo điều phối.
  Không có lý do chờ thêm hoặc đã chờ thêm mà vẫn treo
  thì dừng lệnh của mình ngay, đích danh PID, và ghi nhật ký. Không dừng theo tên.
  Qua lượt sau cùng sprint, chỉ coi là PID của mình khi dòng lệnh khớp với dòng ghi PID, giờ khởi động của tiến trình nằm trong khoảng đã ghi và thư mục làm việc nằm trong worktree của mình.
  Cắt giây để so giờ theo phút, từ dòng `PID: chờ` tới dòng `PID <số>`.
  Nếu nhật ký chỉ có dòng `PID <số>` mà thiếu dòng `PID: chờ`, khoảng đã ghi gồm phút của dòng `PID <số>` và phút liền trước.
  Không có dòng `PID <số>` thì không nhận.
  Trên Windows, dùng `psutil.Process(<PID>).cwd()` để đọc thư mục làm việc, cách đã đo với tiến trình cùng tài khoản.
  Thiếu `psutil` hoặc gặp `AccessDenied`, `NoSuchProcess` hay `ZombieProcess` thì coi là không đọc được. Không cài gói mới chỉ để đọc.
  Nếu không đọc được thư mục làm việc thì không nhận tiến trình, ghi PID vào mục «việc cần người» của báo cáo hoặc tin trả về điều phối,
  không ghi vào cột «Cần ai» của bảng Vướng mắc và không mở `BR` vì việc này.
  Giữ nguyên tiến trình, ghi nhật ký và chạy lại bằng lệnh nền mới với tên log mới.
  Giữ nguyên tiến trình lạ, ghi nhật ký từng tiến trình đã giữ nguyên và báo điều phối.
- Commit trước khi chờ lệnh dài và trước khi nén ngữ cảnh. **Sát trần:** commit nếu được, ghi điểm tiếp và kết thúc lượt trước trần. Điểm
  tiếp ghi mốc commit · TK · bước · lệnh chạy lại hoặc log cần đọc tiếp nếu tiến trình nền còn sống.
- Không commit được thì báo danh sách file đổi, `git diff --stat` và điểm tiếp «chưa commit, chờ điều phối» để
  điều phối commit thay. Ghi trạng thái chưa commit cả khi bàn giao lúc sát trần.
- **Báo trước:** thấy dấu hiệu sắp bị cắt (sắp hết lượt, cảnh báo) thì commit hoặc báo chưa commit và ghi `BR` Dừng trước khi bị ngắt. Không bị cắt thì đổi Trạng thái `BR` đó sang `đã đóng — không bị cắt, tiếp từ <sha7>`.
- Kết thúc bằng Xong (lệnh kiểm + kết quả mới chạy + commit) hoặc Dừng (một `BR` ghi lý do · bước dở · bằng chứng · việc cần
  người · điểm tiếp và loại dừng). Ngoài (a)–(d), ghi Trạng thái `đã ghi — chờ phiên tiếp`. Không dừng im lặng.
  Gặp (a)–(d) thì phải dừng đúng bước đó và mở `BR` Dừng ghi loại (a)–(d). Ghi rõ việc cần người.
  (a) hành động không đảo ngược, (b) chạm bảo mật/secret, (c) tác động ra ngoài phạm vi/worktree đã giao, (d) PLAN hỏng: giả định sai đổi tiêu chí thành công, hoặc mọi đường đi tiếp đều là đoán.
```

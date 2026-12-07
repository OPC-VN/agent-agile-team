# Cạm bẫy Rust trên Windows

Đọc khi: mã Rust đụng đường dẫn, file hệ thống, tiến trình con, FFI Win32, hoặc build/test treo, lỗi «access denied» khi thay exe.

> Dự án có luật riêng về đường dẫn, secret, cây đám mây thì theo luật dự án (`AGENTS.md`/`CLAUDE.md` của repo).

| Cạm bẫy | Biểu hiện | Cách xử lý |
|---|---|---|
| **UTF-16 ở biên syscall** | Windows dùng UTF-16 (có thể chứa cặp thay thế lẻ không hợp lệ); `String` Rust là UTF-8. Đường dẫn hợp lệ trên đĩa có thể không chuyển được sang `String` | Giữ `OsStr`/`OsString`/`Path`/`PathBuf` xuyên suốt; chỉ chuyển sang `&str` ở biên hiển thị (`to_string_lossy`) hoặc khi đã kiểm. Với FFI dùng `OsStrExt::encode_wide` (`std::os::windows::ffi`) và thêm NUL cuối; ưu tiên hàm `...W`, tránh `...A` |
| **Tiền tố `\\?\` và đường dài** | `fs::canonicalize` trả đường dạng `\\?\C:\...`; một số công cụ và API không hiểu tiền tố này. Đường > 260 ký tự cần `\\?\` hoặc bật hỗ trợ đường dài | Phân biệt `\\?\C:\...` (đường dài **cục bộ**) với `\\?\UNC\server\share\...` (đường **mạng**, UNC); đừng coi cả hai là «cục bộ». Khi cần đường hiển thị/đưa cho tiến trình khác, cân nhắc crate `dunce` hoặc tự bỏ tiền tố khi an toàn. So sánh đường: chuẩn hoá cả hai vế cùng một cách (xem hàng «Junction và symlink») |
| **Junction và symlink** | `canonicalize` theo junction và trả đích (thường dạng UNC/`\\?\`). Kiểm `..` hay `starts_with` trên đường chưa chuẩn hoá **không đủ** để chặn thoát vùng cho phép qua junction | Cách kiểm đúng là chuẩn hoá **cả hai vế** bằng `canonicalize` rồi so **theo thành phần** bằng `Path::starts_with` (so tiền tố chuỗi sẽ cho `C:\work` khớp nhầm `C:\workspace-x`). `Path::starts_with` so từng thành phần **phân biệt hoa-thường**, trừ chữ cái ổ đĩa. `canonicalize` trả đúng chữ hoa-thường trên đĩa và thêm tiền tố `\\?\`, nên cả hai vế phải cùng qua `canonicalize`. Hoặc kiểm từng thành phần bằng `symlink_metadata`/`FILE_ATTRIBUTE_REPARSE_POINT` và từ chối reparse point. Kiểm trên tay cầm đã mở chắc hơn kiểm trước rồi mở (TOCTOU). |
| **File placeholder ổ đám mây** | File OneDrive/SharePoint/Drive «chỉ trên đám mây» hiện như file thường nhưng **đọc là kéo file về** (chậm, tốn dung lượng/băng thông, có thể treo) | Trước khi đọc nội dung, kiểm thuộc tính `FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS` / `RECALL_ON_OPEN` / `OFFLINE` qua `MetadataExt::file_attributes`; gặp placeholder thì dừng/hỏi, không tự đọc hàng loạt. Quét cây: bỏ qua nội dung, chỉ đọc metadata. `canonicalize` mở tay cầm không quyền đọc dữ liệu rồi hỏi đường cuối, nên không kéo dữ liệu của placeholder `RECALL_ON_DATA_ACCESS` (kiểu OneDrive) về (theo mã std, chưa đo trên placeholder thật). Mục mang `RECALL_ON_OPEN` (thuộc tính chỉ thấy khi liệt kê thư mục; tài liệu Microsoft `FILE_ATTRIBUTE_RECALL_ON_OPEN`) thì mở sẽ kéo ít nhất một phần về: đọc cờ bằng `MetadataExt::file_attributes()` trên `DirEntry::metadata()` khi duyệt `read_dir` (trên Windows lấy từ dữ liệu liệt kê, không mở file) trước khi `canonicalize`. Chưa đo việc `DirEntry::metadata` thấy cờ này trên placeholder thật. Không dùng `fs::metadata` để đọc cờ này: nó mở tay cầm |
| **Exe bị khoá khi thay** | Không ghi đè/xoá được `.exe`/`.dll` đang chạy («Access is denied», os error 5/32) — cả binary mà test vừa chạy hay `cargo run` trước đó | Dừng tiến trình đang giữ file trước khi build lại; nếu cần tự cập nhật: đổi tên exe đang chạy sang tên khác rồi ghi file mới, dọn bản cũ ở lần chạy sau. Đừng retry vòng lặp vô hạn |
| **Defender / SmartScreen** | Quét thời gian thực làm build/test chậm hoặc thỉnh thoảng khoá file vừa ghi; exe lạ tải về bị SmartScreen chặn | Thử lại có giới hạn khi gặp lỗi khoá ngắn; không tắt Defender và không thêm loại trừ để chạy cho nhanh; ghi nhận build chậm là do quét nếu đo được. Binary không ký có thể bị cảnh báo — việc ký là quyết định phát hành, không phải của vòng build |
| **Mã hoá console** | Console cũ dùng code page OEM (CP437/CP850, 1252…); `println!` UTF-8 hiện chữ vỡ, và PowerShell 5.1 đọc stdout của tiến trình con bằng code page hệ thống | Với output máy đọc: ghi UTF-8 ra stdout và đặt đọc UTF-8 phía nhận; ra console người xem: `SetConsoleOutputCP(65001)` hoặc chấp nhận vỡ chữ. Không dùng ký tự Unicode làm giao thức giữa tiến trình |
| **Chờ tiến trình con còn sống** | `Start-Process -Wait` (PowerShell) chờ **cả cây tiến trình con**; một con nền như `mspdbsrv.exe` (máy chủ PDB do trình liên kết MSVC bật) sống lâu hơn lệnh build → lệnh treo dù build xong. Tương tự: đợi EOF trên ống mà con nền còn giữ đầu ghi | Tránh `-Wait` cho lệnh build có thể sinh con nền; chạy bằng toán tử gọi trực tiếp (`& cargo ...`) hoặc `Start-Process` không `-Wait` rồi chờ đúng PID cha (`Wait-Process -Id`) có hạn. Trong Rust: `Child::wait` chỉ chờ tiến trình con trực tiếp; đặt hạn bằng luồng/`wait_timeout`, và không để con thừa kế tay cầm ống ngoài ý muốn |

## Quy tắc FFI Win32

- **Chuỗi UTF-16 có NUL cuối và sống đủ lâu.** Dựng `Vec<u16>` bằng `OsStr::encode_wide().chain(std::iter::once(0)).collect()`; giữ vector trong biến cục bộ **suốt lời gọi**, không truyền `.as_ptr()` của giá trị tạm đã bị drop. Chuỗi có NUL ở giữa phải bị từ chối trước khi gọi.
- **Kiểm giá trị trả về rồi đọc lỗi ngay.** Mỗi hàm có quy ước riêng: `GetFileAttributesW` trả `INVALID_FILE_ATTRIBUTES`, `CreateFileW` trả `INVALID_HANDLE_VALUE`, nhiều hàm khác trả `0`/null. So đúng giá trị lỗi của hàm đó, rồi đọc `GetLastError()` (hoặc `std::io::Error::last_os_error()`) **ngay sau lời gọi**, trước mọi việc khác (cấp phát, log) vì chúng có thể ghi đè mã lỗi. Đổi thành `Result`, không trả giá trị thô lên tầng trên.
- **Dùng `std::os::windows::io::OwnedHandle` cho tay cầm sở hữu đóng bằng `CloseHandle`.** Kiểu này ổn định từ Rust 1.63. `Drop` gọi `CloseHandle` đúng một lần, kể cả khi trả lỗi qua `?` hoặc khi ngăn xếp được thu dọn do panic (với `panic = "unwind"`, mặc định; `panic = "abort"` không chạy `Drop`). Kiểu không `Copy` và có `try_clone` để nhân bản tay cầm.
  Dùng `HandleOrInvalid::from_raw_handle(raw)` cho hàm trả `INVALID_HANDLE_VALUE` khi lỗi (ví dụ `CreateFileW`) và `HandleOrNull::from_raw_handle(raw)` cho hàm trả null khi lỗi (ví dụ `OpenProcess`, `CreateEventW`), rồi chuyển bằng `OwnedHandle::try_from(..)`. Vì `InvalidHandleError` và `NullHandleError` không mang mã lỗi, gắn `.map_err(|_| io::Error::last_os_error())` ngay tại lời gọi `try_from`, trước mọi thao tác khác (mẫu `open_for_read` bên dưới).
  `from_raw_handle` là `unsafe`. Trong khối `unsafe`, ghi `// SAFETY:` nêu rõ giá trị vừa được hàm đó trả về và nếu là tay cầm hợp lệ thì mình sở hữu, chưa ai đóng. Chỉ bọc tay cầm mình sở hữu. Tay cầm mượn như `GetStdHandle` không đưa vào `OwnedHandle` vì `Drop` sẽ đóng stdin/stdout của cả tiến trình; tay cầm giả như `GetCurrentProcess()` (giá trị `-1`) std cho phép giữ và đóng nó vô hại, nhưng cũng không cần bọc — đây là thói quen thận trọng, không phải ràng buộc của std. Dùng `BorrowedHandle` nếu cần biểu diễn tay cầm mượn.
  Với `windows-sys 0.52`, `HANDLE` là `isize`. Ép `raw as RawHandle` (`std::os::windows::io::RawHandle`) trước khi gọi `from_raw_handle` và truyền `0` cho tham số tay cầm mẫu thay cho `ptr::null_mut()`. Từ `windows-sys 0.59` (cả `0.60` và `0.61`), `HANDLE` là `*mut c_void`, trùng `RawHandle`, nên truyền thẳng.
- **Chỉ tự viết kiểu có `Drop` cho tay cầm đóng bằng hàm khác `CloseHandle`.** Ví dụ `FindClose` cho tay cầm từ `FindFirstFileW` và `RegCloseKey` cho khoá registry. Kiểu tự bọc không `Clone` và không `Copy`.
- **`// SAFETY:` nêu bất biến cụ thể**, không chép lại chữ «unsafe». Tốt: «`wide` kết thúc bằng NUL và còn sống đến hết lời gọi; con trỏ không null». Xấu: «gọi API Windows nên an toàn».
- **Gom `unsafe` vào một module mỏng** (ví dụ `sys` hoặc `win32`) trả về API an toàn (`fn file_attributes(&Path) -> io::Result<u32>`); phần còn lại của crate không có `unsafe`.
- **Miễn trừ lint có chủ đích.** Khi workspace đặt `unsafe_code = "warn"`, chỉ module FFI mới có `#![allow(unsafe_code, reason = "Win32 FFI boundary")]` (hoặc `#[allow(...)]` trên từng mục) kèm lý do; không nới ở cấp crate hay workspace.

- **Job Object để tiến trình con chết theo app.** Sidecar của app Tauri: đọc skill `tauri-desktop` trước.
  Gọi `CreateJobObjectW` trước. Hàm trả **null** khi lỗi, nên bọc bằng `HandleOrNull` rồi chuyển qua `OwnedHandle::try_from`. Chỉ dùng `HandleOrInvalid` cho hàm trả `INVALID_HANDLE_VALUE` khi lỗi. Gọi `SetInformationJobObject` với `JobObjectExtendedLimitInformation` và struct `JOBOBJECT_EXTENDED_LIMIT_INFORMATION` có cờ `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` trong `BasicLimitInformation.LimitFlags`. Sau đó spawn tiến trình con rồi gọi `AssignProcessToJobObject`. Tay cầm tiến trình cần quyền `PROCESS_SET_QUOTA` và `PROCESS_TERMINATE`. Nếu hàm gán trả `0`, đọc `io::Error::last_os_error()` ngay, rồi `child.kill()` và `child.wait()` trước khi trả lỗi, để tiến trình con đang tạm dừng không bị bỏ lại.
  Giữa lúc spawn và gán job, tiến trình con đã chạy và có thể sinh tiến trình cháu nằm ngoài job. Đóng khoảng trống này bằng cách spawn với `CREATE_SUSPENDED` qua `CommandExt::creation_flags`, gán job rồi gọi `ResumeThread` trên tay cầm lấy từ `ChildExt::main_thread_handle()` (ổn định từ Rust 1.100). `ResumeThread` trả `u32::MAX` khi lỗi: đọc `io::Error::last_os_error()` ngay rồi cũng giết tiến trình con. Dự án có MSRV thấp hơn 1.100 thì dùng cách gán tiến trình cha ở đoạn dưới.
  Một cách khác là gán chính tiến trình cha vào job bằng `GetCurrentProcess()` trước khi spawn. Tiến trình con do `CreateProcess` tạo mặc định vào job của cha. Khi đó mọi tiến trình con của app, kể cả trình cập nhật hay bộ cài do app mở, đều chết theo app, trừ khi job đặt `JOB_OBJECT_LIMIT_BREAKAWAY_OK` và tiến trình con đó được tạo với `CREATE_BREAKAWAY_FROM_JOB`. Đóng tay cầm job sớm sẽ giết luôn chính app.
  Giữ tay cầm job trong `OwnedHandle` suốt đời app. Đóng tay cầm cuối cùng là giết cả cây.

Minh hoạ (đã `cargo check` không cảnh báo với crate `windows-sys 0.59`, feature `Win32_Storage_FileSystem`):

```rust
use std::{io, os::windows::ffi::OsStrExt, path::Path};
use windows_sys::Win32::Storage::FileSystem::{GetFileAttributesW, INVALID_FILE_ATTRIBUTES};

pub fn file_attributes(path: &Path) -> io::Result<u32> {
    let wide: Vec<u16> = path.as_os_str().encode_wide().chain(std::iter::once(0)).collect();
    // SAFETY: `wide` kết thúc bằng NUL và sống đến hết lời gọi; con trỏ không null.
    let attrs = unsafe { GetFileAttributesW(wide.as_ptr()) };
    if attrs == INVALID_FILE_ATTRIBUTES {
        return Err(io::Error::last_os_error()); // đọc lỗi ngay sau lời gọi
    }
    Ok(attrs)
}
```

Mở file nhận `OwnedHandle` (đã `cargo fmt --check` và `cargo clippy -- -D warnings` không cảnh báo với `windows-sys 0.59`, feature `Win32_Foundation`, `Win32_Storage_FileSystem`, `Win32_Security`, edition 2024, chưa bật bảng lint của khuôn). Workspace đặt `unsafe_code = "warn"` thì đặt hàm này trong module FFI có `#![allow(unsafe_code, reason = "Win32 FFI boundary")]` như gạch «Miễn trừ lint có chủ đích» ở trên:

```rust
use std::{
    io,
    os::windows::{
        ffi::OsStrExt,
        io::{HandleOrInvalid, OwnedHandle},
    },
    path::Path,
    ptr,
};
use windows_sys::Win32::Foundation::GENERIC_READ;
use windows_sys::Win32::Storage::FileSystem::{
    CreateFileW, FILE_ATTRIBUTE_NORMAL, FILE_SHARE_READ, OPEN_EXISTING,
};

pub fn open_for_read(path: &Path) -> io::Result<OwnedHandle> {
    let wide: Vec<u16> = path
        .as_os_str()
        .encode_wide()
        .chain(std::iter::once(0))
        .collect();
    // SAFETY: `wide` kết thúc bằng NUL và sống đến hết lời gọi; con trỏ bảo mật và tay cầm mẫu được phép null.
    let raw = unsafe {
        CreateFileW(
            wide.as_ptr(),
            GENERIC_READ,
            FILE_SHARE_READ,
            ptr::null(),
            OPEN_EXISTING,
            FILE_ATTRIBUTE_NORMAL,
            ptr::null_mut(),
        )
    };
    // SAFETY: `raw` vừa do CreateFileW trả về; nếu không phải INVALID_HANDLE_VALUE thì mình sở hữu và chưa ai đóng.
    let handle = unsafe { HandleOrInvalid::from_raw_handle(raw) };
    OwnedHandle::try_from(handle).map_err(|_| io::Error::last_os_error()) // đọc lỗi ngay, trước mọi việc khác
}
```

## Ghi nhớ khi viết FFI/tiến trình

- Mọi lời gọi Win32 kiểm giá trị trả về và `GetLastError` ngay sau lời gọi; giữ tay cầm sở hữu trong `std::os::windows::io::OwnedHandle` (tự bọc chỉ khi đóng bằng hàm khác `CloseHandle`).
- Lệnh con dựng từ đối số tách riêng (`Command::arg`), không ghép chuỗi lệnh; ghi rõ cách xử lý dấu `"` và khoảng trắng nếu phải đi qua `cmd.exe`/PowerShell.
- `unsafe` chỉ ở biên mỏng, mỗi khối có `// SAFETY:` (xem `idioms-and-errors.md`).

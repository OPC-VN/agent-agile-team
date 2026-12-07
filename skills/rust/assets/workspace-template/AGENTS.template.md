# AGENTS.md — dự án Rust (mẫu; chép vào repo đích và đổi tên thành `AGENTS.md`)

Sao chép file này vào gốc repo rồi điền các chỗ `<...>`.

## Bố cục
- Manifest gốc: `Cargo.toml` (workspace, resolver 3, edition 2024). Crate nằm ở `crates/*`.
- Mỗi crate khai `[lints] workspace = true`; thiếu dòng này thì bảng lint không có hiệu lực.
- Bộ feature: `<liệt kê feature, hoặc "không có">`.

## Lệnh xác minh (chạy từ gốc repo)
Vòng sửa (lặp đến khi xanh):
```
cargo check --all-targets
cargo test <tên_ca>
```
Cổng trước khi bàn giao hay gộp (theo thứ tự):
```
cargo fmt --check
cargo clippy --all-targets --all-features -- -D warnings
cargo test --all-targets --all-features
cargo test --doc --all-features
cargo deny --offline check
```
`cargo test --all-targets` không chạy doctest nên cần `cargo test --doc --all-features`; gói chỉ có bin (không có crate lib) thì bỏ dòng đó vì cargo báo `no library targets found`. Tải phụ thuộc một lần (`cargo fetch --locked`) rồi thêm `--frozen` cho các lệnh sau khi môi trường không có mạng. Lần đầu (chưa có `Cargo.lock`): chạy `cargo generate-lockfile`, commit `Cargo.lock`, rồi mới dùng `--locked`/`--frozen`. `cargo deny` cần cơ sở cảnh báo tải một lần khi có mạng (`cargo deny fetch`); máy chưa cài `cargo-deny` thì báo `not_run`, không tự cài.

## Quy ước
- `target/` dùng chung theo repo cho việc tuần tự; hai tiến trình cargo chạy đồng thời thì đặt `CARGO_TARGET_DIR` riêng cho mỗi bên. Không tự `cargo clean` ngoài vùng tạm của task.
- Cấm `.unwrap()`, `panic!`, `todo!`, `unimplemented!`, `dbg!` ở mã sản phẩm. `.expect("...")` chỉ khi bất biến đã chứng minh bằng mã ngay trước, thông điệp nêu bất biến; cấm trên dữ liệu người dùng/file/mạng.
- Mọi `#[allow(...)]` phải có `reason = "..."`. Không nới `[lints]`, `clippy.toml`, `deny.toml` để qua kiểm.
- Crate CLI: exit 0 = ok, 1 = lỗi chạy, 2 = dùng sai; stdout một dòng JSON có `kind`.

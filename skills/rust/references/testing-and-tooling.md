# Rust Testing, Cargo & Tooling

## Contents
- [1. Phân tầng kiểm thử Rust](#1-phân-tầng-kiểm-thử-rust) — Khi chọn loại test phù hợp
- [2. Viết test sạch và tất định](#2-viết-test-sạch-và-tất-định) — Khi tổ chức ca test và assert lỗi
- [3. Cấu hình Workspace và Lints](#3-cấu-hình-workspace-và-lints) — Khi thiết lập `Cargo.toml` và clippy
- [4. Feature Flags, MSRV và Kiểm định CI](#4-feature-flags-msrv-và-kiểm-định-ci) — Khi kiểm nhiều tổ hợp build

## 1. Phân tầng kiểm thử Rust

| Dạng test | Nơi đặt | Khi nào dùng |
|---|---|---|
| Unit test | `#[cfg(test)] mod tests` trong file nguồn | Kiểm hàm thuần, nhánh biên, hoặc cần truy cập thành phần riêng tư |
| Integration test | `tests/*.rs` | Kiểm public API đúng góc nhìn người dùng crate ngoài |
| Doc test | `///` doc comment | Ví dụ sử dụng thực tế; không biến doc test thành unit test ẩn |
| Property test | `proptest` | Kiểm bất biến trên toàn miền đầu vào (round-trip encode/decode) |
| Snapshot test | `insta` | Kiểm output cấu trúc lớn (JSON, báo cáo, mã sinh tự động) |

- **Luật TDD:** viết test trước và quan sát test **đỏ đúng lý do** trước khi viết code sửa. Bug phát hiện ở production phải có unit/integration test tái hiện đúng tầng phát sinh lỗi.
- **Mã phân nhánh theo OS:** nhánh `#[cfg(windows)]` chỉ được coi là đã kiểm khi thực sự chạy `cargo test` trên Windows.

## 2. Viết test sạch và tất định

- **Table-driven test:** gom nhiều ca tương đồng thành mảng `(input, expected)` và ghi rõ `"raw={raw:?}"` trong `assert_eq!` để nhìn ra ngay ca hỏng (mẫu ở cuối mục). Dùng `rstest` khi mỗi ca cần hiện thành một test riêng để báo hỏng theo tên ca và chạy lọc từng ca, hoặc khi nhiều test dùng chung fixture. Bảng trong một hàm là đủ khi chỉ cần biết ca nào hỏng qua thông điệp assert.
- **Assert hành vi và biến thể lỗi:** dùng `matches!(err, MyError::InvalidInput { .. })` hoặc helper kiểm tra loại lỗi; tránh assert chuỗi `Display` vốn dễ đổi câu chữ.
  Với lỗi kiểu struct `Error` ở [idioms-and-errors.md](idioms-and-errors.md) mục 3, dùng `assert!(matches!(err.kind(), ErrorKind::Io));`
- **Tất định tuyệt đối:** không gọi mạng thật trong unit/integration test; inject clock, RNG seed cố định và tạo thư mục tạm riêng qua `tempfile::TempDir` (tự dọn khi drop).

```rust
#[derive(Debug, PartialEq, Eq)]
pub enum PortError {
    NotNumber,
    Zero,
}

pub fn parse_port(raw: &str) -> Result<u16, PortError> {
    match raw.parse::<u16>() {
        Ok(0) => Err(PortError::Zero),
        Ok(port) => Ok(port),
        Err(_) => Err(PortError::NotNumber),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_ports_table() {
        let cases = [
            ("8080", Ok(8080)),
            ("0", Err(PortError::Zero)),
            ("abc", Err(PortError::NotNumber)),
        ];
        for (raw, expected) in cases {
            assert_eq!(parse_port(raw), expected, "raw={raw:?}");
        }
    }
}
```

Cột `expected` giữ biến thể lỗi nên ca hỏng chỉ rõ sai biến thể nào. Lỗi không so được bằng `==` (ví dụ bọc `io::Error`) thì so từng ca bằng `matches!` như gạch «Assert hành vi và biến thể lỗi» ở trên.

## 3. Cấu hình Workspace và Lints

- **Workspace thống nhất:** dùng `[workspace.package]` và `[workspace.dependencies]` ở `Cargo.toml` gốc để đồng bộ version, `edition` và `rust-version` (MSRV) giữa các crate.
- **Khai báo lint trong `Cargo.toml`:** xem mức và lý do từng lint ở mục «Bảng lint và lý do» trong [project-baseline.md](project-baseline.md). Bản áp dụng sẵn ở [assets/workspace-template/Cargo.toml](../assets/workspace-template/Cargo.toml) khai lint trong hai bảng `[workspace.lints.rust]` và `[workspace.lints.clippy]`. Mỗi crate con khai `[lints] workspace = true` để kế thừa. Mức `warn` thành lỗi nhờ cổng `-D warnings`.

- **Định dạng chỉ file đã sửa:** dùng `cargo fmt --check`; nếu repo cũ có file chưa format từ trước, chỉ chạy `rustfmt <file>` trên file thuộc phạm vi task để không làm nhiễu git diff.

## 4. Feature Flags, MSRV và Kiểm định CI

- **Feature chỉ cộng thêm (Additive only):** bật thêm một feature không được làm hỏng API hay hành vi của code đang dùng feature mặc định; tránh feature loại trừ lẫn nhau.
- **Kiểm đủ tổ hợp feature:** chạy cả build mặc định, `--no-default-features` (nếu hỗ trợ) và `--all-features`; với workspace nhiều feature dùng `cargo hack check --feature-powerset` nếu có cài đặt.
- **Lệnh kiểm định trước khi bàn giao:** chạy đúng cổng ở [SKILL.md](../SKILL.md) mục 3 (một nguồn duy nhất cho mọi trang của skill); mục này chỉ thêm phần kiểm tổ hợp feature ở trên.
- **Kiểm tra an toàn & chuỗi cung ứng (khi thêm crate mới):** dùng `cargo deny --offline check` hoặc `cargo audit` (nếu dự án cấu hình) để kiểm tra giấy phép và lỗ hổng bảo mật; không tự ý cài công cụ mới vào máy người dùng khi không được giao.

---
title: Git conventions - sprint branch, backup commit, undo table
type: method
updated: 2026-11-13
---

# Quy ước git — nhánh sprint, sao lưu, hoàn tác

> **Kết luận:** không còn hook chặn lệnh git. An toàn dựa vào ba thứ: làm trên nhánh sprint, commit sao lưu trước lệnh phá việc chưa commit, và bảng hoàn tác dưới đây. Luật của repo, máy hay CI chặt hơn thì luật đó thắng.

1. **Nhánh.** Mỗi sprint một nhánh `spr-NN/<tên>` trong worktree riêng ([skills/worktrees](../skills/worktrees/SKILL.md)), việc con dùng `spr-NN-tkN/<tên>`. Không commit thẳng `main`. Vào `main` qua PR, hoặc qua hàng đợi gộp cục bộ khi host có lõi làn — cả hai chỉ sau Cổng 2 **Đạt** (Đạt có điều kiện thì không).
2. **Tag sao lưu.** Ngay trước khi gộp PR: `git tag backup/main-<YYYYMMDD-HHMM> main`. Không xoá tag này.
3. **Ba lệnh cấm** (gốc ở [AGENTS.md](../AGENTS.md)): không đẩy ép (`--force`, `+ref`); không `reset --hard`, `clean -fd`/`-fdx`, `checkout -- .`, `restore .` khi chưa sao lưu (mục 4); không xoá nhánh chưa gộp. **Cấm thêm — lệnh phá cơ chế hoàn tác** (bảng dưới sống nhờ reflog, nhánh và tag sao lưu): `git reflog expire`, `git gc --prune=now`, `git update-ref -d`, `git filter-branch`/`git filter-repo`, xoá tag hay nhánh `backup/*`, xoá `.git`, `git push --delete`/`+ref`, `git branch -D`. Hook chặn các lệnh này khi agile bật (`method/agile.md` mục 5.1); phần hook không bắt được (`filter-branch`, chuyển `.git` vào `.tmp/` rồi xoá) vẫn cấm bằng chữ.
4. **Sao lưu việc chưa commit** — một ref trần không đủ, file chưa theo dõi không vào ref. Làm đúng bốn lệnh: `git switch -c backup/<YYYYMMDD-HHMM>` → `git add -A` → `git commit -m "sao lưu"` → `git switch <nhánh làm>`. File bị `.gitignore` không vào bản sao lưu; `clean -fdx` xoá cả chúng nên không cứu được phần đó.

| Ca | Hoàn tác |
|---|---|
| Gộp nhầm vào `main` | `git revert -m 1 <sha gộp>` trên nhánh mới, rồi PR. Không `reset` `main` |
| Xoá nhầm nhánh | `git reflog` tìm sha ngọn nhánh, rồi `git branch <tên> <sha>` |
| `reset --hard` | đã commit: `git branch <tên-mới> <sha từ reflog>`; chưa commit: `git checkout backup/<…> -- .` |
| `clean -fdx` | `git checkout backup/<…> -- .` (trừ file bị ignore) |
| Phát hành lỗi | `git revert` commit lỗi, tag bản vá mới (không sửa tag cũ), cài lại bản trước theo lệnh ở REPORT |

**Giới hạn nói thẳng:** đẩy ép lên remote khi `main` chưa có ruleset chặn đẩy ép thì không cứu được bằng bảng này; tag `backup/main-…` chỉ giúp nếu máy còn bản chép cục bộ. Đặt ruleset cho `main` (cấm đẩy ép, cấm xoá, đòi PR) là việc một lần của chủ repo.

## 5. Repo dùng chung nhiều phiên

Khi nhiều phiên agent cùng ghi một repo, áp dụng theo thứ tự sau.

1. Mỗi phiên dùng một worktree và nhánh riêng («làn»), checkout chung chỉ để chạy, nhận gộp và đọc.
2. Trước khi commit, kiểm đúng nhánh và HEAD đã chốt.
3. Đẩy đúng SHA đã kiểm và quét secret, không đẩy «ngọn nhánh lúc đó».
4. Gộp `main` tuần tự qua hàng đợi có khoá, dùng commit gộp hai cha.
5. Chỉ vai được giao mới sửa sổ chung (registry) và phải giữ khoá khi sửa.

Lệnh tay kiểm nhánh và HEAD đã chốt trước khi commit.

```bash
test "$(git symbolic-ref --short HEAD)" = "${expected_branch:?}" &&
test "$(git rev-parse HEAD)" = "${expected_head:?}" &&
git commit -m "${message:?}"
```

Đẩy SHA đã kiểm và quét secret tới nhánh đích.

```bash
git push "${remote:?}" "${verified_sha:?}:refs/heads/${target_branch:?}"
```

Host có lõi làn thì dùng lõi (nó làm đủ năm việc trên); không có thì làm tay theo cùng thứ tự.

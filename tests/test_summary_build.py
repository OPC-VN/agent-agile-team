"""scripts/summary_build.py: dựng SUMMARY.html có ảnh nhúng và chặn manifest thiếu bằng chứng (SPR-66)."""
from __future__ import annotations

import base64
import json
import re

import pytest

import summary_build as sb
from conftest import REPO

# Ảnh PNG 1×1 thật, đủ để nhúng và để trình duyệt giải mã.
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
TEMPLATE = (REPO / "templates" / "sprint" / "SUMMARY.html").read_text(encoding="utf-8")


def _manifest(tmp_path, **over):
    for name in ("a-desktop.png", "a-ipad.png", "a-mobile.png"):
        (tmp_path / name).write_bytes(PNG)
    m = {
        "title": "Báo cáo thử", "verdict": "Đạt.", "ui": True, "ui_heavy": False,
        "sections": {"before": "<h2>1. Kết luận</h2>", "after": "<h2>6. Việc còn mở</h2>"},
        "screens": [{"id": "trang-a", "title": "Trang A", "fr": "FR1", "verdict": "Đạt",
                     "note": "Hiện đủ bảng.", "shots": [{"file": "a-desktop.png", "viewport": "desktop",
                                                         "caption": "toàn trang"}]}],
    }
    m.update(over)
    return m


def test_build_embeds_images_and_lightbox(tmp_path):
    html_out, n = sb.render(_manifest(tmp_path), tmp_path, TEMPLATE)
    assert n == 1
    assert html_out.count("data:image/png;base64,") == 1
    assert 'class="thumb"' in html_out and '<dialog id="lb"' in html_out and "showModal" in html_out
    assert "5b. Bằng chứng hình ảnh" in html_out
    assert "{{BODY}}" not in html_out and "{{TITLE}}" not in html_out
    # mục trước và sau 5b đứng đúng chỗ
    assert html_out.index("1. Kết luận") < html_out.index("5b.") < html_out.index("6. Việc còn mở")


def test_template_is_self_contained():
    assert not sb.NET_LINK.search(TEMPLATE)
    assert "{{TITLE}}" in TEMPLATE and TEMPLATE.count("{{BODY}}") == 1


@pytest.mark.parametrize("change, msg", [
    (lambda m: m["screens"][0].update(note=""), "thiếu nhận xét"),
    (lambda m: m["screens"][0].update(verdict="Ổn"), "kết luận lạ"),
    (lambda m: m.update(ui_heavy=True), "thiếu cỡ"),
    (lambda m: m["screens"][0]["shots"][0].update(file="khong-co.png"), "không thấy ảnh"),
    (lambda m: m.update(screens=[]), "`screens` rỗng"),
    (lambda m: m.update(ui="có"), "true"),
    (lambda m: m.pop("ui"), "thiếu khoá `ui`"),
    (lambda m: m["sections"].update(after='<img src="https://x.example/a.png">'), "mạng"),
    (lambda m: m["screens"][0].update(shots=[], missing_reason="máy hỏng"), "Chưa chạy"),
])
def test_build_rejects_missing_evidence(tmp_path, change, msg):
    m = _manifest(tmp_path)
    change(m)
    with pytest.raises(sb.ManifestError, match=re.escape(msg)):
        sb.render(m, tmp_path, TEMPLATE)


def test_ui_heavy_needs_three_sizes_or_reason(tmp_path):
    m = _manifest(tmp_path, ui_heavy=True)
    m["screens"][0]["shots"] += [{"file": "a-ipad.png", "viewport": "ipad"},
                                 {"file": "a-mobile.png", "viewport": "mobile"}]
    assert sb.render(m, tmp_path, TEMPLATE)[1] == 3
    m["screens"][0]["shots"].pop()
    m["screens"][0]["missing_reason"] = "SPEC chỉ ghi máy tính và iPad"
    html_out, n = sb.render(m, tmp_path, TEMPLATE)
    assert n == 2 and "Không chụp: SPEC chỉ ghi máy tính và iPad" in html_out


def test_no_ui_needs_reason(tmp_path):
    m = _manifest(tmp_path, ui=False, screens=[])
    with pytest.raises(sb.ManifestError, match="no_ui_reason"):
        sb.render(m, tmp_path, TEMPLATE)
    m["no_ui_reason"] = "chỉ sửa script dòng lệnh"
    html_out, n = sb.render(m, tmp_path, TEMPLATE)
    assert n == 0 and "Không có giao diện: chỉ sửa script dòng lệnh" in html_out


def test_plain_link_for_people_is_allowed(tmp_path):
    m = _manifest(tmp_path)
    m["sections"]["after"] = '<p><a href="https://github.com/x/y/pull/1">PR</a></p>'
    assert sb.render(m, tmp_path, TEMPLATE)[1] == 1


def test_cli_build_writes_file_and_fails_cleanly(tmp_path, capsys):
    mp = tmp_path / "summary.json"
    mp.write_text(json.dumps(_manifest(tmp_path), ensure_ascii=False), encoding="utf-8")
    assert sb.main(["build", str(mp)]) == 0
    assert (tmp_path / "SUMMARY.html").is_file()
    bad = _manifest(tmp_path)
    bad["screens"][0]["note"] = ""
    mp.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
    out = tmp_path / "khac.html"
    assert sb.main(["build", str(mp), "--out", str(out)]) == 1
    assert not out.exists()
    assert "thiếu nhận xét" in capsys.readouterr().err


def test_shoot_rejects_unknown_viewport(tmp_path, capsys):
    pytest.importorskip("playwright")
    assert sb.main(["shoot", "--url", "about:blank", "--name", "x", "--out-dir", str(tmp_path),
                    "--viewports", "tv"]) == 1
    assert "cỡ lạ" in capsys.readouterr().err

"""Dựng SUMMARY.html tự chứa (ảnh nhúng, bấm xem toàn màn hình) từ một manifest JSON.

Hai lệnh:

    python scripts/summary_build.py build <manifest.json> [--out <SUMMARY.html>] [--template <mẫu.html>]
    python scripts/summary_build.py shoot --url <URL> --name <slug> --out-dir <thư mục ảnh>
                                          [--viewports desktop,ipad,mobile] [--full-page]

`build` dừng (mã thoát 1, không ghi tệp) khi: thiếu khoá bắt buộc; `ui` không phải true/false; việc có giao diện
mà không có màn hình nào; màn hình thiếu nhận xét hay kết luận lạ; thiếu cỡ bắt buộc mà không ghi lý do
(`ui_heavy`: máy tính + iPad + điện thoại; còn lại: máy tính); ảnh không tồn tại; báo cáo còn link http/https.

`shoot` cần Playwright cho Python (`pip install playwright` rồi `python -m playwright install chromium`); ảnh
JPEG chất lượng 80. Ảnh đã có từ web-qa thì không cần `shoot`: trỏ manifest tới ảnh đó.

Khuôn manifest và quy tắc chụp: skills/closing-sprint/references/summary-html.md.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_TEMPLATE = HERE.parent / "templates" / "sprint" / "SUMMARY.html"

VIEWPORTS = {
    # tên: (rộng, cao, tỉ lệ điểm ảnh, di động)
    "desktop": (1280, 800, 1, False),
    "ipad": (768, 1024, 2, True),
    "mobile": (375, 812, 2, True),
}
VP_LABEL = {"desktop": "Máy tính", "ipad": "iPad", "mobile": "Điện thoại"}
BADGE = {"Đạt": "b-dat", "Lệch": "b-lech", "Đạt có điều kiện": "b-dk", "Chưa chạy": "b-chua"}
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
        ".svg": "image/svg+xml"}
# Tự chứa = không địa chỉ mạng nào ngoài thẻ mở <a ...> (link để người bấm) và khai báo xmlns của SVG nhúng.
# Chặn theo kiểu "mọi địa chỉ còn lại" thay vì liệt kê thuộc tính (src, srcset, poster, data, meta refresh, fetch...).
_ALLOWED_URL_SPOTS = re.compile(r"""<a\b[^>]*>|\bxmlns(?::[\w-]+)?\s*=\s*(?:"[^"]*"|'[^']*')""", re.I)
_ANY_URL = re.compile(r"""(?:https?:)?//[\w-]+(?:\.[\w-]+)+""", re.I)


def net_links(text: str) -> list[str]:
    """Các địa chỉ mạng còn lại sau khi bỏ thẻ <a> và xmlns: rỗng nghĩa là tự chứa."""
    return _ANY_URL.findall(_ALLOWED_URL_SPOTS.sub("", text))


class ManifestError(Exception):
    """Manifest không đạt; thông điệp nói sửa gì."""


def _need(m: dict, key: str, where: str = "manifest"):
    if key not in m:
        raise ManifestError(f"{where} thiếu khoá `{key}`")
    return m[key]


def _shots_html(s: dict, base: pathlib.Path, e) -> list[str]:
    out = []
    for sh in s["shots"]:
        vp = _need(sh, "viewport", f'ảnh của màn hình {s["id"]}')
        if vp not in VP_LABEL:
            raise ManifestError(f"cỡ màn hình lạ `{vp}` (chỉ nhận {sorted(VP_LABEL)})")
        f = base / _need(sh, "file", f'ảnh của màn hình {s["id"]}')
        if not f.is_file():
            raise ManifestError(f"không thấy ảnh {f}")
        mime = MIME.get(f.suffix.lower())
        if not mime:
            raise ManifestError(f"đuôi ảnh không nhận: {f.name}")
        uri = f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode()
        label = VP_LABEL[vp]
        caption = sh.get("caption", "")
        title = f'{s["title"]} — {label}' + (f' ({sh["size"]})' if sh.get("size") else "")
        note = f'{s["verdict"]} · {s.get("fr", "")}. {s["note"]}' + (f" Ảnh: {caption}" if caption else "")
        out.append(
            f'<figure><button class="thumb" type="button" data-title="{e(title)}" data-note="{e(note)}">'
            f'<span class="vp">{e(label)}</span><img src="{uri}" alt="{e(title + ": " + caption)}" loading="lazy">'
            f'</button><figcaption>{e(caption)}</figcaption></figure>')
    return out


def render(m: dict, base: pathlib.Path, template: str) -> tuple[str, int]:
    """Trả (html, số ảnh). Ném ManifestError khi manifest không đạt."""
    e = html.escape
    for k in ("title", "verdict", "sections", "ui"):
        _need(m, k)
    if not isinstance(m["ui"], bool):
        raise ManifestError("`ui` phải là true (việc có giao diện) hoặc false (không có giao diện)")
    sections = m["sections"]
    for k in ("before", "after"):
        _need(sections, k, "sections")
    screens = m.get("screens") or []
    parts = [f'<p class="sample">{e(m["sample"])}</p>' if m.get("sample") else "",
             f'<h1>{e(m["title"])}</h1>',
             f'<p class="meta">{e(m["meta"])}</p>' if m.get("meta") else "",
             f'<div class="verdict">{e(m["verdict"])}</div>',
             sections["before"],
             '<h2 id="anh">5b. Bằng chứng hình ảnh</h2>']
    n_shots = 0
    if not m["ui"]:
        reason = m.get("no_ui_reason") or ""
        if not reason.strip():
            raise ManifestError("`ui` là false thì phải có `no_ui_reason` (việc gì, vì sao không có màn hình)")
        if screens:
            raise ManifestError("`ui` là false mà vẫn có `screens`: chọn một")
        parts.append(f'<p class="missing">Không có giao diện: {e(reason)}</p>')
    else:
        if not screens:
            raise ManifestError("việc có giao diện (`ui`: true) mà `screens` rỗng: chụp từng màn hình đã làm")
        need = {"desktop", "ipad", "mobile"} if m.get("ui_heavy") else {"desktop"}
        parts.append('<p class="meta">Bấm vào ảnh để xem toàn màn hình; ← → chuyển ảnh, Esc đóng, '
                     'nút 100 % để xem đúng cỡ thật.</p>')
        for s in screens:
            for k in ("id", "title", "verdict"):
                _need(s, k, "màn hình")
            if not str(s.get("note", "")).strip():
                raise ManifestError(f'màn hình {s["id"]} thiếu nhận xét (`note`)')
            badge = BADGE.get(s["verdict"])
            if not badge:
                raise ManifestError(f'màn hình {s["id"]}: kết luận lạ `{s["verdict"]}` (chỉ nhận {list(BADGE)})')
            shots = s.get("shots") or []
            have = {sh.get("viewport") for sh in shots}
            missing = need - have
            if missing and not str(s.get("missing_reason", "")).strip():
                raise ManifestError(f'màn hình {s["id"]} thiếu cỡ {sorted(missing)} mà không ghi `missing_reason`')
            if not shots and s["verdict"] != "Chưa chạy":
                raise ManifestError(f'màn hình {s["id"]} không có ảnh thì kết luận chỉ được là «Chưa chạy»')
            s = dict(s, shots=shots)
            parts.append(f'<section class="screen" id="{e(s["id"])}"><div class="screen-head">'
                         f'<h3>{e(s["title"])}</h3><span class="badge {badge}">{e(s["verdict"])}</span>'
                         f'<span class="meta">{e(s.get("fr", ""))}</span></div>'
                         f'<p class="note">{e(s["note"])}</p><div class="shots">')
            parts += _shots_html(s, base, e)
            parts.append("</div>")
            if s.get("missing_reason"):
                parts.append(f'<p class="missing">Không chụp: {e(s["missing_reason"])}</p>')
            parts.append("</section>")
            n_shots += len(shots)
        if n_shots == 0:
            raise ManifestError("việc có giao diện mà cả báo cáo không có ảnh nào: chụp ít nhất các màn hình chạy được, "
                                "hoặc nếu thật không có màn hình thì đặt `ui`: false kèm `no_ui_reason`")
        nc = m.get("not_captured") or []
        if not isinstance(nc, list):
            raise ManifestError("`not_captured` phải là danh sách chuỗi")
        if nc:
            parts.append('<p class="missing"><b>Không chụp:</b></p><ul class="missing">'
                         + "".join(f"<li>{e(x)}</li>" for x in nc) + "</ul>")
    parts.append(sections["after"])
    out = template.replace("{{TITLE}}", e(m["title"])).replace("{{BODY}}", "\n".join(p for p in parts if p))
    found = net_links(out)
    if found:
        raise ManifestError(f"báo cáo có địa chỉ mạng ngoài thẻ <a> ({', '.join(sorted(set(found))[:3])}) — phải tự chứa, "
                            "đọc được khi không có mạng; link cho người bấm thì đặt trong <a href>")
    return out, n_shots


def cmd_build(a) -> int:
    mp = pathlib.Path(a.manifest)
    try:
        m = json.loads(mp.read_text(encoding="utf-8"))
        tpl = pathlib.Path(a.template).read_text(encoding="utf-8")
        out, n = render(m, mp.parent, tpl)
    except (ManifestError, json.JSONDecodeError, OSError) as exc:
        sys.stderr.write(f"LỖI: {exc}\n")
        return 1
    except (TypeError, AttributeError, KeyError) as exc:
        sys.stderr.write(f"LỖI: manifest sai kiểu dữ liệu ({type(exc).__name__}: {exc}); đối chiếu khuôn manifest\n")
        return 1
    dest = pathlib.Path(a.out) if a.out else mp.parent / "SUMMARY.html"
    with open(dest, "w", encoding="utf-8", newline="\n") as fh:  # write_text(newline=) cần 3.10, CI chạy 3.9
        fh.write(out)
    size_kb = len(out.encode("utf-8")) // 1024
    print(f"OK {dest}: {len(m.get('screens') or [])} màn hình, {n} ảnh, {size_kb} KB")
    return 0


def cmd_shoot(a) -> int:
    names = [v.strip() for v in a.viewports.split(",") if v.strip()]
    bad = [v for v in names if v not in VIEWPORTS]
    if bad or not names:
        sys.stderr.write(f"LỖI: cỡ lạ {bad} (chỉ nhận {sorted(VIEWPORTS)})\n")
        return 1
    try:
        from playwright.sync_api import Error as PlaywrightError, sync_playwright
    except ImportError:
        sys.stderr.write("LỖI: thiếu Playwright cho Python: pip install playwright && "
                         "python -m playwright install chromium\n")
        return 1
    out_dir = pathlib.Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                for vp in names:
                    w, h, scale, mobile = VIEWPORTS[vp]
                    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=scale,
                                              is_mobile=mobile, has_touch=mobile)
                    try:
                        page = ctx.new_page()
                        page.goto(a.url, wait_until=a.wait)
                        dest = out_dir / f"{a.name}-{vp}.jpg"
                        page.screenshot(path=str(dest), type="jpeg", quality=80, full_page=a.full_page)
                        print(f"OK {dest} ({w}x{h})")
                    finally:
                        ctx.close()
            finally:
                browser.close()
    except PlaywrightError as exc:
        first = str(exc).strip().splitlines()[0] if str(exc).strip() else type(exc).__name__
        sys.stderr.write(f"LỖI: Playwright: {first}\n")
        return 1
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Dựng SUMMARY.html có ảnh nhúng.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="ghép SUMMARY.html từ manifest")
    b.add_argument("manifest")
    b.add_argument("--out")
    b.add_argument("--template", default=str(DEFAULT_TEMPLATE))
    s = sub.add_parser("shoot", help="chụp một trang ở các cỡ màn hình")
    s.add_argument("--url", required=True)
    s.add_argument("--name", required=True)
    s.add_argument("--out-dir", required=True)
    s.add_argument("--viewports", default="desktop")
    s.add_argument("--full-page", action="store_true")
    s.add_argument("--wait", default="load", choices=["load", "domcontentloaded", "networkidle"],
                   help="mốc chờ trước khi chụp (mặc định load; networkidle treo với app mở kết nối lâu)")
    a = ap.parse_args(argv)
    return cmd_build(a) if a.cmd == "build" else cmd_shoot(a)


if __name__ == "__main__":
    sys.exit(main())

"""以只读图片形式渲染 SVG，不打开本地页面，不允许脚本或网络请求。"""

from base64 import b64encode
import xml.etree.ElementTree as ET
from .platform_tools import executable, timeout


def render_browser(svg, out, dpi, width):
    try:
        from playwright.sync_api import sync_playwright, Error
    except ImportError as exc:
        raise ValueError(
            "需要 Inkscape、rsvg-convert 或 Playwright 和 Chromium/Edge"
        ) from exc
    if "." in __package__:
        from .. import svg_check as check
    else:
        import svg_check as check
    raw = svg.read_bytes()
    root = check.safe_root(raw)
    _, _, w, h = check.viewbox(root)
    native = check.num(root.get("width"), w)
    px = width or round(native * dpi / 96)
    py = round(px * h / w)
    if min(px, py) < 1 or max(px, py) > 32768 or px * py > 100_000_000:
        raise ValueError("浏览器导出尺寸超出范围，请用 --width 调整")
    root.set("width", str(px))
    root.set("height", str(py))
    data = b64encode(ET.tostring(root, encoding="utf-8")).decode("ascii")
    ms = timeout() * 1000
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                executable_path=executable("browser"), timeout=ms
            )
            page = browser.new_page(
                viewport={"width": px, "height": py},
                java_script_enabled=False,
                offline=True,
            )
            page.set_default_timeout(ms)
            page.route("**/*", lambda route: route.abort())
            page.set_content(
                f'<body style="margin:0"><img src="data:image/svg+xml;base64,{data}"></body>'
            )
            if not page.locator("img").evaluate(
                "el => el.complete && el.naturalWidth > 0"
            ):
                raise ValueError("浏览器无法解码 SVG")
            page.screenshot(path=str(out), type="png", omit_background=True)
            browser.close()
    except Error as exc:
        raise ValueError(f"浏览器导出失败：{exc}") from exc


if __name__ == "__main__":
    from pathlib import Path
    import sys

    try:
        svg, out, dpi, width = sys.argv[1:]
        if Path(out).exists() or Path(out).is_symlink():
            raise ValueError("浏览器临时输出已存在")
        render_browser(Path(svg), Path(out), float(dpi), int(width))
    except (ValueError, OSError, ET.ParseError) as exc:
        sys.exit(str(exc))

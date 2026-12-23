"""导出整页 PNG 和局部预览。裁剪以整页 PNG 左上角为原点，单位为像素。"""

import argparse
from pathlib import Path
import re
import struct
import subprocess
import sys
import shutil
import tempfile
import xml.etree.ElementTree as ET

try:
    from PIL import Image
except ImportError:
    Image = None


def find_headless_browser():
    """跨平台（Windows / macOS / Linux）查找可用的 Chromium / Edge / Chrome 可执行文件。"""
    for name in (
        "msedge",
        "microsoft-edge",
        "microsoft-edge-stable",
        "chrome",
        "google-chrome",
        "google-chrome-stable",
        "chromium",
        "chromium-browser",
    ):
        found = shutil.which(name)
        if found:
            return found
    platform_candidates = [
        # Windows
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        # macOS
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
        Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
        Path("/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"),
    ]
    for p in platform_candidates:
        if p.is_file():
            return str(p)
    return None


def parse_svg_size(svg_path: Path):
    """从 SVG 根节点的 viewBox 或 width/height 提取画布逻辑宽高（像素）。"""
    root = ET.fromstring(svg_path.read_bytes())
    vb = root.get("viewBox", "").strip()
    if vb:
        parts = re.split(r"\s*,\s*|\s+", vb)
        if len(parts) == 4:
            return int(round(float(parts[2]))), int(round(float(parts[3])))
    def _num(val, default):
        m = re.match(r"^\s*([\d.]+)", val or "")
        return int(round(float(m.group(1)))) if m else default
    return _num(root.get("width"), 1200), _num(root.get("height"), 800)


def render_with_browser(browser_bin, svg: Path, out: Path, dpi: int):
    w, h = parse_svg_size(svg)
    scale = max(1.0, round(dpi / 96.0, 3))
    svg_text = svg.read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="rtl2diagram_png_") as tmp:
        html_path = Path(tmp) / "render.html"
        html_path.write_text(
            "<!DOCTYPE html><html><head><meta charset='utf-8'></head>"
            "<body style='margin:0;padding:0;background:#ffffff;overflow:hidden;'>"
            f"{svg_text}</body></html>",
            encoding="utf-8",
        )
        file_url = html_path.resolve().as_uri()
        cmd = [
            browser_bin,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={w},{h}",
            f"--force-device-scale-factor={scale}",
            f"--screenshot={out.resolve()}",
            file_url,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0 or not out.exists():
            raise ValueError(proc.stderr.strip() or f"Headless 浏览器导出失败: {browser_bin}")


def render(svg, out, dpi, area=None):
    out.parent.mkdir(parents=True, exist_ok=True)
    if shutil.which("inkscape"):
        cmd = [
            "inkscape",
            svg,
            "--export-type=png",
            f"--export-filename={out}",
            f"--export-dpi={dpi}",
        ]
        if area:
            cmd.append("--export-area=" + ":".join(map(str, area)))
        else:
            cmd.append("--export-area-page")
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode and (area or not shutil.which("rsvg-convert")):
            raise ValueError(result.stderr.strip() or "Inkscape 导出失败")
        if result.returncode:
            print("Inkscape 导出失败，尝试 rsvg-convert", file=sys.stderr)
    else:
        result = None
    if result is None or result.returncode:
        if not area and shutil.which("rsvg-convert"):
            # 按 96 DPI 解析原始尺寸，再统一缩放像素和物理单位。
            cmd = [
                "rsvg-convert",
                "-d",
                "96",
                "-p",
                "96",
                "-z",
                str(dpi / 96),
                "-o",
                out,
                svg,
            ]
            subprocess.run(cmd, check=True)
        elif not area:
            browser_bin = find_headless_browser()
            if not browser_bin:
                raise ValueError(
                    "整图需要 Inkscape、rsvg-convert 或 Edge/Chrome，裁剪需要 Pillow 或 Inkscape"
                )
            render_with_browser(browser_bin, svg, out, dpi)
        else:
            raise ValueError(
                "局部区域直接渲染需要 Inkscape，或安装 Pillow 对整图裁剪"
            )
    with out.open("rb") as f:
        header = f.read(24)
    if not header.startswith(b"\x89PNG\r\n\x1a\n") or len(header) != 24:
        raise ValueError(f"PNG 无效: {out}")
    return struct.unpack(">II", header[16:])


def export(args):
    if args.dpi <= 0 or args.svg.resolve() == args.output.resolve():
        raise ValueError("DPI 必须为正，输出路径须与输入不同")
    w, h = render(args.svg, args.output, args.dpi)
    jobs = []
    for i, spec in enumerate(args.crop, 1):
        x, y, width, height = map(int, spec.split(","))
        if min(x, y) < 0 or min(width, height) <= 0 or x + width > w or y + height > h:
            raise ValueError(f"裁剪越界: {spec}，整页为 {w}×{h}")
        out = args.output.with_name(f"{args.output.stem}_crop{i}.png")
        jobs.append((out, (x, y, x + width, y + height)))
    if args.quadrants:
        dx, dy = int(w * 0.45), int(h * 0.45)
        for name, x, y in [("tl", 0, 0), ("tr", dx, 0), ("bl", 0, dy), ("br", dx, dy)]:
            jobs.append(
                (args.quadrants / f"{name}.png", (x, y, x + w - dx, y + h - dy))
            )
    for out, _ in jobs:
        if out.resolve() in (args.output.resolve(), args.svg.resolve()):
            raise ValueError(f"裁剪路径冲突: {out}")
        out.parent.mkdir(parents=True, exist_ok=True)
    if jobs and Image:
        with Image.open(args.output) as image:
            for out, box in jobs:
                image.crop(box).save(out, dpi=(args.dpi, args.dpi))
    else:
        for out, (x, y, r, b) in jobs:
            # Inkscape 的 export-area 从左上角开始，以 96 DPI 为基准。
            render(args.svg, out, args.dpi, [v * 96 / args.dpi for v in (x, y, r, b)])
    print(f"{args.output} ({w}×{h})，另存 {len(jobs)} 个局部预览")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--svg", type=Path, required=True)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--dpi", type=int, default=200)
    parser.add_argument("--crop", action="append", default=[], metavar="x,y,w,h")
    parser.add_argument("--quadrants", type=Path)
    try:
        export(parser.parse_args())
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

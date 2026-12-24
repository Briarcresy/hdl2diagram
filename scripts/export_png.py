"""导出整页 PNG 和局部预览。裁剪以整页 PNG 左上角为原点，单位为像素。"""

import argparse
import tempfile
from contextlib import ExitStack
from pathlib import Path
import struct
import subprocess
import sys

if __package__:
    from .hdl2diagram import platform_tools as tools
else:
    from hdl2diagram import platform_tools as tools

try:
    from PIL import Image
except ImportError:
    Image = None


def render(svg, out, dpi, area=None, width=None):
    timeout = tools.timeout()
    out.parent.mkdir(parents=True, exist_ok=True)
    if tools.executable("inkscape"):
        cmd = [
            tools.executable("inkscape"),
            svg,
            "--export-type=png",
            f"--export-filename={out}",
            f"--export-width={width}" if width else f"--export-dpi={dpi}",
        ]
        if area:
            cmd.append("--export-area=" + ":".join(map(str, area)))
        else:
            cmd.append("--export-area-page")
        result = subprocess.run(cmd, timeout=timeout, capture_output=True, text=True)
        if result.returncode and (area or not tools.executable("rsvg-convert")):
            raise ValueError(result.stderr.strip() or "Inkscape 导出失败")
        if result.returncode:
            print("Inkscape 导出失败，尝试 rsvg-convert", file=sys.stderr)
    else:
        result = None
    if result is None and not area and not tools.executable("rsvg-convert"):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "hdl2diagram.browser",
                str(svg.resolve()),
                str(out.resolve()),
                str(dpi),
                str(width or 0),
            ],
            cwd=Path(__file__).resolve().parent,
            timeout=timeout,
            capture_output=True,
            text=True,
        )
        if result.returncode:
            raise ValueError(result.stderr.strip() or "浏览器导出失败")
    elif result is None or result.returncode:
        if area or not tools.executable("rsvg-convert"):
            raise ValueError(
                "整图需要 Inkscape 或 rsvg-convert，裁剪需要 Pillow 或 Inkscape"
            )
        # 按 96 DPI 解析原始尺寸，再统一缩放像素和物理单位。
        cmd = [
            "rsvg-convert",
            "-d",
            "96",
            "-p",
            "96",
            "-w" if width else "-z",
            str(width or dpi / 96),
            "-o",
            out,
            svg,
        ]
        subprocess.run(cmd, timeout=timeout, check=True)
    with out.open("rb") as f:
        header = f.read(24)
    if not header.startswith(b"\x89PNG\r\n\x1a\n") or len(header) != 24:
        raise ValueError(f"PNG 无效: {out}")
    return struct.unpack(">II", header[16:])


def export(args):
    with ExitStack() as stack:
        staged = {}

        def stage(dest):
            if (
                dest.resolve() == args.svg.resolve()
                or dest.resolve() in staged
                or dest.is_dir()
            ):
                raise ValueError(f"输出路径冲突：{dest}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            tmp = (
                Path(stack.enter_context(tempfile.TemporaryDirectory(dir=dest.parent)))
                / dest.name
            )
            staged[dest.resolve()] = (tmp, dest)
            return tmp

        w, h = prepare(args, stage)
        for tmp, dest in staged.values():
            tmp.replace(dest)
        print(f"{args.output} ({w}×{h})，另存 {len(staged) - 1} 个局部预览")


def prepare(args, stage):
    if args.width is not None and args.width <= 0:
        raise ValueError("预览宽度必须为正")
    if (args.crop or args.quadrants) and not (Image or tools.executable("inkscape")):
        raise ValueError("局部裁剪需要 Pillow 或 Inkscape")
    if args.dpi <= 0 or args.svg.resolve() == args.output.resolve():
        raise ValueError("DPI 必须为正，输出路径须与输入不同")
    full = stage(args.output)
    w, h = render(args.svg, full, args.dpi, width=args.width)
    if args.width and not Image and (args.crop or args.quadrants):
        native, _ = render(
            args.svg,
            full.parent / "native-size.png"
            if full.name != "native-size.png"
            else full.parent / "native.png",
            96,
        )
        args.dpi = 96 * w / native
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
    jobs = [(stage(out), box) for out, box in jobs]
    if jobs and Image:
        with Image.open(full) as image:
            for out, box in jobs:
                image.crop(box).save(out, dpi=(args.dpi, args.dpi))
    else:
        for out, (x, y, r, b) in jobs:
            # Inkscape 的 export-area 从左上角开始，以 96 DPI 为基准。
            render(args.svg, out, args.dpi, [v * 96 / args.dpi for v in (x, y, r, b)])
    return w, h


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--svg", type=Path, required=True)
    parser.add_argument("-o", "--output", type=Path, required=True)
    size = parser.add_mutually_exclusive_group()
    size.add_argument("--dpi", type=int, default=200)
    size.add_argument("--width", type=int, help="按指定像素宽度导出预览")
    parser.add_argument("--crop", action="append", default=[], metavar="x,y,w,h")
    parser.add_argument("--quadrants", type=Path)
    try:
        export(parser.parse_args())
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

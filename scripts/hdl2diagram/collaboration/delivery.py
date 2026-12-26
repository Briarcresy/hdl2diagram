"""校验同一张图的中英文 SVG，两版都通过后再交付 PNG。"""

import argparse
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

from ..common.svg import local
from ..validation.svg_rules import non_rendered


def main(argv=None, *, prog=None):
    parser = argparse.ArgumentParser(prog=prog, description=__doc__)
    parser.add_argument(
        "base", type=Path, help="例如 out/CPU，读取 CPU.zh.svg 和 CPU.en.svg"
    )
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv)
    try:
        return deliver(args)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"交付失败：{exc}\n")


HAN = re.compile(r"[\u3400-\u9fff\uf900-\ufaff\U00020000-\U000323af]")


def check_languages(paths):
    """英文由 SVG 检查器核对。中文版至少要有汉字，标点和隐藏注释不计。"""

    def has_han(el, in_text=False):
        if non_rendered(el):
            return False
        in_text = in_text or local(el.tag) == "text"
        if in_text and HAN.search(el.text or ""):
            return True
        return any(
            has_han(child, in_text) or (in_text and HAN.search(child.tail or ""))
            for child in el
        )

    if "zh" in paths and not has_han(ET.parse(paths["zh"]).getroot()):
        raise ValueError("中文版缺少中文标注，请核对译文")


def deliver(args):
    def run(*options):
        subprocess.run(
            [
                sys.executable,
                Path(__file__).resolve().parents[2].joinpath("cli.py"),
                *options,
            ],
            check=True,
        )

    paths = {}
    jobs = []
    with TemporaryDirectory(dir=args.base.parent) as tmp:
        for lang in ("zh", "en"):
            svg = Path(f"{args.base}.{lang}.svg")
            out = svg.with_suffix(".png")
            if out.exists() or out.is_symlink():
                raise ValueError(f"已有输出：{out}")
            strict = ["--strict"] if args.strict else []
            run(
                "validation",
                "svg",
                "--svg",
                svg,
                "--bbox-check",
                "--warn-instance-names",
                *(["--english-only"] if lang == "en" else []),
                *strict,
            )
            paths[lang] = svg
            jobs.append((svg, Path(tmp) / out.name, out))
        check_languages(paths)
        for svg, stage, out in jobs:
            run(
                "visualization",
                "export",
                "--svg",
                svg,
                "-o",
                stage,
                "--dpi",
                "200",
            )
        for _, stage, out in jobs:
            stage.replace(out)
            print(out)
    return 0

"""校验同一张图的中英文 SVG，两版都通过后再交付 PNG。"""

import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

from ..validation import svg_check


def main(argv=None, *, prog=None):
    parser = argparse.ArgumentParser(prog=prog, description=__doc__)
    parser.add_argument(
        "base", type=Path, help="例如 out/TOP.presentation 或 out/TOP.design"
    )
    parser.add_argument("--ir", type=Path)
    parser.add_argument("--view", type=Path)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv)
    try:
        return deliver(args)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"交付失败：{exc}\n")


def deliver(args):
    design = args.base.suffix == ".design"
    if (
        not (design or args.base.suffix == ".presentation")
        or (design and not (args.ir and args.view))
        or (not design and (args.ir or args.view))
    ):
        raise ValueError("设计图需要 .design、--ir 和 --view，展示图仅需 .presentation")

    def run(*options):
        subprocess.run(
            [
                sys.executable,
                Path(__file__).resolve().parents[2].joinpath("cli.py"),
                *options,
            ],
            check=True,
        )

    labels = []
    jobs = []
    with TemporaryDirectory(dir=args.base.parent) as tmp:
        for lang in ("zh", "en"):
            svg = Path(f"{args.base}.{lang}.svg")
            out = svg.with_suffix(".png")
            if out.exists():
                raise ValueError(f"已有输出：{out}")
            strict = ["--strict"] if args.strict else []
            if design:
                run(
                    "validation",
                    "design",
                    "--ir",
                    args.ir,
                    "--view",
                    args.view,
                    "--svg",
                    svg,
                    *strict,
                )
            else:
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
            labels.append(
                [
                    "".join(e.itertext()).strip()
                    for e in ET.parse(svg).iter()
                    if svg_check.local(e.tag) == "text"
                ]
            )
            jobs.append((svg, Path(tmp) / out.name, out))
        if labels[0] == labels[1] or not any(
            svg_check.CJK.search(t) for t in labels[0]
        ):
            raise ValueError("请核对中文译文，两版不能只改文件名")
        for svg, stage, out in jobs:
            run(
                "visualization",
                "export",
                "--svg",
                svg,
                "-o",
                stage,
                "--dpi",
                "144" if design else "200",
            )
        for _, stage, out in jobs:
            stage.replace(out)
            print(out)
    return 0

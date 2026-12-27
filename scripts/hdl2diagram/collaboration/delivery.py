"""校验同一张图的中英文 SVG，两版都通过后再交付 PNG。"""

import argparse
from pathlib import Path
import json
import subprocess
from tempfile import TemporaryDirectory

from ..svg.export import render
from ..validation.svg_check import validate_svg


def main(argv=None, *, prog=None):
    parser = argparse.ArgumentParser(prog=prog, description=__doc__)
    parser.add_argument(
        "base", type=Path, help="例如 out/CPU，读取 CPU.zh.svg 和 CPU.en.svg"
    )
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv)
    try:
        return deliver(args)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"交付失败：{exc}\n")


def deliver(args):
    jobs = []
    with TemporaryDirectory(dir=args.base.parent) as tmp:
        for lang in ("zh", "en"):
            svg = Path(f"{args.base}.{lang}.svg")
            out = svg.with_suffix(".png")
            if out.exists() or out.is_symlink():
                raise ValueError(f"已有输出：{out}")
            result = validate_svg(
                svg,
                language=lang,
                bbox_check=True,
                warn_instance_names=True,
                strict=args.strict,
            )
            print(json.dumps(result, ensure_ascii=False))
            if not result["ok"]:
                raise ValueError(f"{svg} 未通过校验")
            jobs.append((svg, Path(tmp) / out.name, out))
        for svg, stage, _ in jobs:
            render(svg, stage, dpi=200)
        for _, stage, out in jobs:
            stage.replace(out)
            print(out)
    return 0

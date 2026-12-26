"""检查 SVG 文档与可见文字，按需调用 Inkscape 估算几何问题。"""

import argparse
import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from .svg_geometry import approximate as approximate
from .svg_geometry import geometry
from .svg_routing import route_points as route_points
from .svg_rules import (
    CJK as CJK,
)
from .svg_rules import (
    INSTANCE,
    check_font_scale,
    check_hard_rules,
)
from .svg_rules import (
    WHITE as WHITE,
)
from .svg_rules import (
    local as local,
)
from .svg_rules import (
    num as num,
)
from .svg_rules import (
    safe_root as safe_root,
)
from .svg_rules import (
    viewbox as viewbox,
)


def inspect(args, errors, warnings, info):
    root = safe_root(args.svg.read_bytes(), errors)
    box = viewbox(root)
    check_hard_rules(root, box, errors, warnings)
    ids = set()
    library_names = None
    for el in root.iter():
        tag = local(el.tag)
        if el.get("data-source") == "library":
            if library_names is None:
                from ..visualization.symbols import load

                library_names = {name for _, name, *_ in load()}
            if el.get("data-library-symbol") not in library_names:
                warnings.append(f"未识别的库图元：{el.get('data-library-symbol', '')}")
        key = el.get("id")
        if key is not None:
            if key in ids:
                errors.append(f"重复 id: {key}")
            ids.add(key)
        if tag in ("text", "tspan"):
            label = "".join(el.itertext())
            if args.english_only and CJK.search(label):
                errors.append(f"CJK 文字: {label[:80]}")
            if args.warn_instance_names:
                warnings.extend(
                    f"疑似 RTL 实例名: {token}" for token in INSTANCE.findall(label)
                )
    if not errors:
        check_font_scale(root, box, warnings)
    if args.bbox_check and not errors:
        geometry(root, box, errors, warnings, info)
        return not info
    return False


def main(argv=None, *, prog=None):
    parser = argparse.ArgumentParser(prog=prog, description=__doc__)
    parser.add_argument("--svg", required=True, type=Path)
    parser.add_argument(
        "--english-only",
        action="store_true",
        help="检查常见 CJK 字符，英文用词需人工复核",
    )
    for flag in ("warn-instance-names", "bbox-check", "strict"):
        parser.add_argument("--" + flag, action="store_true")
    args = parser.parse_args(argv)
    errors, warnings, info = [], [], []
    bbox_done = False
    try:
        bbox_done = inspect(args, errors, warnings, info)
    except (
        subprocess.TimeoutExpired,
        ET.ParseError,
        OSError,
        ValueError,
        LookupError,
    ) as exc:
        errors.append(str(exc))
    warnings = list(dict.fromkeys(warnings))
    skipped = ["bbox"] if args.bbox_check and not bbox_done else []
    if skipped and args.strict and not errors:
        errors.extend(info)
    ok = not errors and not (args.strict and warnings)
    print(
        json.dumps(
            dict(
                ok=ok,
                error_count=len(errors),
                warning_count=len(warnings),
                errors=errors,
                warnings=warnings,
                info=info,
                checks_skipped=skipped,
            ),
            ensure_ascii=False,
        )
    )
    return int(not ok)

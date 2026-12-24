"""检查 SVG 文档与可见文字，按需调用 Inkscape 估算几何问题。"""

import argparse
import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

if __package__:
    from .hdl2diagram.svg_geometry import approximate as approximate
    from .hdl2diagram.svg_geometry import geometry
    from .hdl2diagram.svg_routing import route_points as route_points
    from .hdl2diagram.svg_rules import (
        CJK as CJK,
    )
    from .hdl2diagram.svg_rules import (
        INSTANCE,
        check_font_scale,
        check_hard_rules,
    )
    from .hdl2diagram.svg_rules import (
        WHITE as WHITE,
    )
    from .hdl2diagram.svg_rules import (
        local as local,
    )
    from .hdl2diagram.svg_rules import (
        num as num,
    )
    from .hdl2diagram.svg_rules import (
        safe_root as safe_root,
    )
    from .hdl2diagram.svg_rules import (
        viewbox as viewbox,
    )
else:
    from hdl2diagram.svg_geometry import approximate as approximate
    from hdl2diagram.svg_geometry import geometry
    from hdl2diagram.svg_routing import route_points as route_points
    from hdl2diagram.svg_rules import (
        CJK as CJK,
    )
    from hdl2diagram.svg_rules import (
        INSTANCE,
        check_font_scale,
        check_hard_rules,
    )
    from hdl2diagram.svg_rules import (
        WHITE as WHITE,
    )
    from hdl2diagram.svg_rules import (
        local as local,
    )
    from hdl2diagram.svg_rules import (
        num as num,
    )
    from hdl2diagram.svg_rules import (
        safe_root as safe_root,
    )
    from hdl2diagram.svg_rules import (
        viewbox as viewbox,
    )


def inspect(args, errors, warnings, info):
    root = safe_root(args.svg.read_bytes(), errors)
    box = viewbox(root)
    check_hard_rules(root, box, errors, warnings)
    ids = set()
    for el in root.iter():
        tag = local(el.tag)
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
        check_font_scale(root, box, warnings, getattr(args, "design", False))
    if args.bbox_check and not errors:
        geometry(root, box, errors, warnings, info)
        return not info
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--svg", required=True, type=Path)
    parser.add_argument(
        "--english-only",
        action="store_true",
        help="检查常见 CJK 字符，英文用词需人工复核",
    )
    parser.add_argument(
        "--design", action="store_true", help="按工程图原尺寸检查字号，其他校验保持不变"
    )
    for flag in ("warn-instance-names", "bbox-check", "strict"):
        parser.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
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


if __name__ == "__main__":
    raise SystemExit(main())

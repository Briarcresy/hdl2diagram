"""检查 SVG 文档与可见文字，按需调用 Inkscape 估算几何问题。"""

import argparse
import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from ..common.svg import local, safe_root, viewbox
from .coverage import check_coverage
from .svg_geometry import geometry
from .svg_rules import CJK, INSTANCE, check_chinese, check_font_scale, check_hard_rules


def _inspect(root, language, warn_instance_names, errors, warnings):
    box = viewbox(root)
    check_hard_rules(root, box, errors, warnings)
    ids = set()
    library_names = None
    for el in root.iter():
        tag = local(el.tag)
        if el.get("data-source") == "library":
            if library_names is None:
                from ..svg.symbols import load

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
            if language == "en" and CJK.search(label):
                errors.append(f"CJK 文字: {label[:80]}")
            if warn_instance_names:
                warnings.extend(
                    f"疑似 RTL 实例名: {token}" for token in INSTANCE.findall(label)
                )
    if not errors:
        check_font_scale(root, box, warnings)
    return box


def validate_svg(
    svg,
    *,
    language=None,
    view=None,
    bbox_check=False,
    warn_instance_names=False,
    strict=False,
):
    """在同一棵安全解析的 XML 树上完成通用、语言和架构检查。"""
    errors, warnings, info = [], [], []
    bbox_done = False
    try:
        root = safe_root(svg.read_bytes(), errors)
        box = _inspect(root, language, warn_instance_names, errors, warnings)
        if not errors:
            if language == "zh":
                check_chinese(root)
            if view is not None:
                check_coverage(view, root)
            # 几何测量会写入临时 ID，必须放在架构覆盖检查之后。
            if bbox_check:
                geometry(root, box, errors, warnings, info)
                bbox_done = not info
    except (
        subprocess.TimeoutExpired,
        ET.ParseError,
        OSError,
        ValueError,
        LookupError,
    ) as exc:
        errors.append(str(exc))
    warnings = list(dict.fromkeys(warnings))
    skipped = ["bbox"] if bbox_check and not bbox_done else []
    if skipped and strict and not errors:
        errors.extend(info)
    ok = not errors and not (strict and warnings)
    return dict(
        ok=ok,
        error_count=len(errors),
        warning_count=len(warnings),
        errors=errors,
        warnings=warnings,
        info=info,
        checks_skipped=skipped,
    )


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
    result = validate_svg(
        args.svg,
        language="en" if args.english_only else None,
        warn_instance_names=args.warn_instance_names,
        bbox_check=args.bbox_check,
        strict=args.strict,
    )
    print(json.dumps(result, ensure_ascii=False))
    return int(not result["ok"])

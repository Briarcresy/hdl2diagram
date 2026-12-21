"""检查 SVG 文档与可见文字，按需调用 Inkscape 估算几何问题。"""

import argparse
import itertools
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

CJK = re.compile(
    r"[\u3001-\u30ff\u3400-\u9fff\uac00-\ud7af\uf900-\ufaff\U00020000-\U000323af]"
)
INSTANCE = re.compile(r"\b(?:u_\w+|\w+_inst|[a-z][a-z0-9]*(?:_[a-z0-9]+){3,})\b", re.I)


def local(name):
    return name.split("}")[-1].lower()


def viewbox(root):
    parts = re.split(r"\s*,\s*|\s+", root.get("viewBox", "").strip())
    if len(parts) != 4 or any("_" in v for v in parts):
        raise ValueError("缺少或无效的 viewBox")
    x, y, w, h = map(float, parts)
    if not all(map(math.isfinite, (x, y, w, h))) or min(w, h) <= 0:
        raise ValueError("无效的 viewBox")
    return x, y, w, h


def unsafe(value):
    value = re.sub(r"/\*.*?\*/", "", value.lower(), flags=re.S)
    return (
        "javascript:" in re.sub(r"\s", "", value)
        or "@import" in value
        or any(
            not ref.strip(" \t\r\n'\"").startswith("#")
            for ref in re.findall(r"url\s*\((.*?)\)", value, re.S)
        )
    )


def geometry(root, box, warnings, info):
    if not shutil.which("inkscape"):
        info.append("未安装 Inkscape，跳过边界检查")
        return
    _, _, w, h = box
    # 让查询坐标以画布左上角为原点，每个用户单位对应一个像素。
    root.set("width", str(w))
    root.set("height", str(h))
    tags = {}
    descriptions = {}
    used = {el.get("id") for el in root.iter()}
    for i, el in enumerate(root.iter()):
        if (
            local(el.tag)
            not in "text path rect circle ellipse polygon polyline line image use".split()
        ):
            continue
        key = el.get("id") or f"bbox{i}"
        if not el.get("id"):
            while key in used:
                key += "_"
            el.set("id", key)
        tags[key] = local(el.tag)
        label = " ".join("".join(el.itertext()).split()) if tags[key] == "text" else ""
        descriptions[key] = f"{key} {tags[key]}" + (f" 「{label[:48]}」" if label else "")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "check.svg"
        ET.ElementTree(root).write(path, encoding="utf-8")
        result = subprocess.run(
            ["inkscape", "--query-all", path], capture_output=True, text=True
        )
    if result.returncode:
        info.append("Inkscape 查询失败，跳过边界检查")
        return
    labels = {}
    for row in result.stdout.splitlines():
        key, *fields = row.rsplit(",", 4)
        if key not in tags or len(fields) != 4:
            continue
        x, y, width, height = map(float, fields)
        right, bottom = x + width, y + height
        if min(x, y, w - right, h - bottom) < -2:
            margins = zip("左右上下", (-x, right - w, -y, bottom - h))
            excess = "、".join(f"{side} {n:.1f}" for side, n in margins if n > 2)
            warnings.append(
                f"可能超出 viewBox: {descriptions[key]}，{excess} 个用户单位，请内移或扩展画布"
            )
        if tags[key] == "text":
            labels[key] = (x, y, right, bottom)
    for (a, (x, y, r, b)), (c, (u, v, s, t)) in itertools.combinations(
        labels.items(), 2
    ):
        if min(r, s) - max(x, u) > 1 and min(b, t) - max(y, v) > 1:
            # 移动第二个包围盒，留 2 个用户单位的空隙。包含时交集宽度并非移出距离。
            moves = [(s - x, "左"), (r - u, "右"), (t - y, "上"), (b - v, "下")]
            distance, direction = min(moves)
            warnings.append(
                f"文字可能重叠: {descriptions[a]}, {descriptions[c]}。"
                f"可将后者向{direction}移 {math.ceil(distance + 2)} 个用户单位，复查邻近元素"
            )


def inspect(args, errors, warnings, info):
    raw = args.svg.read_bytes()
    if re.search(rb"<!DOCTYPE|<\?xml-stylesheet", raw.replace(b"\0", b""), re.I):
        raise ValueError("不允许外部样式表或 DOCTYPE")
    root = ET.fromstring(raw)
    if root.tag not in ("svg", "{http://www.w3.org/2000/svg}svg"):
        raise ValueError("根节点必须为 svg")
    box = viewbox(root)
    ids = set()
    for el in root.iter():
        tag = local(el.tag)
        key = el.get("id")
        if key is not None:
            if key in ids:
                errors.append(f"重复 id: {key}")
            ids.add(key)
        if tag == "script" or (tag == "style" and unsafe("".join(el.itertext()))):
            errors.append(f"不安全的 <{tag}>")
        for attr, value in el.attrib.items():
            name = local(attr)
            if (
                (name in ("href", "src", "base") and not value.strip().startswith("#"))
                or name.startswith("on")
                or unsafe(value)
            ):
                errors.append(f"不安全的属性: {name}={value[:80]}")
        if tag in ("text", "tspan"):
            label = "".join(el.itertext())
            if args.english_only and CJK.search(label):
                errors.append(f"CJK 文字: {label[:80]}")
            if args.warn_instance_names:
                warnings.extend(
                    f"疑似 RTL 实例名: {token}" for token in INSTANCE.findall(label)
                )
    if args.bbox_check and not errors:
        geometry(root, box, warnings, info)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--svg", required=True, type=Path)
    for flag in ("english-only", "warn-instance-names", "bbox-check", "strict"):
        parser.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    errors, warnings, info = [], [], []
    try:
        inspect(args, errors, warnings, info)
    except (ET.ParseError, OSError, ValueError, LookupError) as exc:
        errors.append(str(exc))
    warnings = list(dict.fromkeys(warnings))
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
            ),
            ensure_ascii=False,
        )
    )
    return int(not ok)


if __name__ == "__main__":
    raise SystemExit(main())

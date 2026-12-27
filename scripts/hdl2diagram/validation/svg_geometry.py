import itertools
import math
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from ..common import platform as tools
from .svg_routing import check_routes, check_selectors
from ..common.svg import local, num


def luminance(color):
    """仅处理明确的 sRGB 实色，无法确定时不给出对比度结论。"""
    value = {"white": "#fff", "black": "#000"}.get(color.lower(), color)
    if not re.fullmatch(r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?", value):
        return None
    digits = value[1:]
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)

    def linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return sum(
        w * linear(c / 255)
        for w, c in zip((0.2126, 0.7152, 0.0722), bytes.fromhex(digits))
    )


def check_layout(root, bounds, warnings):
    """只比较作者明确标注为同行、同列、同尺寸或有底板的对象。"""
    refs = {}
    colors = {}
    css_fill = any(
        local(e.tag) == "style"
        and re.search(r"\b(?:fill|opacity)\s*:", "".join(e.itertext()), re.I)
        for e in root.iter()
    )

    def visit(el, opaque=True):
        opaque = (
            opaque
            and not el.get("style")
            and all(el.get(k, "1") == "1" for k in ("opacity", "fill-opacity"))
        )
        key = el.get("id")
        if key in bounds and opaque and not css_fill:
            colors[key] = luminance(el.get("fill", ""))
        for child in el:
            visit(child, opaque)

    visit(root)
    for el in root.iter():
        key = el.get("id")
        if key not in bounds:
            continue
        x, y, r, b = bounds[key]
        if local(el.tag) == "rect":
            for attr, values, issue in (
                ("data-row", (y,), "顶边未对齐"),
                ("data-col", (x,), "左边未对齐"),
                ("data-size", (r - x, b - y), "尺寸不一致"),
            ):
                group = el.get(attr)
                if not group:
                    continue
                first, expected = refs.setdefault((attr, group), (key, values))
                delta = max(abs(a - b) for a, b in zip(expected, values))
                if delta > 1:
                    warnings.append(
                        f"{first} 与 {key} {issue}，最大偏差 {delta:.1f} 个用户单位"
                    )
        elif local(el.tag) == "text" and el.get("data-box"):
            bg = el.get("data-box")
            fg, base = colors.get(key), colors.get(bg)
            if fg is not None and base is not None:
                ratio = (max(fg, base) + 0.05) / (min(fg, base) + 0.05)
                if ratio < 3:
                    warnings.append(
                        f"文字 {key} 与底板 {bg} 对比度偏低（{ratio:.2f}:1）"
                    )


def approximate(root, box, warnings):
    import unicodedata

    x0, y0, w, h = box

    def visit(el, size=16, anchor="start"):
        if el.get("transform") or local(el.tag) in ("defs", "symbol", "marker"):
            return
        size = num(el.get("font-size"), size)
        anchor = el.get("text-anchor", anchor)
        x, y = num(el.get("x"), 0), num(el.get("y"), 0)
        if local(el.tag) == "text" and not len(el):
            width = size * sum(
                1 if unicodedata.east_asian_width(c) in "WF" else 0.55
                for c in el.text or ""
            )
            x -= width * {"middle": 0.5, "end": 1}.get(anchor, 0)
            y -= 0.85 * size
            height = size
        elif local(el.tag) == "rect":
            width, height = num(el.get("width"), 0), num(el.get("height"), 0)
        else:
            for child in el:
                visit(child, size, anchor)
            return
        if min(x - x0, y - y0, x0 + w - x - width, y0 + h - y - height) < -2:
            warnings.append(
                f"粗估可能超出 viewBox：{el.get('id') or el.text or local(el.tag)}"
            )

    visit(root)


def geometry(root, box, errors, warnings, info):
    if not tools.executable("inkscape"):
        info.append("未安装 Inkscape，仅粗估简单文本和矩形，未完成精确边界检查")
        approximate(root, box, warnings)
        return
    _, _, w, h = box
    # 让查询坐标以画布左上角为原点，每个用户单位对应一个像素。
    root.set("width", str(w))
    root.set("height", str(h))
    tags = {}
    descriptions = {}
    used = {
        el.get(attr)
        for el in root.iter()
        for attr in ("id", "data-box", "data-from", "data-to")
    }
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
        descriptions[key] = f"{key} {tags[key]}" + (
            f" 「{label[:48]}」" if label else ""
        )
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "check.svg"
        ET.ElementTree(root).write(path, encoding="utf-8")
        result = subprocess.run(
            [tools.executable("inkscape"), "--query-all", path],
            timeout=tools.timeout(),
            capture_output=True,
            text=True,
        )
    if result.returncode or not result.stdout.strip():
        info.append("Inkscape 查询失败，跳过边界检查")
        return
    bounds = {}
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
        bounds[key] = (x, y, right, bottom)
        if tags[key] == "text":
            labels[key] = bounds[key]
    if not bounds:
        info.append("Inkscape 未返回图元边界，跳过边界检查")
        return
    # 只检查明确标注归属的文字。嵌套框、框外端口名无法由邻近关系可靠判断。
    owners = {
        el.get("id"): el.get("data-box") for el in root.iter() if el.get("data-box")
    }
    check_selectors(root, box, labels, descriptions, errors, warnings)
    check_layout(root, bounds, warnings)
    check_routes(root, box, bounds, labels, descriptions, warnings)
    for key, (x, y, r, b) in labels.items():
        owner = owners.get(key)
        if owner:
            if owner not in bounds:
                warnings.append(f"{descriptions[key]} 找不到所属框 {owner}")
            else:
                left, top, right, bottom = bounds[owner]
                if min(x - left, y - top, right - r, bottom - b) < -1:
                    warnings.append(f"文字可能超出所属框 {owner}：{descriptions[key]}")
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
